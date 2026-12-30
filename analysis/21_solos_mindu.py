"""Recorta o mapa de solos do IBGE (1:250.000) no limite da sub-bacia do Mindu.

Uso, com o Python do QGIS (traz GDAL e matplotlib):
    python-qgis-ltr.bat -B analysis/21_solos_mindu.py [mapa.png]

Entrada: WFS do IBGE, camadas BDIA:pedo_area e BDIA:pedo_ponto (guardadas em data/raw/hec/).
Saída: data/products/solos_mindu.geojson. O grupo hidrológico NÃO é gravado: depende do orientador.
"""
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from osgeo import ogr, osr

ogr.UseExceptions()
RAIZ = Path(__file__).resolve().parents[1]
BRUTOS = RAIZ / "data/raw/hec"
SAIDA = RAIZ / "data/products/solos_mindu.geojson"
WFS = "https://geoservicos.ibge.gov.br/geoserver/ows"


def camada(nome):
    arquivo = BRUTOS / f"ibge_{nome}.json"
    if not arquivo.exists():
        BRUTOS.mkdir(parents=True, exist_ok=True)
        filtro = urllib.parse.urlencode({
            "service": "WFS", "version": "1.0.0", "request": "GetFeature", "typeName": f"BDIA:{nome}",
            "bbox": "-60.10,-3.15,-59.85,-2.95", "outputFormat": "application/json"})
        urllib.request.urlretrieve(f"{WFS}?{filtro}", arquivo)
    return json.loads(arquivo.read_text(encoding="utf-8"))["features"]


def referencia(epsg):
    r = osr.SpatialReference()
    r.ImportFromEPSG(epsg)
    r.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    return r


def geometria(feicao):
    g = ogr.CreateGeometryFromJson(json.dumps(feicao["geometry"]))
    return g if g.IsValid() else g.MakeValid()


para_utm = osr.CoordinateTransformation(referencia(4674), referencia(31980))


def area_km2(g):
    g = g.Clone()
    g.Transform(para_utm)
    return g.Area() / 1e6


texto = lambda *partes: " ".join(" ".join(p for p in partes if p).split())  # noqa: E731
bacia = geometria(json.loads((RAIZ / "data/processed/bacia_mindu_oficial.geojson").read_text(encoding="utf-8"))["features"][0])
classes = {}
for f in camada("pedo_area"):
    parte = geometria(f).Intersection(bacia)
    if area_km2(parte) < 0.001:
        continue
    p = f["properties"]
    chave = p["legenda"]
    if chave in classes:
        classes[chave][0] = classes[chave][0].Union(parte)
    else:
        classes[chave] = [parte, p]

total = area_km2(bacia)
soma = sum(area_km2(g) for g, _ in classes.values())
if abs(soma / total - 1) > 0.001:
    sys.exit(f"As classes somam {soma:.2f} km² e a bacia tem {total:.2f} km². Nada foi gravado.")

feicoes = []
for nome, (g, p) in sorted(classes.items(), key=lambda x: -area_km2(x[1][0])):
    a = area_km2(g)
    feicoes.append({"type": "Feature", "geometry": json.loads(g.ExportToJson(["COORDINATE_PRECISION=6"])), "properties": {
        "legenda": nome, "tem_classe_de_solo": bool(p["ordem"]), "area_km2": round(a, 2), "pct_da_bacia": round(100 * a / total, 1),
        "textura": texto(p["textura"]) or None, "componentes": texto(p["componente"], p["component1"]) or None,
        "inclusoes": texto(p["inclu_p1"]) or None}})
    print(f"{a:6.2f} km²  {100 * a / total:5.1f}%  {nome}")
SAIDA.write_text(json.dumps({
    "type": "FeatureCollection", "name": "solos_mindu", "fonte": "IBGE, BDIA, Pedologia 1:250.000",
    "aviso": "Escala regional: não serve para lote ou rua. Na 'Área Urbana' o IBGE não informa o solo.",
    "features": feicoes}, ensure_ascii=False), encoding="utf-8")


def graus(t):
    g, m, s = (float(x) for x in t.replace("-", "").split(":"))
    return -(g + m / 60 + s / 3600)


perfis = []
for f in camada("pedo_ponto"):
    x, y = graus(f["properties"]["longitude"]), graus(f["properties"]["latitude"])
    dentro = bacia.Contains(ogr.CreateGeometryFromWkt(f"POINT({x} {y})"))
    print("Perfil", f["properties"]["id_ponto"], round(x, 4), round(y, 4), "dentro da bacia" if dentro else "fora da bacia")
    perfis.append((x, y, f["properties"]["id_ponto"]))

if len(sys.argv) > 1:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    cores = {"Área Urbana": "#c9cdc6", "LAw": "#d9a441", "LAd": "#a65f2b"}
    fig, eixo = plt.subplots(figsize=(10, 8.2))
    legenda = []

    def aneis(c, tipo):
        return c if tipo == "Polygon" else [a for p in c for a in p]
    for f in feicoes:
        p, g = f["properties"], f["geometry"]
        cor = next(v for k, v in cores.items() if p["legenda"].startswith(k))
        gs = g["geometries"] if g["type"] == "GeometryCollection" else [g]
        for h in gs:
            if "Polygon" in h["type"]:
                for a in aneis(h["coordinates"], h["type"]):
                    eixo.fill([q[0] for q in a], [q[1] for q in a], color=cor, ec="#4a4a4a", lw=0.4)
        rotulo = "Área urbana: o IBGE não informa o solo" if not p["tem_classe_de_solo"] else p["legenda"].split(" - ")[1] + f" ({p['legenda'].split(' - ')[0]}), {p['textura']}"
        legenda.append(Patch(fc=cor, ec="#4a4a4a", label=f"{rotulo}: {p['area_km2']:.2f} km² ({p['pct_da_bacia']:.1f}%)".replace(".", ",")))
    limite = json.loads(bacia.ExportToJson())
    for a in aneis(limite["coordinates"], limite["type"]):
        eixo.plot([q[0] for q in a], [q[1] for q in a], color="#1d4d33", lw=1.6)
    for x, y, nome in perfis:
        eixo.plot(x, y, "^", color="black", ms=9)
        eixo.annotate(f"Perfil {nome}", (x, y), xytext=(8, -14), textcoords="offset points", fontsize=9)
    eixo.set_aspect(1)
    eixo.set_title("Solos na sub-bacia do Mindu, IBGE 1:250.000", fontsize=14, loc="left")
    eixo.legend(handles=legenda, loc="upper center", bbox_to_anchor=(0.5, -0.06), frameon=False, fontsize=10)
    eixo.tick_params(labelsize=8)
    fig.text(0.12, -0.09, "Fonte: IBGE, Banco de Dados e Informações Ambientais (BDIA). Recorte no limite oficial da pesquisa.", fontsize=8)
    fig.savefig(sys.argv[1], dpi=130, bbox_inches="tight")
