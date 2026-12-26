#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Plugin do QGIS: confere o cálculo do HAND em relevos sintéticos de resposta conhecida."""

import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "qgis", "sigweb_mindu"))

import hand as m  # noqa: E402

LINHAS, COLUNAS, CENTRO = 41, 21, 10
CELULA_HA = 0.09  # 30 m x 30 m


def vale_em_v():
    """Canal reto no meio, descendo para o sul; a encosta sobe 2 m por célula para cada lado."""
    lin, col = np.mgrid[0:LINHAS, 0:COLUNAS]
    return 10 + 0.001 * (LINHAS - 1 - lin) + 2.0 * np.abs(col - CENTRO)


def calcular(mde, limiar_ha=5.0, validas=None):
    validas = np.ones(mde.shape, dtype=bool) if validas is None else validas
    fluxo = m.direcionar(mde, validas)
    drenagem = m.area_acumulada(fluxo, np.full(mde.shape, CELULA_HA)) >= limiar_ha
    return fluxo, m.calcular_hand(fluxo, drenagem), drenagem


class TestPluginHand(unittest.TestCase):
    def test_hand_do_vale_e_a_altura_sobre_o_canal(self):
        _, hand, drenagem = calcular(vale_em_v())
        self.assertTrue(drenagem[10:-1, CENTRO].all())
        self.assertEqual(int(drenagem[:, np.arange(COLUNAS) != CENTRO].sum()), 0)
        esperado = np.broadcast_to(2.0 * np.abs(np.arange(COLUNAS) - CENTRO), hand.shape)
        np.testing.assert_allclose(hand[10:-1, 1:-1], esperado[10:-1, 1:-1], atol=0.011)

    def test_limiar_maior_encurta_a_drenagem(self):
        _, _, d5 = calcular(vale_em_v(), 5.0)
        _, _, d20 = calcular(vale_em_v(), 20.0)
        self.assertGreater(int(d5.sum()), int(d20.sum()))
        self.assertGreater(int(d20.sum()), 0)

    def test_depressao_e_preenchida_ate_o_ponto_de_saida(self):
        mde = vale_em_v()
        mde[20, 5] = 0.0
        fluxo, hand, _ = calcular(mde)
        saida = min(mde[i, j] for i in (19, 20, 21) for j in (4, 5, 6) if (i, j) != (20, 5))
        self.assertAlmostEqual(float(fluxo.corrigido[20, 5]), float(saida), places=6)
        self.assertGreaterEqual(float(np.nanmin(hand)), 0.0)

    def test_celula_que_nao_chega_a_drenagem_fica_sem_valor(self):
        _, hand, drenagem = calcular(vale_em_v(), limiar_ha=10_000)
        self.assertFalse(drenagem.any())
        self.assertTrue(np.isnan(hand).all())

    def test_celula_sem_dado_fica_sem_valor_e_nao_recebe_fluxo(self):
        mde = vale_em_v()
        validas = np.ones(mde.shape, dtype=bool)
        validas[15:18, 3:6] = False
        mde[~validas] = -9999
        fluxo, hand, drenagem = calcular(mde, validas=validas)
        self.assertTrue(np.isnan(hand[~validas]).all())
        self.assertFalse(drenagem[~validas].any())
        self.assertGreaterEqual(float(np.nanmin(hand)), 0.0)
        self.assertEqual(len(fluxo.ordem), int(validas.sum()))

    def test_toda_a_area_sai_pelas_bordas(self):
        mde = np.random.default_rng(42).random((30, 40)) * 50
        fluxo = m.direcionar(mde, np.ones(mde.shape, dtype=bool))
        acumulada = m.area_acumulada(fluxo, np.full(mde.shape, CELULA_HA)).ravel()
        saidas = [i for i in fluxo.ordem if fluxo.jusante[i] == i]
        self.assertAlmostEqual(float(acumulada[saidas].sum()), mde.size * CELULA_HA, places=6)

    def test_cancelar_interrompe_o_calculo(self):
        def cancelar(_fracao):
            raise InterruptedError

        with self.assertRaises(InterruptedError):
            m.direcionar(vale_em_v(), np.ones((LINHAS, COLUNAS), dtype=bool), cancelar)


if __name__ == "__main__":
    unittest.main()
