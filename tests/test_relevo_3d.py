#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Relevo 3D: confere os dados que a tela lê (public/data/relevo3d.json) e a página que os mostra."""

import base64
import json
import os
import re
import unittest

import numpy as np

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PUBLIC = os.path.join(RAIZ, "frontend", "sigweb-dashboard", "public")


class TestRelevo3D(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(PUBLIC, "data", "relevo3d.json"), encoding="utf-8") as f:
            cls.d = json.load(f)
        cls.n, w = cls.d["w"] * cls.d["h"], cls.d["w"]
        cls.hand, cls.acum, cls.dir = (cls.ler(c, "u1") for c in ("hand", "acum", "dir"))
        cls.bacia = cls.hand < 255
        # 1 N, 2 NE, 3 L, 4 SE, 5 S, 6 SO, 7 O, 8 NO
        passo = np.array([0, -w, -w + 1, 1, w + 1, w, w - 1, -1, -w - 1])
        cls.jusante = np.arange(cls.n) + passo[cls.dir]

    @classmethod
    def ler(cls, campo, tipo):
        return np.frombuffer(base64.b64decode(cls.d[campo]), tipo)

    def test_grades_tem_o_tamanho_da_bacia(self):
        for campo, tipo in (("z", "<u2"), ("hand", "u1"), ("acum", "u1"), ("decl", "u1"), ("dir", "u1")):
            self.assertEqual(len(self.ler(campo, tipo)), self.n, campo)
        self.assertEqual(len(self.ler("dren", "u1")), -(-self.n // 8))
        # Área oficial: 6.484 ha
        self.assertAlmostEqual(self.bacia.sum() * self.d["haCel"], 6484, delta=65)

    def test_toda_celula_da_bacia_tem_direcao(self):
        self.assertTrue(((self.dir[self.bacia] >= 1) & (self.dir[self.bacia] <= 8)).all())

    def test_agua_nao_anda_em_circulo_e_chega_a_saida(self):
        dentro = self.bacia & self.bacia[self.jusante]
        destino = np.where(dentro, self.jusante, np.arange(self.n))
        for _ in range(17):  # 2^17 passos passam do número de células
            destino = destino[destino]
        # Quem parou tem de estar na divisa: a célula seguinte já é fora da bacia
        self.assertFalse(dentro[destino[self.bacia]].any())
        # A saída principal entrega a água para fora do limite ou para outra célula já na divisa
        saida = destino[self.d["saida"]]
        self.assertGreaterEqual((destino[self.bacia] == saida).mean(), 0.97)

    def test_acumulacao_nunca_diminui_descendo(self):
        dentro = self.bacia & self.bacia[self.jusante]
        self.assertTrue((self.acum[self.jusante[dentro]] >= self.acum[dentro]).all())

    def test_direcoes_nao_favorecem_as_diagonais(self):
        # Escolher o vizinho mais baixo sem descontar a distância dava 83% de diagonais
        self.assertLess(np.isin(self.dir[self.bacia], (2, 4, 6, 8)).mean(), 0.6)

    def test_area_ate_a_cota_e_a_publicada_no_painel(self):
        with open(os.path.join(RAIZ, "data", "products", "hand_anadem.json"), encoding="utf-8") as f:
            cortes = json.load(f)["hand_principal"]["cortes"]
        for c in cortes:
            cota = int(c["corte_altura_hand_m"])
            self.assertEqual(self.d["ate_a_cota_ha"][str(cota)], round(c["area_suscetivel_ha"]))
            na_grade = (self.hand <= cota * 10).sum() * self.d["haCel"]
            self.assertAlmostEqual(na_grade / c["area_suscetivel_ha"], 1, delta=0.01)

    def test_pagina_nao_depende_de_outros_sites_e_mantem_os_avisos(self):
        with open(os.path.join(PUBLIC, "relevo_3d.html"), encoding="utf-8") as f:
            pagina = f.read()
        self.assertEqual(re.findall(r"https?://", pagina), [])
        for aviso in ("Não é inundação simulada nem profundidade", "CC BY 4.0", "Exagero vertical", "4,50 m"):
            self.assertIn(aviso, pagina)
        for arquivo in ("three.min.js", "OrbitControls.js", "LICENSE"):
            self.assertTrue(os.path.isfile(os.path.join(PUBLIC, "vendor", "three", arquivo)), arquivo)


if __name__ == "__main__":
    unittest.main(verbosity=2)
