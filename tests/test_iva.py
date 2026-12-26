"""IVA por microbacia: cálculo do método e arquivos que o site lê."""
import importlib.util
import json
import os
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try:
    import numpy as np
    import pandas as pd

    _spec = importlib.util.spec_from_file_location("iva_mindu", os.path.join(RAIZ, "analysis", "19_iva_mindu.py"))
    m = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(m)
except ImportError:
    m = None

ARBORIZAR = "arborização, jardins e telhados verdes, piso permeável"
MARGEM = "recuperação de margem ou área degradada"
EROSAO = "plantio para conter erosão"


@unittest.skipIf(m is None, "instale analysis/requirements-modelos.txt")
class TestCalculo(unittest.TestCase):
    def test_classes_nos_cortes(self):
        self.assertEqual([m.classificar(x) for x in (0.0, 1 / 3, 2 / 3)], ["baixo", "intermediário", "elevado"])

    def test_declividade_de_um_plano_de_10_por_cento(self):
        z = np.tile(np.arange(10) * 3.0, (10, 1))  # sobe 3 m a cada 30 m
        self.assertAlmostEqual(float(m.declividade(z, 30)[5, 5]), 10.0, places=6)

    def test_sugestoes_pelo_terco_superior(self):
        t = pd.DataFrame({"V": [.9, .8, .1, .1], "P": [.9, .1, .1, .1], "S": [.1, .1, .9, .1], "elegivel": [True] * 4})
        r = m.sugerir(t)
        self.assertEqual(r.sugestoes[0], [ARBORIZAR, MARGEM])
        self.assertEqual(r.sugestoes[2], [EROSAO])
        self.assertEqual(r.sugestoes[3], [])

    def test_sem_nota_nao_recebe_sugestao(self):
        t = pd.DataFrame({"V": [.9, .1, .1], "P": [.9, .1, .1], "S": [.9, .1, .1], "elegivel": [False, True, True]})
        self.assertEqual(m.sugerir(t).sugestoes[0], [])

    def test_sem_os_dados_brutos_diz_o_que_falta(self):
        with self.assertRaises(SystemExit) as erro:
            m.main(["--dados", os.path.join(RAIZ, "pasta_que_nao_existe")])
        self.assertIn("pasta_que_nao_existe", str(erro.exception))
        self.assertIn("--dados", str(erro.exception))


class TestProdutos(unittest.TestCase):
    def test_site_usa_a_mesma_versao_e_fecha(self):
        publico = os.path.join(RAIZ, "frontend", "sigweb-dashboard", "public")
        dados = {}
        for nome, copia in (("iva_resumo.json", "data"), ("iva_microbacias.geojson", "data/mapa")):
            with open(os.path.join(RAIZ, "data", "products", nome), encoding="utf-8") as a, open(os.path.join(publico, copia, nome), encoding="utf-8") as b:
                dados[nome] = json.load(a)
                self.assertEqual(dados[nome], json.load(b), "rode: python analysis/19_iva_mindu.py")
        r, g = dados["iva_resumo.json"], dados["iva_microbacias.geojson"]
        self.assertEqual(r["natureza"], "Resultado exploratório")
        self.assertEqual(r["unidades"], {"total": 161, "com_nota": 93})
        self.assertEqual(sum(r["classes"].values()), 93)
        self.assertEqual(len(g["features"]), 161)
        for p in (f["properties"] for f in g["features"]):
            if p["iva"] is None:
                self.assertEqual((p["classe"], p["sugestoes"]), ("sem nota", []))
            else:
                self.assertTrue(0 <= p["iva"] <= 1)
                self.assertAlmostEqual(p["iva"], (p["V"] + p["P"] + p["S"]) / 3, delta=0.002)


if __name__ == "__main__":
    unittest.main()
