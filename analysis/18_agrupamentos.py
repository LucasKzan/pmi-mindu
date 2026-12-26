#!/usr/bin/env python3
"""Agrupamentos espaciais (Moran global e concentração local) da exposição à inundação por setor censitário.

    python analysis/18_agrupamentos.py

Exposição = domicílios do levantamento de inundação / todos os domicílios do setor censitário,
os dois do CNEFE 2022 (espécies 1 e 2) e contados pela posição do ponto.
Entradas (fora do Git): data/raw/cnefe_2022/1302603_MANAUS.zip e data/raw/Adrielle_Dados/.
Saídas em data/products/, com cópia para o site: agrupamentos_setores.geojson e agrupamentos_resumo.json.
Resultado exploratório.
"""
import json
import shutil
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from esda import Moran
from libpysal.weights import Queen
from statsmodels.stats.multitest import multipletests

RAIZ = Path(__file__).resolve().parent.parent
RAW = RAIZ / "data" / "raw"
PRODUCTS = RAIZ / "data" / "products"
PUBLIC = RAIZ / "frontend" / "sigweb-dashboard" / "public" / "data"
UTM = 32720
MIN_DOMICILIOS = 20
PERMUTACOES = 9999
SEMENTE = 42
ALFA = 0.05
FAIXAS = (("Nenhum", -1, 0), ("Até 10%", 0, 10), ("10% a 30%", 10, 30), ("30% a 60%", 30, 60), ("Mais de 60%", 60, 100))


def domicilios_cnefe():
    with zipfile.ZipFile(RAW / "cnefe_2022" / "1302603_MANAUS.zip") as z, z.open("1302603_MANAUS.csv") as f:
        d = pd.read_csv(f, sep=";", usecols=["LATITUDE", "LONGITUDE", "COD_ESPECIE"])
    d = d[d.COD_ESPECIE.isin([1, 2])]
    return gpd.GeoDataFrame(geometry=gpd.points_from_xy(d.LONGITUDE, d.LATITUDE), crs=4674).to_crs(UTM)


def contar(pontos, setores):
    dentro = gpd.sjoin(pontos, setores[["CD_SETOR", "geometry"]], predicate="within")
    dentro = dentro[~dentro.index.duplicated()]
    return setores.CD_SETOR.map(dentro.groupby("CD_SETOR").size()).fillna(0).astype(int)


def p_local(y, vizinhos, permutacoes, semente=SEMENTE):
    """p bilateral de cada setor: soma dos vizinhos contra vizinhos sorteados entre os demais setores.

    Empates contam contra a significância. O G_Local do esda 2.10 não faz isso: com o setor e todos os
    vizinhos em zero ele devolve p = 1/(n+1), o que criaria centenas de falsos agrupamentos "baixos".
    Fixado o valor do próprio setor, este teste vale tanto para o Gi* quanto para o LISA.
    """
    rng = np.random.default_rng(semente)
    n = len(y)
    p, sinal = np.ones(n), np.zeros(n, dtype=int)
    for i, viz in enumerate(vizinhos):
        if len(viz) == 0:
            continue
        outros = np.delete(y, i)
        # sorteio sem reposição: repete só as linhas com índice repetido
        sorteio = rng.integers(0, n - 1, (permutacoes, len(viz)))
        while True:
            ordenado = np.sort(sorteio, axis=1)
            ruins = np.flatnonzero((np.diff(ordenado, axis=1) == 0).any(axis=1))
            if len(ruins) == 0:
                break
            sorteio[ruins] = rng.integers(0, n - 1, (len(ruins), len(viz)))
        soma, obs = outros[sorteio].sum(axis=1), y[viz].sum()
        alto = ((soma >= obs - 1e-9).sum() + 1) / (permutacoes + 1)
        baixo = ((soma <= obs + 1e-9).sum() + 1) / (permutacoes + 1)
        p[i], sinal[i] = min(1.0, 2 * min(alto, baixo)), 1 if alto < baixo else -1
    return p, sinal


def agrupar(gdf, coluna, permutacoes=PERMUTACOES):
    """Moran global e concentração local por setor; significância corrigida por FDR (Benjamini-Hochberg)."""
    w = Queen.from_dataframe(gdf, use_index=False, silence_warnings=True)
    y = gdf[coluna].to_numpy(dtype=float)
    vizinhos = [np.array(w.neighbors[i], dtype=int) for i in range(len(y))]
    w.transform = "r"
    np.random.seed(SEMENTE)
    moran = Moran(y, w, permutations=permutacoes)
    p, sinal = p_local(y, vizinhos, permutacoes)
    q = multipletests(p, alpha=ALFA, method="fdr_bh")[1]
    saida = pd.DataFrame({"p": np.round(p, 4), "q": np.round(q, 4)}, index=gdf.index)
    saida["classe"] = np.where(q > ALFA, "sem padrão significativo",
                               np.where(sinal > 0, "concentração alta", "concentração baixa"))
    return moran, saida, len(w.islands)


def main():
    setores = gpd.read_file(RAW / "Adrielle_Dados" / "setores_mindu.gpkg").to_crs(UTM)
    setores["CD_SETOR"] = setores.CD_SETOR.astype(str)
    lev = gpd.read_file(RAW / "Adrielle_Dados" / "Dcomicilios_afetados_inundacao.shp").to_crs(UTM)
    lev = lev[lev.COD_ESPECI.astype(int).isin([1, 2])]
    setores["domicilios"] = contar(domicilios_cnefe(), setores)
    setores["domicilios_expostos"] = contar(lev, setores)
    acima = setores.domicilios_expostos > setores.domicilios
    setores["exposicao_pct"] = (100 * setores.domicilios_expostos / setores.domicilios.where(setores.domicilios > 0)).clip(upper=100)

    com_dado = setores[setores.domicilios >= MIN_DOMICILIOS].reset_index(drop=True)
    moran, locais, ilhas = agrupar(com_dado, "exposicao_pct")
    com_dado = pd.concat([com_dado, locais], axis=1)
    tudo = setores.merge(com_dado[["CD_SETOR", "classe", "p", "q"]], on="CD_SETOR", how="left")
    tudo["classe"] = tudo.classe.fillna("sem dado")
    tudo.loc[tudo.domicilios < MIN_DOMICILIOS, "exposicao_pct"] = np.nan
    tudo["exposicao_pct"] = tudo.exposicao_pct.round(1)

    resumo = {
        "natureza": "Resultado exploratório",
        "gerado_em_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "variavel": "domicílios do levantamento de inundação ÷ domicílios do setor censitário (CNEFE 2022, espécies 1 e 2)",
        "fontes": ["IBGE, CNEFE e malha de setores do Censo 2022", "Levantamento dos pesquisadores (domicílios em área de inundação)"],
        "metodo": {"vizinhanca": "contiguidade (Queen)", "permutacoes": PERMUTACOES, "semente": SEMENTE,
                   "correcao": "FDR (Benjamini-Hochberg), 5%", "minimo_domicilios": MIN_DOMICILIOS},
        "moran_global": {"indice": round(float(moran.I), 3), "esperado_ao_acaso": round(float(moran.EI), 4), "p": round(float(moran.p_sim), 4)},
        "setores": {"total": len(tudo), "analisados": len(com_dado), "sem_vizinho": ilhas, "expostos_acima_do_total": int(acima.sum())},
        "domicilios": {"total": int(tudo.domicilios.sum()), "expostos": int(tudo.domicilios_expostos.sum())},
        "classes": {k: {"setores": int(len(g)), "domicilios": int(g.domicilios.sum()), "expostos": int(g.domicilios_expostos.sum())}
               for k, g in tudo.groupby("classe")},
        "faixas": [{"nome": nome, "setores": int(len(f)), "domicilios_expostos": int(f.domicilios_expostos.sum())}
                   for nome, de, ate in FAIXAS for f in [tudo[(tudo.exposicao_pct > de) & (tudo.exposicao_pct <= ate)]]],
        "p_menor_que_5pct_sem_correcao": int((tudo.p <= ALFA).sum()),
    }
    colunas = ["CD_SETOR", "NM_BAIRRO", "domicilios", "domicilios_expostos", "exposicao_pct", "classe", "p", "q", "geometry"]
    tudo["geometry"] = tudo.geometry.simplify(2, preserve_topology=True)
    tudo[colunas].to_crs(4326).to_file(PRODUCTS / "agrupamentos_setores.geojson", driver="GeoJSON", COORDINATE_PRECISION=6)
    (PRODUCTS / "agrupamentos_resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.copy(PRODUCTS / "agrupamentos_setores.geojson", PUBLIC / "mapa")
    shutil.copy(PRODUCTS / "agrupamentos_resumo.json", PUBLIC)
    print(json.dumps(resumo, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
