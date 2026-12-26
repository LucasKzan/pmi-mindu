#!/usr/bin/env python3
"""Índice de Vulnerabilidade Ambiental (IVA) por microbacia, com os dados do SIGWEB.

    python analysis/19_iva_mindu.py [--dados PASTA]

Método: Amaral e Wachholz, Revista TCE/AM, v.1 n.2, 2026. Só o método: os dados são os do projeto, com
imagem Sentinel-2 no lugar da PlanetScope e o relevo do MDE usado direto, sem curvas de nível.
IVA = (V + P + S) / 3: pouca vegetação, proximidade da drenagem e declividade.
Entradas (fora do Git): data/raw/Adrielle_Dados/ e o recorte da imagem, baixado para data/raw/sentinel2/.
Saídas em data/products/, com cópia para o site: iva_microbacias.geojson e iva_resumo.json.
Resultado exploratório. As sugestões são hipóteses do projeto, não do artigo.
"""
import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import shapely
from pyproj import Transformer
from rasterio.features import shapes
from rasterio.windows import from_bounds

RAIZ = Path(__file__).resolve().parent.parent
RAW = RAIZ / "data" / "raw"
PRODUCTS = RAIZ / "data" / "products"
PUBLIC = RAIZ / "frontend" / "sigweb-dashboard" / "public" / "data"
UTM = 32720
CENA = "S2B_20MRB_20250804_0_L2A"
URL_CENA = f"/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/20/M/RB/2025/8/{CENA}/"
SCL_INVALIDO = [0, 1, 3, 8, 9, 10]  # sem dado, saturado, sombra de nuvem, nuvens e cirro
SEM_UNIDADE = 65535
PESOS = ((0.5, 0.25, 0.25), (0.25, 0.5, 0.25), (0.25, 0.25, 0.5), (0.5, 0.5, 0.0))
CLASSES = ("baixo", "intermediário", "elevado")
ARBORIZAR = "arborização, jardins e telhados verdes, piso permeável"
MARGEM = "recuperação de margem ou área degradada"
EROSAO = "plantio para conter erosão"


def classificar(iva):
    return CLASSES[int(np.digitize(iva, [1 / 3, 2 / 3]))]


def declividade(z, res):
    """Declividade em % (Horn 3x3). Célula sem os oito vizinhos fica NaN."""
    p = np.pad(z, 1, constant_values=np.nan)
    a, b, c = p[:-2, :-2], p[:-2, 1:-1], p[:-2, 2:]
    d, f = p[1:-1, :-2], p[1:-1, 2:]
    g, h, i = p[2:, :-2], p[2:, 1:-1], p[2:, 2:]
    dx = ((c + 2 * f + i) - (a + 2 * d + g)) / (8 * res)
    dy = ((g + 2 * h + i) - (a + 2 * b + c)) / (8 * res)
    return np.hypot(dx, dy) * 100


def sugerir(t):
    """'Alto' é o terço superior entre as unidades com nota: comparação dentro da bacia."""
    t = t.copy()
    for c in "VPS":
        t[f"{c.lower()}_alto"] = t.elegivel & (t[c] > t.loc[t.elegivel, c].quantile(2 / 3))
    t["sugestoes"] = [
        [texto for texto, vale in ((ARBORIZAR, v), (MARGEM, v and p), (EROSAO, s)) if vale]
        for v, p, s in zip(t.v_alto, t.p_alto, t.s_alto, strict=True)
    ]
    return t


def ler_imagem(limites):
    cache = RAW / "sentinel2" / "recorte.npz"
    if not cache.exists():
        caixa = [np.floor(v / 20) * 20 if i < 2 else np.ceil(v / 20) * 20 for i, v in enumerate(limites)]
        bandas, forma = {}, None
        for nome in ("B04", "B08", "SCL"):  # a SCL tem 20 m: é reamostrada para a grade de 10 m
            with rasterio.open(URL_CENA + nome + ".tif") as s:
                if s.crs.to_epsg() != UTM:
                    raise SystemExit(f"Imagem em {s.crs}, esperado EPSG:{UTM}.")
                janela = from_bounds(*caixa, s.transform).round_offsets().round_lengths()
                bandas[nome] = s.read(1, window=janela, out_shape=forma)
                if nome == "B04":
                    forma, t = bandas[nome].shape, s.window_transform(janela)
        cache.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(cache, x0=t.c, y0=t.f, **bandas)
    return np.load(cache)


def calcular(dados):
    limite = gpd.read_file(PRODUCTS / "bacia_mindu_oficial.geojson").to_crs(UTM).union_all()
    with rasterio.open(dados / "BHM_microbacias.tif") as s:
        ids, transform, crs_ids = s.read(1), s.transform, s.crs
    para_ids = Transformer.from_crs(UTM, crs_ids, always_xy=True)
    minx, miny, maxx, maxy = limite.bounds

    def grade(res, borda=0):
        return np.meshgrid(np.arange(np.floor(minx / res) * res - borda + res / 2, maxx + borda, res),
                           np.arange(np.ceil(maxy / res) * res + borda - res / 2, miny - borda, -res))

    def unidade(x, y):
        col, lin = ~transform * para_ids.transform(x, y)
        col, lin = np.floor(col).astype(int), np.floor(lin).astype(int)
        ok = (col >= 0) & (lin >= 0) & (col < ids.shape[1]) & (lin < ids.shape[0])
        u = np.full(x.shape, SEM_UNIDADE)
        u[ok] = ids[lin[ok], col[ok]]
        return u

    def por_unidade(x, y, **colunas):
        t = pd.DataFrame({"u": unidade(x, y), **colunas})
        return t[t.u != SEM_UNIDADE].groupby("u")

    # P: fração da área a até 100 m da drenagem (grade de 5 m)
    X, Y = grade(5)
    dentro = shapely.contains_xy(limite, X, Y)
    x, y = X[dentro], Y[dentro]
    faixa = gpd.read_file(dados / "rede_drenagem.gpkg").to_crs(UTM).union_all().buffer(100)
    shapely.prepare(faixa)
    t = por_unidade(x, y, p=shapely.contains_xy(faixa, x, y)).p.agg(P="mean", n5="size")
    t["area_km2"] = t.n5 * 25e-6

    # S: declividade sobre o relevo do projeto (grade de 30 m, com borda de 600 m)
    X, Y = grade(30, 600)
    pontos = gpd.GeoDataFrame(geometry=gpd.points_from_xy(X.ravel(), Y.ravel()), crs=UTM)
    hipso = gpd.read_file(dados / "BHM_Hipsometria.shp").to_crs(UTM)
    junta = gpd.sjoin(pontos, hipso[["DN", "geometry"]], predicate="within")
    junta = junta[~junta.index.duplicated()]
    z = np.full(X.size, np.nan)
    z[junta.index] = junta.DN
    dentro = shapely.contains_xy(limite, X, Y)
    decl = declividade(z.reshape(X.shape), 30)[dentro]
    s = por_unidade(X[dentro], Y[dentro], s=np.minimum(decl / 45, 1)).s.agg(S="mean", n30="size", validos="count")
    t = t.join(s)

    # V: fração dos pixels válidos com NDVI < 0,30 (10 m)
    img = ler_imagem(limite.bounds)
    vermelho, nir = img["B04"].astype(float), img["B08"].astype(float)
    col, lin = np.meshgrid(np.arange(vermelho.shape[1]) + 0.5, np.arange(vermelho.shape[0]) + 0.5)
    X, Y = img["x0"] + col * 10, img["y0"] - lin * 10
    dentro = shapely.contains_xy(limite, X, Y)
    valido = (vermelho > 0) & (nir > 0) & ~np.isin(img["SCL"], SCL_INVALIDO)
    ndvi = (nir - vermelho) / np.where(valido, nir + vermelho, 1)
    g = por_unidade(X[dentro], Y[dentro], val=valido[dentro], baixo=np.where(valido, ndvi < 0.3, np.nan)[dentro])
    t = t.join(g.agg(V=("baixo", "mean"), cob_v=("val", "mean")))

    t["elegivel"] = (t.area_km2 >= 0.01) & (t.n30 >= 9) & (t.validos / t.n30 >= 0.8) & (t.cob_v >= 0.8)

    geometrias = {}
    for geom, u in shapes(ids.astype("int32"), mask=ids != SEM_UNIDADE, transform=transform):
        geometrias.setdefault(int(u), []).append(shapely.geometry.shape(geom))
    poligonos = gpd.GeoSeries({u: shapely.union_all(g) for u, g in geometrias.items()}, crs=crs_ids).to_crs(UTM)
    poligonos = poligonos.intersection(limite).simplify(5).to_crs(4326)
    return sugerir(t), shapely.set_precision(poligonos.reindex(t.index).values, 1e-6)


def main(argv=None):
    args = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    args.add_argument("--dados", type=Path, default=RAW / "Adrielle_Dados", help="pasta com os dados brutos")
    dados = args.parse_args(argv).dados
    if not dados.is_dir():
        raise SystemExit(f"Não achei a pasta {dados}. Os dados brutos ficam fora do Git: informe o caminho com --dados.")

    t, poligonos = calcular(dados)
    e = t[t.elegivel]
    notas = [e[["V", "P", "S"]] @ np.array(w) for w in ((1 / 3,) * 3,) + PESOS]
    base, cenarios = notas[0], notas[1:]
    classe = base.map(classificar)
    estavel = pd.concat([c.map(classificar) == classe for c in cenarios], axis=1).all(axis=1)

    feicoes = []
    for (u, linha), geom in zip(t.iterrows(), poligonos, strict=True):
        com_nota = bool(linha.elegivel)
        props = {"id": int(u)}
        props.update({c: round(float(linha[c]), 3) if com_nota else None for c in "VPS"})
        props.update({
            "iva": round(float(base[u]), 3) if com_nota else None,
            "classe": classe[u] if com_nota else "sem nota",
            "classe_estavel": bool(estavel[u]) if com_nota else None,
            "v_alto": bool(linha.v_alto), "p_alto": bool(linha.p_alto), "s_alto": bool(linha.s_alto),
            "sugestoes": linha.sugestoes,
        })
        feicoes.append({"type": "Feature", "properties": props, "geometry": shapely.geometry.mapping(geom)})

    resumo = {
        "natureza": "Resultado exploratório",
        "gerado_em_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "referencia_metodo": "Amaral e Wachholz, Revista TCE/AM, v.1 n.2, 2026",
        "fontes": [f"Copernicus Sentinel-2 L2A, 04/08/2025 ({CENA})", "Relevo do projeto (MDE ALOS PALSAR)",
                   "Rede de drenagem e microbacias dos pesquisadores"],
        "unidades": {"total": len(t), "com_nota": len(e)},
        "iva": {"minimo": round(float(base.min()), 3), "maximo": round(float(base.max()), 3), "media": round(float(base.mean()), 3)},
        "classes": {c: int((classe == c).sum()) for c in CLASSES},
        "classe_estavel": int(estavel.sum()),
        "sugestoes": [{"texto": s, "unidades": int(sum(s in lista for lista in e.sugestoes))} for s in (ARBORIZAR, MARGEM, EROSAO)],
        "sensibilidade": [{"pesos": "/".join(str(round(100 * p)) for p in w),
                           "spearman": round(float(c.rank().corr(base.rank())), 4),
                           "mudanca_pct": round(float(100 * (c.map(classificar) != classe).mean()), 2)}
                          for w, c in zip(PESOS, cenarios, strict=True)],
    }
    (PRODUCTS / "iva_microbacias.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": feicoes}, ensure_ascii=False), encoding="utf-8")
    (PRODUCTS / "iva_resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.copy(PRODUCTS / "iva_microbacias.geojson", PUBLIC / "mapa")
    shutil.copy(PRODUCTS / "iva_resumo.json", PUBLIC)
    print(json.dumps(resumo, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
