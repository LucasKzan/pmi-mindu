#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Garante que as cópias de um mesmo dado (processed, products e public/data) não divergem."""

import hashlib
import os
import unittest

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PASTAS = {
    "data/processed": os.path.join(BASE_DIR, "data", "processed"),
    "data/products": os.path.join(BASE_DIR, "data", "products"),
    "public/data": os.path.join(BASE_DIR, "frontend", "sigweb-dashboard", "public", "data"),
}


def _hash(caminho):
    with open(caminho, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


class TestDadosEspelhados(unittest.TestCase):
    def test_copias_do_mesmo_arquivo_sao_identicas(self):
        por_nome = {}
        for rotulo, pasta in PASTAS.items():
            for nome in os.listdir(pasta):
                if os.path.isfile(os.path.join(pasta, nome)):
                    por_nome.setdefault(nome, {})[rotulo] = _hash(os.path.join(pasta, nome))
        divergentes = {n: c for n, c in por_nome.items() if len(set(c.values())) > 1}
        self.assertEqual(divergentes, {}, "Arquivos com versões diferentes entre as pastas")

    def test_arquivos_lidos_pela_api_existem_na_imagem(self):
        # A imagem Docker copia processed, products e public/data (ver Dockerfile)
        for nome in ("areas_risco_cprm.geojson", "bairros_mindu.geojson", "cursos_mindu.geojson",
                     "rede_drenagem_mindu.geojson", "bairros_ibge2022_mindu.geojson"):
            self.assertTrue(os.path.isfile(os.path.join(PASTAS["data/processed"], nome)), nome)
        self.assertTrue(os.path.isfile(os.path.join(PASTAS["data/products"], "modelagem_hand_e_prioridades.json")))
        self.assertTrue(os.path.isfile(os.path.join(PASTAS["public/data"], "dashboard_analytics.json")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
