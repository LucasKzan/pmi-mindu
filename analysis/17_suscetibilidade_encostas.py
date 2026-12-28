#!/usr/bin/env python3
"""Índices relativos de erosão (LS x C) e de deslizamento, com conferência contra os setores do SGB.

    python analysis/15_hand_anadem.py --baixar       # uma vez, baixa o relevo
    python analysis/17_suscetibilidade_encostas.py

Entradas fora do Git: relevo ANADEM, MapBiomas (data/raw/mapbiomas_gee/), CNEFE e setores do SGB.
Resultado exploratório: não é perda de solo em t/ha, nem previsão, nem risco de uma casa.
Regra definida antes do cálculo: se o limite inferior do IC95% da AUC for <= 0,5, o tema não é publicado.
"""
import json
import zipfile
from datetime import datetime, timezone
from importlib import import_module

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import geometry_mask, rasterize, shapes
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject, transform_bounds
from scipy import ndimage
from scipy.stats import rankdata
from shapely.geometry import shape

m15 = import_module("15_hand_anadem")
MDE, NODATA, RAIZ, UTM = m15.MDE, m15.NODATA, m15.RAIZ, m15.UTM

RAW = RAIZ / "data" / "raw"
PRODUCTS = RAIZ / "data" / "products"
PUBLICO = RAIZ / "frontend" / "sigweb-dashboard" / "public" / "data"
CLASSES = ["Muito baixa", "Baixa", "Média", "Alta", "Muito alta"]
CORES = ["#f6eee3", "#dfc3a0", "#bd8c5a", "#8a5528", "#4d2a0c"]  # as mesmas da legenda em mapa_oficial.html
TRECHOS = ["Alto Curso", "Médio Curso", "Baixo Curso"]
ANO_COBERTURA = 2025

# Fator C por classe do MapBiomas. Barbosa (2021, UFPA, Tabela 7), pequena bacia amazônica.
# Solo exposto = 1: é a condição de referência da USLE (Wischmeier e Smith, 1978).
FLORESTA, URBANA, SOLO, AGUA = (3, 6), 24, 25, 33
C = {3: 0.001, 6: 0.001, 24: 0.001, 12: 0.012, 15: 0.014, 21: 0.07, 25: 1.0}
# Cobertura no deslizamento: 0 protege, 1 não protege
COBERTURA = {3: 0.0, 6: 0.0, 12: 0.5, 15: 0.5, 21: 0.5, 24: 1.0, 25: 1.0}
COMPRIMENTO_MAX_M = 305.0  # limite de comprimento de rampa usual na RUSLE (1.000 pés)
MARGEM_M = 30
DECLIVE_PERDA = 0.20
REAMOSTRAGENS = 2000
SEMENTE = 42


def traduzir(cobertura, tabela):
    saida = np.full(cobertura.shape, np.nan)
    for classe, valor in tabela.items():
        saida[cobertura == classe] = valor
    return saida


def declividade(z, dx, dy):
    """Tangente da declividade pelo método de Horn (3 x 3)."""
    gx = ndimage.sobel(z, axis=1, mode="nearest") / (8 * dx)
    gy = ndimage.sobel(z, axis=0, mode="nearest") / (8 * dy)
    return np.hypot(gx, gy)


def fator_ls(tangente, area_montante, celula):
    """L de Desmet e Govers (1996), expoente e S de McCool et al. (1987, 1989)."""
    seno = np.sin(np.arctan(tangente))
    f = (seno / 0.0896) / (3 * seno**0.8 + 0.56)
    m = f / (1 + f)
    a = np.minimum(np.maximum(area_montante, 0), COMPRIMENTO_MAX_M * celula)
    comprimento = ((a + celula**2) ** (m + 1) - a ** (m + 1)) / (celula ** (m + 2) * 22.13**m)
    return comprimento * np.where(tangente < 0.09, 10.8 * seno + 0.03, 16.8 * seno - 0.5)


def posicao(valores, dentro):
    """Posição relativa na bacia, de 0 a 1."""
    saida = np.full(valores.shape, np.nan)
    v = valores[dentro]
    saida[dentro] = (rankdata(v) - 1) / (len(v) - 1)
    return saida


def indice_deslizamento(fatores, dentro, sem=None):
    usar = [v for k, v in fatores.items() if k != sem]
    return np.where(dentro, np.mean(usar, axis=0), np.nan)


def classificar(indice, limites):
    return np.where(np.isfinite(indice), np.digitize(np.nan_to_num(indice), limites) + 1, 0).astype("uint8")


def auc(positivos, negativos):
    r = rankdata(np.concatenate([positivos, negativos]))
    n = len(positivos)
    return (r[:n].sum() - n * (n + 1) / 2) / (n * len(negativos))


def conferir(indice, ocupada, grupo_sgb, grupo_censo, reamostragens=REAMOSTRAGENS):
    """AUC em células ocupadas; IC95% sorteando setores inteiros (do SGB e do censo), não células."""
    valida = ocupada & np.isfinite(indice)
    pos, neg = valida & (grupo_sgb > 0), valida & (grupo_sgb == 0)
    if not reamostragens:
        return {"auc": round(float(auc(indice[pos], indice[neg])), 3)}
    gp = [indice[pos & (grupo_sgb == g)] for g in np.unique(grupo_sgb[pos])]
    ordem = np.argsort(grupo_censo[neg], kind="stable")
    vn, cn = indice[neg][ordem], grupo_censo[neg][ordem]
    gn = np.split(vn, np.flatnonzero(np.diff(cn)) + 1)
    rng = np.random.default_rng(SEMENTE)
    sorteios = [auc(np.concatenate([gp[i] for i in rng.integers(0, len(gp), len(gp))]),
                    np.concatenate([gn[i] for i in rng.integers(0, len(gn), len(gn))])) for _ in range(reamostragens)]
    baixo, alto = np.percentile(sorteios, [2.5, 97.5])
    return {"auc": round(float(auc(indice[pos], indice[neg])), 3), "ic95": [round(float(baixo), 3), round(float(alto), 3)],
            "setores_sgb": len(gp), "celulas_dentro": int(pos.sum()), "celulas_fora": int(neg.sum()),
            "publicar": bool(baixo > 0.5)}


def carregar():
    with rasterio.open(MDE) as src:
        z, transform, crs = src.read(1).astype(float), src.transform, src.crs
    lat = transform.f + transform.e * z.shape[0] / 2
    dy = abs(transform.e) * 110574.0
    dx = transform.a * 111320.0 * np.cos(np.radians(lat))

    def malha(gdf, valores, tudo=False):
        return rasterize(zip(gdf.to_crs(crs).geometry, valores), z.shape, transform=transform, fill=0,
                         all_touched=tudo, dtype="int32")

    cobertura = np.zeros(z.shape, "uint8")
    with rasterio.open(RAW / "mapbiomas_gee" / f"coverage_coverage-30m_{ANO_COBERTURA}.tif") as src:
        reproject(rasterio.band(src, 1), cobertura, dst_transform=transform, dst_crs=crs, resampling=Resampling.nearest)

    cursos = gpd.read_file(RAIZ / "data" / "processed" / "cursos_mindu.geojson")
    nome = next(c for c in cursos.columns if cursos[c].astype(str).str.contains("Alto").any())
    ordem = [next(i for i, t in enumerate(TRECHOS, 1) if t.split()[0] in str(v)) for v in cursos[nome]]
    rios = gpd.read_file(RAIZ / "data" / "processed" / "rede_drenagem_mindu.geojson").to_crs(UTM)
    rios["geometry"] = rios.buffer(MARGEM_M)

    sgb = gpd.read_file(RAW / "Adrielle_Dados" / "BHM_Area_risco.shp")
    grupos = sgb[[c for c in sgb if c.startswith("TIPOLO_G")]].fillna("").agg(";".join, axis=1)
    censo = gpd.read_file(RAW / "Adrielle_Dados" / "setores_mindu.gpkg")
    with zipfile.ZipFile(RAW / "cnefe_2022" / "1302603_MANAUS.zip") as arq, arq.open("1302603_MANAUS.csv") as f:
        d = pd.read_csv(f, sep=";", usecols=["LATITUDE", "LONGITUDE", "COD_ESPECIE"])
    d = d[d.COD_ESPECIE.isin([1, 2])]
    col, lin = ~transform * (d.LONGITUDE.to_numpy(), d.LATITUDE.to_numpy())
    col, lin = np.floor(col).astype(int), np.floor(lin).astype(int)
    ok = (lin >= 0) & (lin < z.shape[0]) & (col >= 0) & (col < z.shape[1])
    ocupada = np.zeros(z.shape, bool)
    ocupada[lin[ok], col[ok]] = True

    def setores(tipo):
        s = sgb[grupos.str.contains(tipo)]
        return malha(s, range(1, len(s) + 1), tudo=True)

    return {"z": z, "transform": transform, "crs": crs, "dx": dx, "dy": dy, "cobertura": cobertura,
            "trecho": malha(cursos, ordem), "areas_ha": dict(zip(ordem, cursos.to_crs(UTM).area / 1e4)),
            "margem": malha(rios, [1] * len(rios)) > 0, "ocupada": ocupada, "censo": malha(censo, range(1, len(censo) + 1)),
            "erosao": setores("Erosão"), "deslizamento": setores("Deslizamento")}


def areas(classe, trecho, areas_ha):
    """Hectares por classe, com a área oficial de cada trecho repartida pela proporção de células."""
    saida = {}
    for i, nome in enumerate(TRECHOS, 1):
        n = np.bincount(classe[trecho == i], minlength=6)
        saida[nome] = {"Sem dado": n[0], **dict(zip(CLASSES, n[1:6]))}
        saida[nome] = {k: round(float(v / n.sum() * areas_ha[i]), 1) for k, v in saida[nome].items()}
    saida["Bacia"] = {k: round(sum(saida[t][k] for t in TRECHOS), 1) for k in ["Sem dado", *CLASSES]}
    return saida


def calcular(d):
    dentro = d["trecho"] > 0
    celula = float(np.sqrt(d["dx"] * d["dy"]))
    tangente = declividade(d["z"], d["dx"], d["dy"])
    _, fluxo = m15.corrigir_e_direcionar(np.where(np.isfinite(d["z"]), d["z"], NODATA), d["transform"])
    montante = (fluxo.upstream_area(unit="cell") - 1) * celula**2
    ls = fator_ls(tangente, montante, celula)

    margens, perda = d["cobertura"].copy(), d["cobertura"].copy()
    margens[d["margem"] & (margens != AGUA) & (margens > 0)] = FLORESTA[0]
    perda[np.isin(perda, FLORESTA) & (tangente > DECLIVE_PERDA)] = SOLO
    erosao = {nome: np.where(dentro, ls * traduzir(cob, C), np.nan)
              for nome, cob in (("atual", d["cobertura"]), ("margens", margens), ("perda", perda))}

    curvatura = ndimage.laplace(ndimage.gaussian_filter(d["z"], 1))
    amplitude = ndimage.maximum_filter(d["z"], 5) - ndimage.minimum_filter(d["z"], 5)
    cob = traduzir(d["cobertura"], COBERTURA)
    com_dado = dentro & np.isfinite(cob)
    fatores = {"declividade": posicao(tangente, com_dado), "curvatura": posicao(curvatura, com_dado),
               "amplitude": posicao(amplitude, com_dado), "cobertura": cob}
    return {"ls": np.where(dentro, ls, np.nan), "erosao": erosao, "fatores": fatores, "com_dado": com_dado,
            "deslizamento": indice_deslizamento(fatores, com_dado)}


def mantidas(a, b):
    return round(100 * float(((a == 5) & (b == 5)).sum() / (a == 5).sum()), 1)


def desenhar(classe, d, destino):
    """PNG transparente em Web Mercator, recortado na bacia. Devolve os limites [[sul, oeste], [norte, leste]]."""
    bacia = gpd.read_file(RAIZ / "data" / "processed" / "cursos_mindu.geojson").to_crs(3857)
    oeste, sul, leste, norte = bacia.total_bounds
    lado = 10.0  # menor que a célula de 30 m, para o contorno da célula não se deslocar
    transform = from_origin(oeste, norte, lado, lado)
    forma = (int(np.ceil((norte - sul) / lado)), int(np.ceil((leste - oeste) / lado)))
    imagem = np.zeros(forma, "uint8")
    reproject(classe, imagem, src_transform=d["transform"], src_crs=d["crs"], dst_transform=transform, dst_crs=3857,
              resampling=Resampling.nearest)
    imagem[geometry_mask(bacia.geometry, forma, transform)] = 0
    paleta = {0: (0, 0, 0, 0), **{i: (*bytes.fromhex(cor[1:]), 255) for i, cor in enumerate(CORES, 1)}}
    with rasterio.Env(GDAL_PAM_ENABLED="NO"), rasterio.open(destino, "w", driver="PNG", height=forma[0], width=forma[1],
                                                            count=1, dtype="uint8", nodata=0) as saida:
        saida.write(imagem, 1)
        saida.write_colormap(1, paleta)
    o, s, l, n = transform_bounds(3857, 4326, oeste, norte - forma[0] * lado, oeste + forma[1] * lado, norte)
    return [[round(s, 6), round(o, 6)], [round(n, 6), round(l, 6)]]


def vetorizar(classe, transform, crs, areas_ha):
    """Um polígono por classe, pelo contorno das células. Células sem dado ficam de fora."""
    partes = [(int(v), shape(g)) for g, v in shapes(classe, mask=classe > 0, transform=transform)]
    g = gpd.GeoDataFrame({"classe": [v for v, _ in partes]}, geometry=[p for _, p in partes], crs=crs)
    g = g.dissolve("classe", as_index=False).to_crs(4326)
    g.insert(1, "suscetibilidade", [CLASSES[i - 1] for i in g.classe])
    g.insert(2, "area_ha", [areas_ha[nome] for nome in g.suscetibilidade])
    return g


def publicar(saida, classe, d):
    """Leva ao site e aos downloads só o deslizamento, e só se passou na conferência."""
    png, resumo = PUBLICO / "mapa" / "modelo_deslizamento.png", PUBLICO / "deslizamento_resumo.json"
    base = PRODUCTS / "suscetibilidade_deslizamento.geojson"
    desl = saida["deslizamento"]
    if not desl["conferencia"]["publicar"]:
        png.unlink(missing_ok=True)
        resumo.unlink(missing_ok=True)
        base.unlink(missing_ok=True)
        return
    vetorizar(classe, d["transform"], d["crs"], desl["cenarios"]["atual"]["Bacia"]).to_file(
        base, driver="GeoJSON", COORDINATE_PRECISION=5)  # cerca de 1 m, contra células de 30 m
    site = {k: saida[k] for k in ("natureza", "gerado_em_utc")}
    site["fontes"] = [f for f in saida["fontes"] if not f.startswith("Fator C")]
    site["mapa"] = {"url": f"/data/mapa/{png.name}", "limites": desenhar(classe, d, png)}
    site["areas_ha"] = desl["cenarios"]["atual"]
    site["conferencia"] = desl["conferencia"]
    site["sensibilidade"] = desl["sensibilidade"]
    resumo.write_text(json.dumps(site, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    d = carregar()
    r = calcular(d)

    def quintis(indice):
        return np.nanpercentile(indice, [20, 40, 60, 80])

    lim_e, lim_d = quintis(r["erosao"]["atual"]), quintis(r["deslizamento"])
    ce = {k: classificar(v, lim_e) for k, v in r["erosao"].items()}
    cd = classificar(r["deslizamento"], lim_d)
    conf_e = conferir(r["erosao"]["atual"], d["ocupada"], d["erosao"], d["censo"])
    conf_d = conferir(r["deslizamento"], d["ocupada"], d["deslizamento"], d["censo"])
    sens = {f"sem {k}": indice_deslizamento(r["fatores"], r["com_dado"], sem=k) for k in r["fatores"]}
    mapa_c = {n: np.where(d["trecho"] > 0, r["ls"] * traduzir(d["cobertura"], {**C, **t}), np.nan)
              for n, t in (("solo exposto 0,061", {25: 0.061}), ("área urbana 0,01", {24: 0.01}), ("área urbana 0,1", {24: 0.1}))}
    mapa_c["sem cobertura (só relevo)"] = r["ls"]

    def testar(variantes, classe, alvo):
        return {k: {"muito_alta_mantida_pct": mantidas(classe, classificar(v, quintis(v))),
                    "auc": conferir(v, d["ocupada"], alvo, d["censo"], 0)["auc"]} for k, v in variantes.items()}

    n = np.bincount(d["cobertura"][d["trecho"] > 0], minlength=34)
    saida = {
        "natureza": "Resultado exploratório",
        "gerado_em_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fontes": ["ANA, ANADEM v1 (relevo, 30 m)", f"MapBiomas, {ANO_COBERTURA} (cobertura, 30 m)",
                   "SGB, setores de risco de Manaus", "IBGE, CNEFE 2022 (células ocupadas)",
                   "Fator C: Barbosa (2021), tese, UFPA, Tabela 7; solo exposto = 1 (referência da USLE)"],
        "cobertura_pct": {str(i): round(100 * n[i] / n.sum(), 1) for i in np.flatnonzero(n)},
        "erosao": {"cenarios": {k: areas(v, d["trecho"], d["areas_ha"]) for k, v in ce.items()}, "conferencia": conf_e,
                   "sensibilidade": testar(mapa_c, ce["atual"], d["erosao"])},
        "deslizamento": {"cenarios": {"atual": areas(cd, d["trecho"], d["areas_ha"])}, "conferencia": conf_d,
                         "sensibilidade": testar(sens, cd, d["deslizamento"])},
    }
    (PRODUCTS / "modelos_exploratorios.json").write_text(json.dumps(saida, ensure_ascii=False, indent=2), encoding="utf-8")
    publicar(saida, cd, d)
    np.savez_compressed(MDE.parent / "classes_modelos.npz", deslizamento=cd, **{f"erosao_{k}": v for k, v in ce.items()})
    print(json.dumps(saida, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
