"""Conversão de camadas e tabelas para CSV, GeoJSON, Shapefile, GeoPackage e KML."""
import csv
import geopandas as gpd
import io
import os
import pandas as pd
import shutil
import tempfile
import zipfile
from fastapi.responses import StreamingResponse
from seguranca import neutralizar_formula

CAMPOS_DE_ORIGEM = ("natureza", "fonte", "gerado_em_utc")  # nunca ficam fora da descrição no KML


def _kml_poligono(poly) -> str:
    """Polígono com os furos: sem eles, uma classe cobriria as áreas das outras."""
    def anel(ring):
        pts = " ".join([f"{x},{y},0" for x, y in ring.coords])
        return f"<LinearRing><coordinates>{pts}</coordinates></LinearRing>"
    furos = "".join(f"<innerBoundaryIs>{anel(r)}</innerBoundaryIs>" for r in poly.interiors)
    return f"<Polygon><outerBoundaryIs>{anel(poly.exterior)}</outerBoundaryIs>{furos}</Polygon>"


def kml_placemark_from_geom(name: str, desc: str, geom) -> str:
    if geom is None or geom.is_empty:
        return ""
    gtype = geom.geom_type
    coords_kml = ""
    if gtype == "Point":
        coords_kml = f"<Point><coordinates>{geom.x},{geom.y},0</coordinates></Point>"
    elif gtype == "LineString":
        pts = " ".join([f"{x},{y},0" for x, y in geom.coords])
        coords_kml = f"<LineString><coordinates>{pts}</coordinates></LineString>"
    elif gtype == "MultiLineString":
        parts = []
        for line in geom.geoms:
            pts = " ".join([f"{x},{y},0" for x, y in line.coords])
            parts.append(f"<LineString><coordinates>{pts}</coordinates></LineString>")
        coords_kml = f"<MultiGeometry>{''.join(parts)}</MultiGeometry>"
    elif gtype == "Polygon":
        coords_kml = _kml_poligono(geom)
    elif gtype == "MultiPolygon":
        coords_kml = f"<MultiGeometry>{''.join(_kml_poligono(p) for p in geom.geoms)}</MultiGeometry>"

    safe_name = str(name).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    safe_desc = str(desc).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f"<Placemark><name>{safe_name}</name><description>{safe_desc}</description>{coords_kml}</Placemark>"


def exportar_geodataframe_multiformato(gdf: gpd.GeoDataFrame, formato: str, base_filename: str):
    """
    Recebe qualquer GeoDataFrame (ou tabela convertida em pontos) e exporta
    instantaneamente em memória para:
      - 'csv'     -> .csv (UTF-8-BOM para Excel PT-BR)
      - 'geojson' -> .geojson (WGS84 / EPSG:4326)
      - 'shp'     -> .zip contendo (.shp, .shx, .dbf, .prj, .cpg)
      - 'gpkg'    -> .gpkg (GeoPackage OGC)
      - 'kml'     -> .kml (Google Earth Pro / Mobile)
    """
    formato = formato.lower().strip()
    gdf_wgs = gdf.to_crs(epsg=4326) if gdf.crs is not None else gdf

    # 1. Formato CSV (injeta latitude e longitude em WGS84 a partir da geometria antes de remover geometry)
    if formato == "csv":
        gdf_csv = gdf_wgs.copy()
        if "geometry" in gdf_csv.columns:
            def _extrair_lat(geom):
                if geom is None or geom.is_empty:
                    return None
                pt = geom if geom.geom_type == "Point" else geom.representative_point()
                return round(float(pt.y), 6)

            def _extrair_lng(geom):
                if geom is None or geom.is_empty:
                    return None
                pt = geom if geom.geom_type == "Point" else geom.representative_point()
                return round(float(pt.x), 6)

            if "latitude" not in gdf_csv.columns:
                gdf_csv["latitude"] = gdf_csv.geometry.apply(_extrair_lat)
            if "longitude" not in gdf_csv.columns:
                gdf_csv["longitude"] = gdf_csv.geometry.apply(_extrair_lng)

        df_flat = pd.DataFrame(gdf_csv.drop(columns=["geometry"], errors="ignore"))
        df_flat = df_flat.astype(object).where(df_flat.notna(), "")  # sem dado fica vazio, não "nan"
        linhas = df_flat.to_dict(orient="records")
        return gerar_streaming_csv(linhas, f"{base_filename}.csv")

    # 2. Formato GeoJSON
    if formato == "geojson":
        geojson_str = gdf_wgs.to_json()
        return StreamingResponse(
            iter([geojson_str]),
            media_type="application/geo+json; charset=utf-8",
            headers={"Content-Disposition": f"attachment; filename={base_filename}.geojson"}
        )

    # 3. Formato KML (Google Earth)
    if formato == "kml":
        placemarks = []
        cols = [c for c in gdf_wgs.columns if c != "geometry"]
        for _, row in gdf_wgs.iterrows():
            titulo = row.get("LOCAL") or row.get("NOME") or row.get("NM_BAIRRO") or row.get("nome_equipamento") or row.get("curso") or row.get("CD_SETOR") or row.get("suscetibilidade") or row.get("microbacia") or base_filename
            desc_parts = [f"{c}: {row[c]}" for c in cols[:10] + [c for c in cols[10:] if c in CAMPOS_DE_ORIGEM]]
            placemarks.append(kml_placemark_from_geom(str(titulo), " | ".join(desc_parts), row.geometry))
        kml_content = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<kml xmlns="http://www.opengis.net/kml/2.2"><Document>\n'
            f'<name>{base_filename}</name>\n'
            + "\n".join(placemarks)
            + "\n</Document></kml>"
        )
        return StreamingResponse(
            iter([kml_content]),
            media_type="application/vnd.google-earth.kml+xml; charset=utf-8",
            headers={"Content-Disposition": f"attachment; filename={base_filename}.kml"}
        )

    # 4. Formato Shapefile (.ZIP com .shp, .shx, .dbf, .prj, .cpg) ou GeoPackage (.gpkg)
    tmpdir = tempfile.mkdtemp(prefix="pmi_mindu_export_")
    try:
        if formato == "gpkg":
            gpkg_path = os.path.join(tmpdir, f"{base_filename}.gpkg")
            gdf_wgs.to_file(gpkg_path, driver="GPKG")
            with open(gpkg_path, "rb") as f:
                data_bytes = f.read()
            return StreamingResponse(
                io.BytesIO(data_bytes),
                media_type="application/geopackage+sqlite3",
                headers={"Content-Disposition": f"attachment; filename={base_filename}.gpkg"}
            )
        else:
            # Shapefile (.zip)
            shp_path = os.path.join(tmpdir, f"{base_filename}.shp")
            # Truncar nomes de colunas para 10 caracteres (regra do Shapefile DBF)
            gdf_shp = gdf_wgs.copy()
            for col in gdf_shp.columns:
                if col != "geometry":
                    gdf_shp[col] = gdf_shp[col].astype(str)
            gdf_shp.to_file(shp_path, driver="ESRI Shapefile", encoding="utf-8")

            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
                for fname in os.listdir(tmpdir):
                    zf.write(os.path.join(tmpdir, fname), arcname=fname)
            zip_buffer.seek(0)
            return StreamingResponse(
                zip_buffer,
                media_type="application/zip",
                headers={"Content-Disposition": f"attachment; filename={base_filename}_shapefile.zip"}
            )
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def gerar_streaming_csv(linhas: list[dict], filename: str):
    output = io.StringIO()
    output.write("\ufeff")
    if linhas:
        writer = csv.DictWriter(output, fieldnames=list(linhas[0].keys()), delimiter=";")
        writer.writeheader()
        writer.writerows([{k: neutralizar_formula(v) for k, v in linha.items()} for linha in linhas])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
