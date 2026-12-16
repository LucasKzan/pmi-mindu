#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""As cópias leves do mapa precisam corresponder aos originais."""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), "scripts"))

import gerar_dados_mapa as gerador


class TestDadosDoMapa(unittest.TestCase):
    def test_copias_estao_em_dia_com_os_originais(self):
        for nome in gerador.CAMADAS:
            with self.subTest(camada=nome):
                with open(os.path.join(gerador.DESTINO, nome), encoding="utf-8") as f:
                    salvo = json.load(f)
                self.assertEqual(salvo, json.loads(gerador.conteudo_leve(nome)),
                                 "rode: python scripts/gerar_dados_mapa.py")

    def test_mapa_carrega_as_copias_leves(self):
        with open(os.path.join(gerador.ORIGEM, "..", "mapa_oficial.html"), encoding="utf-8") as f:
            html = f.read()
        for nome in gerador.CAMADAS:
            self.assertIn(f"/data/mapa/{nome}", html)


if __name__ == "__main__":
    unittest.main(verbosity=2)
