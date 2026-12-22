#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HAND do ANADEM: confere o cálculo em relevos sintéticos de resposta conhecida.

Pulado quando as bibliotecas de analysis/requirements.txt não estão instaladas (caso do CI).
"""

import os
import sys
import unittest
from importlib import import_module

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "analysis"))

try:
    import numpy as np
    import pyflwdir  # noqa: F401
    import rasterio  # noqa: F401
    from rasterio.transform import from_origin
except ImportError as erro:
    raise unittest.SkipTest(f"dependências de análise ausentes: {erro}") from erro

m11 = import_module("11_hand_anadem")

LINHAS, COLUNAS, CENTRO = 41, 21, 10
TRANSFORM = from_origin(0, LINHAS * 30, 30, 30)


def vale_em_v():
    """Canal reto no meio, descendo para o sul; a encosta sobe 2 m por célula para cada lado.

    O canal quase plano (1 mm por célula) torna a resposta igual pela lateral ou pela diagonal.
    """
    lin, col = np.mgrid[0:LINHAS, 0:COLUNAS]
    return (10 + 0.001 * (LINHAS - 1 - lin) + 2.0 * np.abs(col - CENTRO)).astype("float32")


def distancia_ao_canal():
    return np.abs(np.arange(COLUNAS) - CENTRO)


class TestHandSintetico(unittest.TestCase):
    def calcular(self, mde, limiar_ha=5.0):
        corrigido, fluxo = m11.corrigir_e_direcionar(mde, TRANSFORM, latlon=False)
        return corrigido, *m11.calcular_hand(corrigido, fluxo, limiar_ha)

    def test_hand_do_vale_e_a_altura_sobre_o_canal(self):
        _, hand, drenagem = self.calcular(vale_em_v())
        self.assertTrue(drenagem[10:-1, CENTRO].all())
        self.assertEqual(int(drenagem[:, np.arange(COLUNAS) != CENTRO].sum()), 0)
        esperado = np.broadcast_to(2.0 * distancia_ao_canal(), hand.shape)
        np.testing.assert_allclose(hand[10:-1, 1:-1], esperado[10:-1, 1:-1], atol=0.011)

    def test_limiar_maior_encurta_a_drenagem(self):
        _, _, d5 = self.calcular(vale_em_v(), 5.0)
        _, _, d20 = self.calcular(vale_em_v(), 20.0)
        self.assertGreater(int(d5.sum()), int(d20.sum()))
        self.assertGreater(int(d20.sum()), 0)

    def test_depressao_e_preenchida_ate_o_ponto_de_saida(self):
        mde = vale_em_v()
        mde[20, 5] = 0.0  # buraco falso na encosta; a saída é o vizinho a leste/sudeste
        corrigido, hand, _ = self.calcular(mde)
        saida = min(mde[i, j] for i in (19, 20, 21) for j in (4, 5, 6) if (i, j) != (20, 5))
        self.assertAlmostEqual(float(corrigido[20, 5]), float(saida), places=3)
        self.assertGreaterEqual(float(np.nanmin(hand)), 0.0)

    def test_celula_que_nao_chega_a_drenagem_fica_sem_valor(self):
        _, hand, drenagem = self.calcular(vale_em_v(), limiar_ha=10_000)
        self.assertFalse(drenagem.any())
        self.assertTrue(np.isnan(hand).all())

    def test_extensao_da_drenagem_e_a_soma_dos_trechos(self):
        _, fluxo = m11.corrigir_e_direcionar(vale_em_v(), TRANSFORM, latlon=False)
        canal = np.zeros((LINHAS, COLUNAS), dtype=bool)
        canal[1:, CENTRO] = True  # 40 células; a última é a saída, sem trecho a jusante
        self.assertAlmostEqual(m11.extensao_km(fluxo, canal), 39 * 0.03, places=5)

    def test_pontos_recebem_o_valor_da_sua_celula(self):
        raster = np.arange(6, dtype="float32").reshape(2, 3)
        t = from_origin(0, 2, 1, 1)
        valores = m11.amostrar(raster, t, [0.5, 2.5, 9.0], [1.5, 0.5, 0.5])
        self.assertEqual(valores[:2].tolist(), [0.0, 5.0])
        self.assertTrue(np.isnan(valores[2]))


if __name__ == "__main__":
    unittest.main()
