#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Área urbanizada da sub-bacia do Mindu (MapBiomas Coleção 10, classe 24) e cruzamento com o HAND.

Entradas: data/raw/mapbiomas_gee/mapbiomas_c10_mindu_2000_2024.tif e ..._1985.tif (analysis/gee/02_mapbiomas_mindu.js)
          e os rasters usados por analysis/15_hand_anadem.py.
Saída:    data/products/area_urbanizada_mapbiomas.json, lida por analysis/10_modelagem_hand_ols_prioridades.py.

Cada célula de 30 m do MapBiomas recebe o HAND do ponto central. A área é a fração das células do setor
multiplicada pela área oficial dele. Os cenários de 2029 são projeções, não medições.
"""

import hashlib
import json
from datetime import datetime, timezone
from importlib import import_module

import geopandas as gpd
import numpy as np
import rasterio
from scipy.ndimage import distance_transform_edt

m10 = import_module("10_modelagem_hand_ols_prioridades")
m15 = import_module("15_hand_anadem")

MAPA = m15.RAIZ / "data/raw/mapbiomas_gee/mapbiomas_c10_mindu_2000_2024.tif"
MAPA_1985 = MAPA.with_name("mapbiomas_c10_mindu_1985.tif")
ANOS = list(range(2000, 2025))
URBANO, AGUA = 24, 33
SEMENTE = 42


def medir_series(urbano, setores):
    """Área urbanizada (ha) por setor e ano."""
    return {c: [round(float(ano[s["mascara"]].mean()) * s["area_ha"], 2) for ano in urbano] for c, s in setores.items()}


def expandir(urbano, elegivel, n, desempate):
    """Marca como urbanas as n células elegíveis mais próximas da mancha atual (empates por sorteio fixo)."""
    distancia = distance_transform_edt(~urbano)
    linhas, colunas = np.nonzero(elegivel)
    ordem = np.lexsort((desempate[linhas, colunas], distancia[linhas, colunas]))[:n]
    novo = urbano.copy()
    novo[linhas[ordem], colunas[ordem]] = True
    return novo, len(ordem)


def exposicao(urbano, hand, corte, setores):
    """Área urbanizada dentro do corte e parte da área urbanizada do setor que ela representa."""
    saida = {}
    for c, s in setores.items():
        m = s["mascara"]
        total, dentro = float(urbano[m].mean()) * s["area_ha"], float((urbano & (hand <= corte))[m].mean()) * s["area_ha"]
        saida[c] = {"area_construida_total_ha": round(total, 2), "area_construida_suscetivel_ha": round(dentro, 2),
                    "exposicao_relativa_pct": round(100 * dentro / total, 2) if total else 0.0}
    return saida


def main() -> None:
    for arquivo in (MAPA, MAPA_1985):
        if not arquivo.exists():
            raise SystemExit(f"Falta {arquivo.relative_to(m15.RAIZ)}. Gere com analysis/gee/02_mapbiomas_mindu.js.")
    with rasterio.open(MAPA) as src:
        if src.descriptions != tuple(f"a{a}" for a in ANOS):
            raise SystemExit(f"Bandas inesperadas: {src.descriptions}")
        classes, t, crs = src.read(), src.transform, src.crs
    forma = classes.shape[1:]
    with rasterio.open(MAPA_1985) as src:
        if src.transform != t or src.shape != forma:
            raise SystemExit("O mapa de 1985 não está na mesma grade da série.")
        urbano_1985 = src.read(1) == URBANO
    urbano = classes == URBANO

    cursos = gpd.read_file(m15.PROCESSED / "cursos_mindu.geojson").to_crs(crs).set_index("codigo")
    setores = {c: {"mascara": m15.dentro_de([cursos.geometry[c]], forma, t), "area_ha": float(cursos.area_km2[c]) * 100}
               for c in m15.CURSOS}
    na_bacia = np.logical_or.reduce([s["mascara"] for s in setores.values()])

    # HAND no centro de cada célula do MapBiomas
    linhas, colunas = np.indices(forma)
    x, y = t.c + t.a * (colunas.ravel() + 0.5), t.f + t.e * (linhas.ravel() + 0.5)
    centros = gpd.GeoSeries(gpd.points_from_xy(x, y), crs=crs)

    def no_mapa(raster, transform, crs_raster):
        p = centros.to_crs(crs_raster)
        return m15.amostrar(raster, transform, p.x, p.y).reshape(forma)

    with rasterio.open(m15.MDE) as src:
        corrigido, fluxo = m15.corrigir_e_direcionar(src.read(1), src.transform, latlon=True)
        hands = {li: no_mapa(m15.calcular_hand(corrigido, fluxo, li)[0], src.transform, src.crs) for li, _ in m15.LIMIARES}
    with rasterio.open(m15.HAND_ANA) as src:
        ana = no_mapa(np.where(src.read(1) == src.nodata, np.nan, src.read(1)), src.transform, src.crs)

    series = medir_series(urbano, setores)
    regressoes = {c: m10.ajustar_ols_area_construida(ANOS, v) for c, v in series.items()}

    # Cenários: o mesmo acréscimo por setor, com ou sem permissão de ocupar a área suscetível de referência
    base, agua = urbano[-1], classes[-1] == AGUA
    suscetivel_ref = hands[m15.LIMIAR_REF] <= m15.CORTE_REF
    desempate = np.random.default_rng(SEMENTE).random(forma)
    tendencia, contencao, alocacao = base.copy(), base.copy(), {}
    for c, s in setores.items():
        celula_ha = s["area_ha"] / int(s["mascara"].sum())
        n = round(regressoes[c]["acrescimo_projetado_5a_ha"] / celula_ha)
        livre = s["mascara"] & ~base & ~agua
        novo_t, nt = expandir(base, livre, n, desempate)
        novo_c, nc = expandir(base, livre & ~suscetivel_ref, n, desempate)
        tendencia |= novo_t
        contencao |= novo_c
        alocacao[c] = {"acrescimo_projetado_ha": regressoes[c]["acrescimo_projetado_5a_ha"],
                       "area_livre_elegivel_ha": round(int(livre.sum()) * celula_ha, 2),
                       "alocado_tendencia_ha": round(nt * celula_ha, 2), "alocado_contencao_ha": round(nc * celula_ha, 2)}

    cenarios = {"CEN-REF": base, "CEN-TEND-5A": tendencia, "CEN-CONT-5A": contencao}
    combinacoes = {
        f"CFG-{i:02d}-L{li + 1}-H{ci + 1}": {
            cen: exposicao(mapa, hands[limiar], corte, setores) for cen, mapa in cenarios.items()}
        for i, (li, limiar, ci, corte) in enumerate(
            ((li, limiar, ci, corte) for li, (limiar, _) in enumerate(m15.LIMIARES)
             for ci, (corte, _) in enumerate(m15.CORTES)), 1)
    }
    saida = {
        "versao_protocolo": "1.0.0",
        "data_geracao_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "natureza_dados": "Medida em mapas do MapBiomas Coleção 10",
        "fonte": {
            "produto": "MapBiomas Coleção 10, cobertura e uso da terra, 30 m, classe 24 (área urbanizada)",
            "acervo": "projects/mapbiomas-public/assets/brazil/lulc/v1", "licenca": "CC BY 4.0", "acesso_em": "2026-12-26",
            "sha256_recorte": hashlib.sha256(MAPA.read_bytes()).hexdigest(),
            "sha256_recorte_1985": hashlib.sha256(MAPA_1985.read_bytes()).hexdigest(),
        },
        "limites": "A classe 24 indica malha urbana: inclui ruas, quintais e lotes, e não equivale a área impermeável. A "
                   "acurácia do MapBiomas não foi medida para o Mindu.",
        "anos": ANOS,
        "area_urbanizada_ha": series,
        "area_urbanizada_1985_ha": {c: v[0] for c, v in medir_series([urbano_1985], setores).items()},
        "celulas_que_deixaram_de_ser_urbanas_por_ano": [
            int((urbano[i] & ~urbano[i + 1] & na_bacia).sum()) for i in range(len(ANOS) - 1)],
        "regressoes": regressoes,
        "hand_ana_x_area_urbanizada": [
            {"ano": ano, "corte_altura_hand_m": corte, "setores": exposicao(urbano[ANOS.index(ano)], ana, corte, setores)}
            for ano in (2000, 2024) for corte, _ in m15.CORTES],
        "alocacao_cenarios": alocacao,
        "exposicao_por_combinacao": combinacoes,
    }
    (m15.PRODUCTS / "area_urbanizada_mapbiomas.json").write_text(
        json.dumps(saida, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: saida[k] for k in ("regressoes", "hand_ana_x_area_urbanizada", "alocacao_cenarios")},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
