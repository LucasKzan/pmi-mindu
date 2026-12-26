#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
15_hand_anadem.py
===============================================================================
HAND (altura acima da drenagem mais próxima) da sub-bacia do Igarapé do Mindu,
calculado sobre o relevo ANADEM v1 (30 m, ANA/UFRGS).

    pip install geopandas rasterio scipy pyflwdir==0.6.0
    python analysis/15_hand_anadem.py --baixar   # 1ª vez: lê ~1,6 MB do servidor da ANA
    python analysis/15_hand_anadem.py --baixar-hand-ana   # 1ª vez: ~200 MB de tráfego
    python analysis/15_hand_anadem.py            # recalcula a partir dos recortes locais

Entrada:  data/raw/anadem/anadem_v1_mindu.tif (recorte, fora do Git)
          data/raw/anadem/hand_ana_mindu.tif (recorte do HAND da ANA, fora do Git)
Saídas:   data/products/hand_anadem.json e data/products/hand_anadem.geojson

O HAND da ANA é o principal; as nove configurações calculadas aqui medem a sensibilidade.
analysis/10_modelagem_hand_ols_prioridades.py lê este resultado e alimenta painel e API.
Método, conferências e limites: docs/08_HAND_ANADEM_ANTES_E_DEPOIS.md
"""

import argparse
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import numpy as np
import pyflwdir
import rasterio
from rasterio.features import geometry_mask, shapes
from rasterio.merge import merge
from rasterio.windows import Window, from_bounds
from scipy.ndimage import distance_transform_edt
from shapely import set_precision, union_all
from shapely.geometry import LineString, box, shape

RAIZ = Path(__file__).resolve().parent.parent
PROCESSED = RAIZ / "data" / "processed"
PRODUCTS = RAIZ / "data" / "products"
MDE = RAIZ / "data" / "raw" / "anadem" / "anadem_v1_mindu.tif"
HAND_ANA = MDE.with_name("hand_ana_mindu.tif")
PONTOS = RAIZ / "frontend" / "sigweb-dashboard" / "public" / "data" / "pontos_inundacao_cota.json"

URL_TILE = "https://metadados.snirh.gov.br/files/anadem_v1_tiles/anadem_v1_{}.tif"
URL_HAND_ANA = "https://metadados.snirh.gov.br/files/5fd2b554-8576-4f14-b387-96036c69a08b/hand.tif"
TILES = ("20M", "21M")  # a bacia cruza o meridiano 60° O, divisa entre os dois
UTM = 32720  # mesma projeção do limite oficial da bacia
FOLGA_M = 2000
NODATA = -9999.0
GDAL_REMOTO = {"GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR", "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".tif",
               "GDAL_HTTP_MAX_RETRY": "5", "GDAL_HTTP_RETRY_DELAY": "2"}

LIMIARES = ((5.0, "0,5x Referência (5 ha)"), (10.0, "1,0x Referência (10 ha)"), (20.0, "2,0x Referência (20 ha)"))
CORTES = ((2.0, "Inferior (2,0 m)"), (4.0, "Referência (4,0 m)"), (6.0, "Superior (6,0 m)"))
LIMIAR_REF, CORTE_REF = 10.0, 4.0
MANCHA_MINIMA_M2 = 2000  # só na camada do mapa: manchas de 1 ou 2 células somem; as áreas do JSON usam todas
CURSOS = ("alto_curso", "medio_curso", "baixo_curso")
# Única rua de alagamento noticiado que o OpenStreetMap localiza sem ambiguidade (via 50074597, © OpenStreetMap, ODbL)
RUA_LEONIDAS = [[-59.9383, -3.03349], [-59.936786, -3.034324], [-59.93606, -3.034718]]
TIPOS_HIDRICOS = "Inunda|Enchente|Alagamento|Enxurrada"


# ----------------------------------------------------------------------------- relevo e HAND
def baixar_recorte(bacia_utm) -> None:
    """Lê do servidor da ANA só os blocos que cobrem a bacia com folga e grava o recorte."""
    limites = gpd.GeoSeries([box(*bacia_utm.buffer(FOLGA_M).bounds)], crs=UTM).to_crs(4326).total_bounds
    with rasterio.Env(**GDAL_REMOTO):
        origens = [rasterio.open(URL_TILE.format(t)) for t in TILES]
        try:
            res = origens[0].res[0]
            desvio = (origens[1].bounds.left - origens[0].bounds.left) / res
            if abs(desvio - round(desvio)) > 0.01:
                raise RuntimeError("As grades dos dois tiles não coincidem; a junção exigiria reamostragem.")
            # Alinha a janela à grade original: nenhum valor de altitude é reamostrado
            x0, y0 = origens[0].bounds.left, origens[0].bounds.top
            oeste, sul, leste, norte = limites
            janela = (x0 + np.floor((oeste - x0) / res) * res, y0 - np.ceil((y0 - sul) / res) * res,
                      x0 + np.ceil((leste - x0) / res) * res, y0 - np.floor((y0 - norte) / res) * res)
            dados, transform = merge(origens, bounds=janela, nodata=NODATA)
            perfil = {"driver": "GTiff", "count": 1, "dtype": "float32", "crs": origens[0].crs, "nodata": NODATA,
                      "height": dados.shape[1], "width": dados.shape[2], "transform": transform,
                      "compress": "deflate"}
        finally:
            for o in origens:
                o.close()
    MDE.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(MDE, "w", **perfil) as destino:
        destino.write(dados.astype("float32"))


def baixar_hand_ana(bacia_utm) -> None:
    """Recorta o HAND publicado pela ANA. O arquivo é gravado linha a linha, daí o tráfego de ~200 MB."""
    with rasterio.Env(**GDAL_REMOTO), rasterio.open(URL_HAND_ANA) as src:
        limites = gpd.GeoSeries([bacia_utm.buffer(100)], crs=UTM).to_crs(src.crs).total_bounds
        w = from_bounds(*limites, src.transform)
        w = Window(int(w.col_off), int(w.row_off), int(w.width) + 2, int(w.height) + 2)
        perfil = {"driver": "GTiff", "count": 1, "dtype": "float32", "crs": src.crs, "nodata": src.nodata,
                  "height": int(w.height), "width": int(w.width), "transform": src.window_transform(w),
                  "compress": "deflate"}

    def ler_faixa(inicio):
        altura = min(20, int(w.height) - inicio)
        with rasterio.Env(**GDAL_REMOTO), rasterio.open(URL_HAND_ANA) as origem:
            return origem.read(1, window=Window(w.col_off, w.row_off + inicio, w.width, altura))

    with ThreadPoolExecutor(4) as fila:
        dados = np.vstack(list(fila.map(ler_faixa, range(0, int(w.height), 20))))
    HAND_ANA.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(HAND_ANA, "w", **perfil) as destino:
        destino.write(dados, 1)


def corrigir_e_direcionar(mde, transform, latlon=True):
    """Preenche depressões (Wang & Liu, 2006) e devolve (relevo corrigido, direções de fluxo D8).

    A direção sai do próprio preenchimento: cada célula escoa para o vizinho de cota mais baixa.
    """
    corrigido, d8 = pyflwdir.dem.fill_depressions(mde.astype("float32"), nodata=NODATA)
    return corrigido, pyflwdir.from_array(d8, ftype="d8", transform=transform, latlon=latlon)


def calcular_hand(corrigido, fluxo, limiar_ha):
    """Drenagem = células com área de contribuição >= limiar. Devolve (HAND em m, máscara da drenagem)."""
    drenagem = fluxo.upstream_area("ha") >= limiar_ha
    hand = fluxo.hand(drenagem, corrigido)
    # A biblioteca mede até a borda da janela quando o caminho não passa por drenagem: vira "sem valor"
    alcanca = drenagem.ravel().copy()
    jusante = fluxo.idxs_ds
    for i in fluxo.idxs_seq:  # de jusante para montante
        alcanca[i] |= alcanca[jusante[i]]
    return np.where(alcanca.reshape(hand.shape), hand, np.nan), drenagem


def extensao_km(fluxo, mascara):
    """Comprimento dos canais da máscara: distância de cada célula até a seguinte a jusante."""
    ate_a_saida = fluxo.distnc.ravel()
    trecho = ate_a_saida - ate_a_saida[fluxo.idxs_ds]
    return float(trecho[mascara.ravel()].sum()) / 1000


def amostrar(raster, transform, lon, lat):
    """Valor da célula que contém cada ponto; NaN fora da grade."""
    col, lin = ~transform * (np.asarray(lon, dtype=float), np.asarray(lat, dtype=float))
    col, lin = np.floor(col).astype(int), np.floor(lin).astype(int)
    dentro = (lin >= 0) & (lin < raster.shape[0]) & (col >= 0) & (col < raster.shape[1])
    valores = np.full(len(col), np.nan)
    valores[dentro] = raster[lin[dentro], col[dentro]]
    return valores


# ----------------------------------------------------------------------------- saídas e conferências
def dentro_de(geometrias, forma, transform, tocar=False):
    return geometry_mask(geometrias, forma, transform, invert=True, all_touched=tocar)


def pct(parte, todo):
    return round(100.0 * float(parte) / float(todo), 2) if todo else None


def medir_configuracoes(hands, area_ha, setores, dom_hand, dom_setor):
    configs = []
    for i, (limiar, rot_limiar) in enumerate(LIMIARES, 1):
        for j, (corte, rot_corte) in enumerate(CORTES, 1):
            areas, domicilios = {}, {}
            suscetivel, dom_dentro = hands[limiar] <= corte, dom_hand[limiar] <= corte
            for codigo, s in setores.items():
                ha = float(area_ha[suscetivel & s["mascara"]].sum())
                areas[codigo] = {"area_suscetivel_ha": round(ha, 2),
                                 "proporcao_setor_pct": pct(ha, s["area_total_ha"])}
                do_setor = dom_setor == codigo
                n = int((dom_dentro & do_setor).sum())
                domicilios[codigo] = {"domicilios": n, "proporcao_setor_pct": pct(n, do_setor.sum())}
            total = int(dom_dentro.sum())
            configs.append({
                "codigo": f"CFG-{len(configs) + 1:02d}-L{i}-H{j}",
                "eh_referencia": limiar == LIMIAR_REF and corte == CORTE_REF,
                "admissivel": True,
                "limiar_drenagem": rot_limiar,
                "limiar_area_ha": limiar,
                "limiar_celulas_30m": round(limiar * 1e4 / 900),
                "corte_altura_hand_m": corte,
                "corte_rotulo": rot_corte,
                "areas_por_setor": areas,
                "domicilios_por_setor": domicilios,
                "domicilios_total": total,
                "domicilios_total_pct": pct(total, len(dom_setor)),
            })
    return configs


def conferir_drenagem(drenagens, fluxo, transform, bacia_mask, rede, forma, passo_m):
    """Concordância com a rede mapeada, nos dois sentidos, ao lado do que o acaso daria."""
    rede_mask = dentro_de(rede.geometry, forma, transform, tocar=True)
    dist_rede = distance_transform_edt(~rede_mask, sampling=passo_m)
    saida = []
    for limiar, dren in drenagens.items():
        dist_calc = distance_transform_edt(~dren, sampling=passo_m)
        linha = {"limiar_area_ha": limiar, "extensao_calculada_km": round(extensao_km(fluxo, dren & bacia_mask), 1)}
        for tol in (30, 60, 90):
            linha[f"tolerancia_{tol}m"] = {
                "calculada_perto_da_mapeada_pct": pct((dist_rede[dren & bacia_mask] <= tol).sum(),
                                                      (dren & bacia_mask).sum()),
                "acaso_calculada_pct": pct((dist_rede[bacia_mask] <= tol).sum(), bacia_mask.sum()),
                "mapeada_perto_da_calculada_pct": pct((dist_calc[rede_mask & bacia_mask] <= tol).sum(),
                                                      (rede_mask & bacia_mask).sum()),
                "acaso_mapeada_pct": pct((dist_calc[bacia_mask] <= tol).sum(), bacia_mask.sum()),
            }
        saida.append(linha)
    return saida


def conferir_cprm(hand, area_ha, transform, bacia_mask, risco):
    """Quanto da área de risco do SGB/CPRM cai em cada corte, por tipo de processo."""
    hidrico = risco["TIPOLOGIA"].str.contains(TIPOS_HIDRICOS, case=False, na=False)
    saida = {}
    for nome, sel in (("processo_hidrico", hidrico), ("so_deslizamento_ou_erosao", ~hidrico)):
        geoms = risco.geometry[sel]
        m = dentro_de(geoms, hand.shape, transform, tocar=True) & bacia_mask
        por_poligono = [dentro_de([g], hand.shape, transform, tocar=True) for g in geoms]
        saida[nome] = {
            "poligonos": int(sel.sum()),
            "hand_mediano_m": round(float(np.nanmedian(hand[m])), 2),
            "por_corte": [{
                "corte_altura_hand_m": c,
                "area_dentro_pct": pct(area_ha[m & (hand <= c)].sum(), area_ha[m].sum()),
                "poligonos_tocados": sum(bool((hand[p] <= c).any()) for p in por_poligono),
            } for c, _ in CORTES],
        }
    saida["bacia_inteira_pct"] = [{
        "corte_altura_hand_m": c,
        "area_dentro_pct": pct(area_ha[bacia_mask & (hand <= c)].sum(), area_ha[bacia_mask].sum()),
    } for c, _ in CORTES]
    return saida


def medir_hand_ana(setores, crs, lon, lat, dom_setor, risco):
    """HAND da ANA por setor, medido na grade original dela (30 m, projeção de área equivalente).

    Área = fração das células do setor dentro do corte x área oficial do setor.
    Valores negativos (canal acima do terreno vizinho) contam como área baixa.
    """
    with rasterio.open(HAND_ANA) as src:
        raster, t, crs_ana = np.where(src.read(1) == src.nodata, np.nan, src.read(1)), src.transform, src.crs
    px = gpd.GeoSeries(gpd.points_from_xy(lon, lat), crs=4326).to_crs(crs_ana)
    dom = amostrar(raster, t, px.x, px.y)
    mascaras = {c: dentro_de(gpd.GeoSeries([s["linha"].geometry], crs=crs).to_crs(crs_ana), raster.shape, t)
                for c, s in setores.items()}
    cortes = []
    for corte, rotulo in CORTES:
        areas, domicilios = {}, {}
        for c, s in setores.items():
            fracao = float((raster[mascaras[c]] <= corte).mean())
            areas[c] = {"area_suscetivel_ha": round(fracao * s["area_total_ha"], 2),
                        "proporcao_setor_pct": round(100 * fracao, 2)}
            n = int(((dom <= corte) & (dom_setor == c)).sum())
            domicilios[c] = {"domicilios": n, "proporcao_setor_pct": pct(n, (dom_setor == c).sum())}
        total_ha = sum(a["area_suscetivel_ha"] for a in areas.values())
        cortes.append({
            "corte_altura_hand_m": corte, "corte_rotulo": rotulo, "eh_referencia": corte == CORTE_REF,
            "area_suscetivel_ha": round(total_ha, 2),
            "proporcao_bacia_pct": pct(total_ha, sum(s["area_total_ha"] for s in setores.values())),
            "areas_por_setor": areas, "domicilios_por_setor": domicilios,
            "domicilios_total": int((dom <= corte).sum()), "domicilios_total_pct": pct((dom <= corte).sum(), len(dom)),
        })
    na_bacia = np.logical_or.reduce(list(mascaras.values()))
    bacia = raster[na_bacia]
    rua = gpd.GeoSeries([LineString(RUA_LEONIDAS)], crs=4326).to_crs(crs_ana).iloc[0]
    passos = [rua.interpolate(d) for d in np.arange(0, rua.length, 10)]
    na_rua = amostrar(raster, t, [p.x for p in passos], [p.y for p in passos])
    return {
        "natureza_dados": "Publicada pela ANA e medida nos setores do Mindu",
        "produto": "HAND da ANA, derivado do ANADEM (30 m)",
        "fonte": URL_HAND_ANA, "acesso_em": "2026-12-26",
        "limite_do_registro": "O arquivo é público, mas o registro nacional não está aberto no catálogo da ANA; "
                              "título e ano não foram confirmados.",
        "drenagem": {
            "metodo": "TPS (área de contribuição mínima, máxima e posição no relevo), D8, TerraHidro 5 (INPE)",
            "area_minima_ha": 9.0, "area_sempre_drenagem_ha": 90.0,
            "origem_dos_valores": "Medidos pelo SIGWEB em tps.tif e d8ca.tif, publicados junto com o HAND: menor área "
                                  "na drenagem de 100 células e maior área fora dela de 989 células de 900 m². O método "
                                  "vem dos registros irmãos da ANA (Guaíba e RS).",
        },
        "celulas_negativas_pct": pct((bacia < 0).sum(), bacia.size), "valor_minimo_m": round(float(np.nanmin(bacia)), 2),
        "celulas_sem_valor": int(np.isnan(bacia).sum()),
        "cortes": cortes,
        "areas_risco_cprm": conferir_cprm(raster, np.full(raster.shape, 0.09), t, na_bacia, risco.to_crs(crs_ana)),
        "rua_leonidas": {
            "extensao_m": round(rua.length), "hand_minimo_m": round(float(na_rua.min()), 2),
            "hand_mediano_m": round(float(np.median(na_rua)), 2),
            "extensao_dentro_pct": [{"corte_altura_hand_m": c, "pct": pct((na_rua <= c).sum(), len(na_rua))} for c, _ in CORTES],
        },
    }


def medir_consistencia(hands, area_ha, setores):
    """C(x): em quantas das nove configurações cada célula é suscetível."""
    votos = sum((hands[li] <= c).astype(int) for li, _ in LIMIARES for c, _ in CORTES)
    saida = {}
    for codigo, s in setores.items():
        v, a = votos[s["mascara"]], area_ha[s["mascara"]]
        plena, alguma = float(a[v == 9].sum()), float(a[v > 0].sum())
        saida[codigo] = {
            "setor": s["linha"]["curso"], "area_total_ha": s["area_total_ha"], "k_configuracoes_admissiveis": 9,
            "area_concordancia_plena_c1_ha": round(plena, 2), "area_dependente_config_ha": round(alguma - plena, 2),
            "area_em_alguma_config_ha": round(alguma, 2), "area_em_nenhuma_config_ha": round(float(a[v == 0].sum()), 2),
            "iou_extremos_min_max": round(plena / alguma, 4),
        }
    return saida


def conferir_hand_ana(hands, transform, crs, bacia_mask, lon, lat):
    """Compara, célula a célula, com o HAND publicado pela ANA sobre o mesmo relevo."""
    lin, col = np.nonzero(bacia_mask)
    x, y = transform * (col + 0.5, lin + 0.5)
    with rasterio.open(HAND_ANA) as src:
        raster = np.where(src.read(1) == src.nodata, np.nan, src.read(1))

        def valor(lons, lats):
            px = gpd.GeoSeries(gpd.points_from_xy(lons, lats), crs=crs).to_crs(src.crs)
            return amostrar(raster, src.transform, px.x, px.y)

        ana, dom_ana = valor(x, y), valor(lon, lat)
    validas = ~np.isnan(ana)
    ana = ana[validas]
    saida = {"fonte": URL_HAND_ANA, "celulas_comparadas_pct": pct(validas.sum(), len(validas)),
             "ana": [{"corte_altura_hand_m": c, "bacia_dentro_pct": pct((ana <= c).sum(), len(ana)),
                      "domicilios": int((dom_ana <= c).sum())} for c, _ in CORTES],
             "concordancia": []}
    for limiar, hand in hands.items():
        nosso = hand[lin, col][validas]
        for c, _ in CORTES:
            a, b = nosso <= c, ana <= c
            saida["concordancia"].append({
                "limiar_area_ha": limiar, "corte_altura_hand_m": c, "celulas_iguais_pct": pct((a == b).sum(), len(a)),
                "iou_pct": pct((a & b).sum(), (a | b).sum())})
    return saida


def camada_mapa(hand, area_ha, transform, crs, bacia_mask, bacia_utm):
    """Manchas acumuladas (até 6, 4 e 2 m) do limiar de referência; a menor vem por último, para ficar por cima."""
    linhas = []
    for corte, rotulo in reversed(CORTES):
        mancha = bacia_mask & (hand <= corte)
        geoms = [shape(g) for g, _ in shapes(mancha.astype("uint8"), mask=mancha, transform=transform)]
        partes = gpd.GeoSeries(geoms, crs=crs).to_crs(UTM)
        geom = union_all(partes[partes.area > MANCHA_MINIMA_M2].values).intersection(bacia_utm)
        linhas.append({
            "corte_altura_hand_m": corte, "corte_rotulo": rotulo, "limiar_area_ha": LIMIAR_REF,
            "eh_referencia": corte == CORTE_REF, "area_ha": round(float(area_ha[mancha].sum()), 2),
            "fonte": "ANADEM v1 30 m (ANA/UFRGS)", "geometry": geom.simplify(20).buffer(0),
        })
    camada = gpd.GeoDataFrame(linhas, crs=UTM).to_crs(4326)
    camada["geometry"] = set_precision(camada.geometry.values, 1e-5)
    return camada


def main() -> None:
    args = argparse.ArgumentParser(description=__doc__.splitlines()[3])
    args.add_argument("--baixar", action="store_true", help="baixa o recorte do ANADEM do servidor da ANA")
    args.add_argument("--baixar-hand-ana", action="store_true", help="baixa o recorte do HAND da ANA")
    args = args.parse_args()

    ler = lambda nome: gpd.read_file(PROCESSED / nome)  # noqa: E731
    bacia, cursos, rede, risco = map(ler, ("bacia_mindu_oficial.geojson", "cursos_mindu.geojson",
                                           "rede_drenagem_mindu.geojson", "areas_risco_cprm.geojson"))
    bacia_utm = union_all(bacia.to_crs(UTM).geometry.values)
    if args.baixar:
        baixar_recorte(bacia_utm)
    if args.baixar_hand_ana:
        baixar_hand_ana(bacia_utm)
    for arquivo, opcao in ((MDE, "--baixar"), (HAND_ANA, "--baixar-hand-ana")):
        if not arquivo.exists():
            raise SystemExit(f"Falta {arquivo.relative_to(RAIZ)}. Rode com {opcao} (servidor da ANA).")

    with rasterio.open(MDE) as src:
        mde, transform, crs = src.read(1), src.transform, src.crs
    if (mde == NODATA).any():
        print(f"Aviso: {(mde == NODATA).sum()} células sem dado no recorte.")
    bacia, cursos, rede, risco = (g.to_crs(crs) for g in (bacia, cursos, rede, risco))

    corrigido, fluxo = corrigir_e_direcionar(mde, transform, latlon=True)
    # Área da célula em UTM, como as áreas oficiais do projeto (varia menos de 0,1% dentro da bacia)
    x, y = transform * (mde.shape[1] // 2, mde.shape[0] // 2)
    celula = gpd.GeoSeries([box(x, y + transform.e, x + transform.a, y)], crs=crs).to_crs(UTM)
    area_ha = np.full(mde.shape, celula.area.iloc[0] / 1e4)
    resultado = {limiar: calcular_hand(corrigido, fluxo, limiar) for limiar, _ in LIMIARES}
    hands = {k: v[0] for k, v in resultado.items()}
    drenagens = {k: v[1] for k, v in resultado.items()}
    bacia_mask = dentro_de(bacia.geometry, mde.shape, transform)

    setores = {}
    for codigo in CURSOS:
        linha = cursos[cursos["codigo"] == codigo].iloc[0]
        setores[codigo] = {"linha": linha, "area_total_ha": round(float(linha["area_km2"]) * 100, 2),
                           "mascara": dentro_de([linha.geometry], mde.shape, transform)}

    lat, lon, cota = np.array(json.loads(PONTOS.read_text(encoding="utf-8")), dtype=float).T
    pontos = gpd.GeoDataFrame(geometry=gpd.points_from_xy(lon, lat), crs=4326).to_crs(UTM)
    # "nearest": as coordenadas públicas têm 5 casas decimais e poucos pontos caem sobre a divisa
    junto = pontos.sjoin_nearest(cursos[["codigo", "geometry"]].to_crs(UTM), distance_col="dist_m")
    junto = junto[~junto.index.duplicated()].sort_index()
    dom_setor = junto["codigo"].to_numpy()
    dom_hand = {k: amostrar(h, transform, lon, lat) for k, h in hands.items()}
    dif_cota = amostrar(mde, transform, lon, lat) - cota

    configs = medir_configuracoes(hands, area_ha, setores, dom_hand, dom_setor)
    lat_media = np.radians(transform.f + transform.e * mde.shape[0] / 2)
    passo_m = (abs(transform.e) * 110_574, transform.a * 111_320 * np.cos(lat_media))
    preenchido = corrigido - mde
    ref = hands[LIMIAR_REF]

    saida = {
        "versao_protocolo": "HAND-ANADEM 2.0",
        "data_geracao_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "natureza_dados": "Calculada sobre relevo ANADEM v1 (ANA/UFRGS)",
        "aviso_transparencia": "Troca dos valores simulados decidida pelos autores em 2026-12-26, aguardando o "
                               "orientador. Não é mapa de inundação: o erro "
                               "vertical do relevo é da mesma ordem dos cortes de 2, 4 e 6 m.",
        "interpretacao_hand": "O HAND representa suscetibilidade topográfica relativa à drenagem local. NÃO representa "
                              "profundidade de lâmina d'água, probabilidade anual, período de retorno ou cota do Rio "
                              "Negro (Seções 5.6.1, 5.6.3 e 5.6.4).",
        "relevo": {
            "produto": "ANADEM v1", "resolucao_m": 30, "datum_vertical": "EGM2008",
            "origem": [URL_TILE.format(t) for t in TILES],
            "pagina": "https://www.ufrgs.br/hge/download-anadem/",
            "recorte_sha256_altitudes": hashlib.sha256(mde.astype("<f4").tobytes()).hexdigest(),
            "forma_celulas": list(mde.shape),
            "biblioteca": f"pyflwdir {pyflwdir.__version__}",
            "area_corrigida_na_bacia_pct": pct((preenchido[bacia_mask] > 0.01).sum(), bacia_mask.sum()),
            "area_corrigida_mais_de_2m_pct": pct((preenchido[bacia_mask] > 2).sum(), bacia_mask.sum()),
            "suscetivel_ref_em_celula_corrigida_mais_de_2m_pct": pct(
                (bacia_mask & (ref <= CORTE_REF) & (preenchido > 2)).sum(), (bacia_mask & (ref <= CORTE_REF)).sum()),
            "correcao_maxima_m": round(float(preenchido[bacia_mask].max()), 2),
        },
        "setores_referencia": {codigo: {
            "codigo": codigo, "nome": s["linha"]["curso"], "area_total_ha": s["area_total_ha"],
            "setores_risco_sgb_contexto": int(s["linha"]["setores_risco_cprm"]),
            "pessoas_risco_sgb_contexto": int(s["linha"]["pessoas_risco_cprm"]),
            "domicilios_inundacao_contexto": int(s["linha"]["domicilios_inundacao"]),
        } for codigo, s in setores.items()},
        "hand_principal": medir_hand_ana(setores, crs, lon, lat, dom_setor, risco),
        "configuracoes_hand": configs,
        "consistencia_espacial_C": medir_consistencia(hands, area_ha, setores),
        "domicilios": {
            "universo": "Domicílios (espécies 1 e 2 do CNEFE/IBGE 2022) já mapeados pelos pesquisadores em área sujeita "
                        "a inundação; não são todos os domicílios da bacia.",
            "total_pontos": len(lat),
            "sem_valor_hand": int(np.isnan(dom_hand[LIMIAR_REF]).sum()),
            "pontos_por_setor": {c: int((dom_setor == c).sum()) for c in CURSOS},
            "pontos_fora_dos_setores": int((junto["dist_m"] > 0).sum()),
            "hand_mediano_por_setor_m": {
                c: round(float(np.nanmedian(dom_hand[LIMIAR_REF][dom_setor == c])), 2) for c in CURSOS},
            "hand_quartis_m": [round(float(v), 2) for v in np.nanpercentile(dom_hand[LIMIAR_REF], (25, 50, 75))],
        },
        "conferencias": {
            "extensao_rede_mapeada_km": round(float(rede.to_crs(UTM).length.sum() / 1000), 1),
            "drenagem_x_rede_mapeada": conferir_drenagem(drenagens, fluxo, transform, bacia_mask, rede, mde.shape, passo_m),
            "areas_risco_cprm": conferir_cprm(ref, area_ha, transform, bacia_mask, risco),
            "hand_oficial_ana": conferir_hand_ana(hands, transform, crs, bacia_mask, lon, lat),
            "altitude_anadem_menos_cota_dos_pontos_m": {
                "media": round(float(np.nanmean(dif_cota)), 2), "mediana": round(float(np.nanmedian(dif_cota)), 2),
                "desvio_padrao": round(float(np.nanstd(dif_cota)), 2)},
            "area_bacia_celulas_ha": round(float(area_ha[bacia_mask].sum()), 2),
            "area_bacia_sem_hand_ha": round(float(area_ha[bacia_mask & np.isnan(ref)].sum()), 2),
        },
    }
    (PRODUCTS / "hand_anadem.json").write_text(json.dumps(saida, ensure_ascii=False, indent=2) + "\n",
                                               encoding="utf-8", newline="\n")
    camada = camada_mapa(ref, area_ha, transform, crs, bacia_mask, bacia_utm)
    (PRODUCTS / "hand_anadem.geojson").write_text(camada.to_json(ensure_ascii=False, drop_id=True) + "\n",
                                                  encoding="utf-8", newline="\n")
    print(json.dumps({k: saida[k] for k in ("relevo", "hand_principal", "consistencia_espacial_C", "domicilios")}, ensure_ascii=False, indent=1))
    for c in configs:
        print(c["codigo"], [(a["area_suscetivel_ha"], a["proporcao_setor_pct"]) for a in c["areas_por_setor"].values()],
              c["domicilios_total"], c["domicilios_total_pct"])


if __name__ == "__main__":
    main()
