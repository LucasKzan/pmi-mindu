#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
20_relevo_3d.py
===============================================================================
Dados da tela "Relevo 3D": altitude, declividade, direção e acumulação de fluxo e HAND da ANA,
recortados no limite oficial da sub-bacia do Mindu (grade do ANADEM v1, 30 m).

Usa o Python que vem com o QGIS (GDAL e numpy); não há nada a instalar:
    & "C:\\Program Files\\QGIS 3.44.15\\bin\\python-qgis-ltr.bat" analysis/20_relevo_3d.py --baixar-hand-ana
    & "C:\\Program Files\\QGIS 3.44.15\\bin\\python-qgis-ltr.bat" analysis/20_relevo_3d.py

A primeira linha só é preciso uma vez: lê ~200 MB do servidor da ANA e guarda o recorte fora do Git.
Entrada:  data/raw/anadem/anadem_v1_mindu.tif, data/raw/anadem/hand_ana_mindu.tif
Saída:    frontend/sigweb-dashboard/public/data/relevo3d.json
Método e limites: docs/12_RELEVO_3D.md
"""

import argparse
import base64
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from osgeo import gdal, ogr, osr

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "qgis" / "sigweb_mindu"))

from hand import Fluxo, area_acumulada, direcionar  # noqa: E402

gdal.UseExceptions()

MDE = RAIZ / "data" / "raw" / "anadem" / "anadem_v1_mindu.tif"
HAND_ANA = MDE.with_name("hand_ana_mindu.tif")
BACIA = RAIZ / "data" / "processed" / "bacia_mindu_oficial.geojson"
SAIDA = RAIZ / "frontend" / "sigweb-dashboard" / "public" / "data" / "relevo3d.json"
URL_HAND_ANA = "/vsicurl/https://metadados.snirh.gov.br/files/5fd2b554-8576-4f14-b387-96036c69a08b/hand.tif"

LIMIAR_DRENAGEM_HA = 10.0  # o mesmo limiar de referência do 15_hand_anadem.py
PUBLICADO = RAIZ / "data" / "products" / "hand_anadem.json"
TOLERANCIA = 0.01  # a grade daqui (ANADEM) não é a do HAND da ANA
ACUM_MIN, ACUM_MAX = 0.09, 6600.0
# Direção: 1 N, 2 NE, 3 L, 4 SE, 5 S, 6 SO, 7 O, 8 NO
CODIGOS = np.array([[8, 1, 2], [7, 0, 3], [6, 5, 4]], "u1")


def baixar_hand_ana() -> None:
    """Recorta o HAND publicado pela ANA na grade original dele, sem reamostrar."""
    gdal.SetConfigOption("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
    gdal.SetConfigOption("GDAL_HTTP_MAX_RETRY", "5")
    gdal.SetConfigOption("GDAL_HTTP_RETRY_DELAY", "2")
    origem = gdal.Open(URL_HAND_ANA)
    gt, banda = origem.GetGeoTransform(), origem.GetRasterBand(1)
    wgs = osr.SpatialReference()
    wgs.ImportFromEPSG(4326)
    wgs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    destino = origem.GetSpatialRef()
    destino.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    limite = ogr.Open(str(BACIA))  # a camada só vale enquanto o arquivo estiver aberto
    oeste, leste, sul, norte = limite.GetLayer(0).GetExtent()
    x0, y0, x1, y1 = osr.CoordinateTransformation(wgs, destino).TransformBounds(oeste, sul, leste, norte, 21)
    folga = 4
    col, lin = int((x0 - gt[0]) / gt[1]) - folga, int((y1 - gt[3]) / gt[5]) - folga
    largura = int((x1 - gt[0]) / gt[1]) + folga - col
    altura = int((y0 - gt[3]) / gt[5]) + folga - lin

    def ler(inicio):
        return gdal.Open(URL_HAND_ANA).ReadAsArray(col, lin + inicio, largura, min(20, altura - inicio))

    with ThreadPoolExecutor(4) as fila:
        dados = np.vstack(list(fila.map(ler, range(0, altura, 20))))
    saida = gdal.GetDriverByName("GTiff").Create(str(HAND_ANA), largura, altura, 1, gdal.GDT_Float32,
                                                 ["COMPRESS=DEFLATE"])
    saida.SetGeoTransform((gt[0] + col * gt[1], gt[1], 0, gt[3] + lin * gt[5], 0, gt[5]))
    saida.SetProjection(origem.GetProjection())
    if banda.GetNoDataValue() is not None:
        saida.GetRasterBand(1).SetNoDataValue(banda.GetNoDataValue())
    saida.GetRasterBand(1).WriteArray(dados)
    print(f"{HAND_ANA.name}: {largura} x {altura} células")


def na_grade_do_mde(mde):
    """(máscara da bacia oficial, HAND da ANA em metros) nas células do ANADEM, por vizinho mais próximo."""
    def vazio(tipo):
        r = gdal.GetDriverByName("MEM").Create("", mde.RasterXSize, mde.RasterYSize, 1, tipo)
        r.SetGeoTransform(mde.GetGeoTransform())
        r.SetProjection(mde.GetProjection())
        return r

    mascara, hand = vazio(gdal.GDT_Byte), vazio(gdal.GDT_Float32)
    limite = ogr.Open(str(BACIA))
    gdal.RasterizeLayer(mascara, [1], limite.GetLayer(0), burn_values=[1])
    hand.GetRasterBand(1).SetNoDataValue(-9999)
    hand.GetRasterBand(1).Fill(-9999)
    gdal.Warp(hand, str(HAND_ANA), resampleAlg="near")
    valores = hand.ReadAsArray()
    return mascara.ReadAsArray() == 1, np.where(valores == -9999, np.nan, valores)


def declividade_pct(z, dx, dy):
    """Declividade pelo método de Horn, em %."""
    q = np.pad(z, 1, mode="edge")
    a, b, c, d, f = q[:-2, :-2], q[:-2, 1:-1], q[:-2, 2:], q[1:-1, :-2], q[1:-1, 2:]
    g, h, i = q[2:, :-2], q[2:, 1:-1], q[2:, 2:]
    return 100 * np.hypot(((c + 2 * f + i) - (a + 2 * d + g)) / (8 * dx), ((g + 2 * h + i) - (a + 2 * b + c)) / (8 * dy))


def maior_declive(fluxo, dx, dy):
    """D8 usual: cada célula escoa para o vizinho de maior declividade, já descontada a distância.

    O preenchimento sozinho manda a água para o vizinho mais baixo e favorece as diagonais, que estão mais longe.
    Nas áreas planas criadas por ele não há declive: ali vale o caminho do próprio preenchimento.
    """
    z = np.where(np.isnan(fluxo.corrigido), np.inf, fluxo.corrigido)
    linhas, colunas = z.shape
    cercado = np.pad(z, 1, constant_values=np.inf)
    melhor, jusante = np.zeros(z.shape), fluxo.jusante.reshape(z.shape).copy()
    indices = np.arange(z.size).reshape(z.shape)
    interior = np.zeros(z.shape, dtype=bool)
    interior[1:-1, 1:-1] = True  # na borda da janela fica a saída já escolhida
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            if i or j:
                vizinho = cercado[1 + i:1 + i + linhas, 1 + j:1 + j + colunas]
                with np.errstate(invalid="ignore"):
                    declive = (z - vizinho) / math.hypot(i * dy, j * dx)
                troca = interior & np.isfinite(z) & (declive > melhor)
                melhor[troca], jusante[troca] = declive[troca], (indices + i * colunas + j)[troca]
    # De jusante para montante: primeiro pela altitude e, nos planos, pela ordem do preenchimento
    posicao = np.empty(z.size, dtype=np.int64)
    posicao[fluxo.ordem] = np.arange(len(fluxo.ordem))
    ordem = fluxo.ordem[np.lexsort((posicao[fluxo.ordem], z.ravel()[fluxo.ordem]))]
    return Fluxo(fluxo.corrigido, jusante.ravel(), ordem)


def direcoes(jusante, forma):
    lin, col = np.indices(forma)
    destino = jusante.reshape(forma)
    return CODIGOS[destino // forma[1] - lin + 1, destino % forma[1] - col + 1]


def fracao_na_saida_principal(fluxo, bacia, acumulada):
    """(índice da célula da bacia que recebe mais água, fração da bacia que escoa por ela)."""
    saida = int(np.argmax(np.where(bacia, acumulada, 0)))
    chega = np.zeros(bacia.size, dtype=bool)
    chega[saida] = True
    for i in fluxo.ordem.tolist():  # de jusante para montante
        chega[i] |= chega[fluxo.jusante[i]]
    return saida, float((chega & bacia.ravel()).sum() / bacia.sum())


def main() -> None:
    args = argparse.ArgumentParser(description=__doc__.splitlines()[4])
    args.add_argument("--baixar-hand-ana", action="store_true", help="baixa o recorte do HAND da ANA e termina")
    if args.parse_args().baixar_hand_ana:
        baixar_hand_ana()
        return
    for arquivo in (MDE, HAND_ANA):
        if not arquivo.exists():
            raise SystemExit(f"Falta {arquivo.relative_to(RAIZ)}. Veja o começo deste arquivo.")

    mde = gdal.Open(str(MDE))
    z, gt = mde.ReadAsArray().astype("float64"), mde.GetGeoTransform()
    validas = z != mde.GetRasterBand(1).GetNoDataValue()
    lat = math.radians(gt[3] + gt[5] * z.shape[0] / 2)
    dx, dy = gt[1] * 111319.49 * math.cos(lat), -gt[5] * 110575
    ha = dx * dy / 1e4

    # O fluxo é calculado na janela inteira (2 km de folga) e só depois recortado na bacia
    fluxo = maior_declive(direcionar(z, validas), dx, dy)
    acumulada = area_acumulada(fluxo, np.full(z.shape, ha))
    bacia, hand = na_grade_do_mde(mde)
    if not (validas | ~bacia).all() or np.isnan(hand[bacia]).any():
        raise SystemExit("Há células da bacia sem altitude ou sem HAND.")
    saida, fracao = fracao_na_saida_principal(fluxo, bacia, acumulada)

    lins, cols = np.nonzero(bacia)
    r0, r1, c0, c1 = lins.min() - 1, lins.max() + 2, cols.min() - 1, cols.max() + 2
    rec = np.s_[r0:r1, c0:c1]
    dentro = bacia[rec]

    # Arredonda para cima: a célula só entra na cota se estiver mesmo até ela. 255 = fora da bacia
    alturas = np.where(dentro, np.clip(np.ceil(np.maximum(hand[rec], 0) * 10 - 1e-4), 0, 254), 255).astype("u1")
    cortes = json.loads(PUBLICADO.read_text(encoding="utf-8"))["hand_principal"]["cortes"]
    publicado = {int(c["corte_altura_hand_m"]): c["area_suscetivel_ha"] for c in cortes}
    cotas = {c: float((alturas <= c * 10).sum() * ha) for c in publicado}
    for cota, esperado in publicado.items():
        diferenca = cotas[cota] / esperado - 1
        print(f"até {cota} m: {cotas[cota]:.0f} ha; publicado {esperado:.0f} ha; diferença {100 * diferenca:+.2f}%")
        if abs(diferenca) > TOLERANCIA:
            raise SystemExit("Área diferente da publicada: confira o limite, o HAND e a projeção. Nada foi gravado.")

    def b64(matriz, tipo):
        return base64.b64encode(np.where(dentro, matriz, 0).astype(tipo).tobytes()).decode()

    escala = np.log(np.maximum(acumulada[rec], ACUM_MIN) / ACUM_MIN) / np.log(ACUM_MAX / ACUM_MIN)
    dados = {
        "w": int(c1 - c0), "h": int(r1 - r0), "dx": round(dx, 2), "dy": round(dy, 2), "haCel": ha,
        "oeste": float(gt[0] + c0 * gt[1]), "norte": float(gt[3] + r0 * gt[5]), "celula_graus": gt[1],
        "limite": "limite oficial da pesquisa", "relevo": "ANADEM v1, ANA e UFRGS, CC BY 4.0",
        "hand_fonte": "HAND da ANA, derivado do ANADEM", "limiar_drenagem_ha": LIMIAR_DRENAGEM_HA,
        "bacia_na_saida_principal_pct": round(100 * fracao, 1),
        "saida": int((saida // z.shape[1] - r0) * (c1 - c0) + saida % z.shape[1] - c0),
        # A tela mostra a área publicada, a mesma do painel; a contada nesta grade fica para conferência
        "ate_a_cota_ha": {str(c): round(v) for c, v in publicado.items()},
        "ate_a_cota_nesta_grade_ha": {str(c): round(v) for c, v in cotas.items()},
        "z": b64(np.round(z[rec] * 10), "<u2"),
        "hand": base64.b64encode(alturas.tobytes()).decode(),
        "dren": base64.b64encode(np.packbits((acumulada[rec] >= LIMIAR_DRENAGEM_HA) & dentro).tobytes()).decode(),
        "acum": b64(np.clip(escala * 255, 0, 255), "u1"),
        "decl": b64(np.minimum(np.floor(declividade_pct(z, dx, dy)[rec] * 2), 255), "u1"),
        "dir": b64(direcoes(fluxo.jusante, z.shape)[rec], "u1"),
    }
    SAIDA.write_text(json.dumps(dados, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print({k: v for k, v in dados.items() if k not in ("z", "hand", "dren", "acum", "decl", "dir")})
    print(f"{SAIDA.name}: {SAIDA.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
