"""Agrupamentos: o teste local não pode inventar mancha e precisa achar a que existe."""
import importlib.util
import json
import os
import re
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try:
    import geopandas as gpd
    import numpy as np
    from shapely.geometry import box

    _spec = importlib.util.spec_from_file_location("agrupamentos", os.path.join(RAIZ, "analysis", "18_agrupamentos.py"))
    modelo = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(modelo)
except ImportError:
    modelo = None


@unittest.skipIf(modelo is None, "instale analysis/requirements-modelos.txt")
class TestAgrupamentos(unittest.TestCase):
    LADO = 20

    def grade(self, valor):
        celulas = [(i, j) for i in range(self.LADO) for j in range(self.LADO)]
        return gpd.GeoDataFrame({"v": [valor(i, j) for i, j in celulas]},
                                geometry=[box(i, j, i + 1, j + 1) for i, j in celulas], crs=32720)

    def test_bloco_concentrado_e_encontrado(self):
        moran, r, _ = modelo.agrupar(self.grade(lambda i, j: 80.0 if i < 5 and j < 5 else 0.0), "v", 999)
        self.assertGreater(moran.I, 0.5)
        self.assertEqual(r.classe[2 * self.LADO + 2], "concentração alta")
        self.assertEqual(r.classe[15 * self.LADO + 15], "sem padrão significativo")

    def test_valores_ao_acaso_nao_viram_mancha(self):
        v = np.random.default_rng(7).random((self.LADO, self.LADO))
        moran, r, _ = modelo.agrupar(self.grade(lambda i, j: v[i, j]), "v", 999)
        self.assertLess(abs(moran.I), 0.1)
        self.assertLessEqual((r.classe != "sem padrão significativo").sum(), 2)

    def test_vizinhanca_toda_zerada_nao_e_significativa(self):
        y = np.array([0.0] * 66 + [50.0] * 34)
        p, _ = modelo.p_local(y, [np.array([1, 2, 3])] + [np.array([], dtype=int)] * 99, 999)
        self.assertGreater(p[0], 0.3)  # três zeros seguidos saem por acaso em cerca de 28% dos sorteios


class TestResumoDosAgrupamentos(unittest.TestCase):
    def test_resumo_e_exploratorio_e_fecha_com_o_cnefe(self):
        with open(os.path.join(RAIZ, "data", "products", "agrupamentos_resumo.json"), encoding="utf-8") as f:
            r = json.load(f)
        self.assertEqual(r["natureza"], "Resultado exploratório")
        self.assertTrue(r["fontes"] and r["gerado_em_utc"])
        self.assertEqual(r["domicilios"]["expostos"], 15372)
        self.assertEqual(sum(c["setores"] for c in r["classes"].values()), r["setores"]["total"])

    def test_site_usa_a_mesma_versao_e_as_faixas_fecham(self):
        publico = os.path.join(RAIZ, "frontend", "sigweb-dashboard", "public")
        produtos = os.path.join(RAIZ, "data", "products")
        dados = {}
        for nome, copia in (("agrupamentos_resumo.json", "data"), ("agrupamentos_setores.geojson", "data/mapa")):
            with open(os.path.join(produtos, nome), encoding="utf-8") as a, open(os.path.join(publico, copia, nome), encoding="utf-8") as b:
                dados[nome] = json.load(a)
                self.assertEqual(dados[nome], json.load(b), "rode: python analysis/18_agrupamentos.py")
        r = dados["agrupamentos_resumo.json"]
        self.assertEqual(sum(f["setores"] for f in r["faixas"]), r["setores"]["analisados"])
        self.assertEqual(len(dados["agrupamentos_setores.geojson"]["features"]), r["setores"]["total"])


class TestEncostas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            sys.path.insert(0, os.path.join(RAIZ, "analysis"))
            spec = importlib.util.spec_from_file_location("encostas", os.path.join(RAIZ, "analysis", "17_suscetibilidade_encostas.py"))
            cls.m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cls.m)
        except ImportError:
            raise unittest.SkipTest("instale analysis/requirements-modelos.txt") from None

    def test_encosta_ingreme_tem_ls_maior_que_plano(self):
        z = np.tile(np.r_[np.zeros(10), np.arange(10) * 12.0], (20, 1))
        ls = self.m.fator_ls(self.m.declividade(z, 30, 30), np.zeros(z.shape), 30.0)
        self.assertLess(ls[10, 3], 0.1)
        self.assertGreater(ls[10, 15], 20 * ls[10, 3])

    def test_declividade_de_rampa_conhecida(self):
        z = np.tile(np.arange(20) * 3.0, (20, 1))
        self.assertAlmostEqual(self.m.declividade(z, 30, 30)[10, 10], 0.1)

    def test_auc_nos_extremos(self):
        self.assertEqual(self.m.auc(np.array([3.0, 4]), np.array([1.0, 2])), 1.0)
        self.assertEqual(self.m.auc(np.array([1.0, 1]), np.array([1.0, 1])), 0.5)

    def test_floresta_nunca_aumenta_o_indice(self):
        self.assertEqual(self.m.C[3], min(self.m.C.values()))


class TestModelosDeEncosta(unittest.TestCase):
    def test_areas_fecham_e_tema_reprovado_fica_fora_do_site(self):
        with open(os.path.join(RAIZ, "data", "products", "modelos_exploratorios.json"), encoding="utf-8") as f:
            r = json.load(f)
        self.assertEqual(r["natureza"], "Resultado exploratório")
        mapa = os.listdir(os.path.join(RAIZ, "frontend", "sigweb-dashboard", "public", "data", "mapa"))
        for tema in ("erosao", "deslizamento"):
            for cenario in r[tema]["cenarios"].values():
                self.assertAlmostEqual(sum(cenario["Bacia"].values()) / 100, 64.85, delta=0.05)
            self.assertEqual(r[tema]["conferencia"]["publicar"], r[tema]["conferencia"]["ic95"][0] > 0.5)
            if not r[tema]["conferencia"]["publicar"]:
                self.assertFalse([n for n in mapa if tema in n])

    def test_site_mostra_o_deslizamento_e_nada_da_erosao(self):
        publico = os.path.join(RAIZ, "frontend", "sigweb-dashboard", "public")
        with open(os.path.join(RAIZ, "data", "products", "modelos_exploratorios.json"), encoding="utf-8") as f:
            r = json.load(f)
        with open(os.path.join(publico, "data", "deslizamento_resumo.json"), encoding="utf-8") as f:
            site = json.load(f)
        self.assertEqual(site["natureza"], "Resultado exploratório")
        self.assertEqual(site["gerado_em_utc"], r["gerado_em_utc"], "rode: python analysis/17_suscetibilidade_encostas.py")
        self.assertEqual(site["areas_ha"], r["deslizamento"]["cenarios"]["atual"])
        self.assertNotIn("erosao", site)
        self.assertTrue(os.path.isfile(os.path.join(publico, site["mapa"]["url"].lstrip("/"))))

    def test_cores_da_imagem_sao_as_da_legenda(self):
        with open(os.path.join(RAIZ, "analysis", "17_suscetibilidade_encostas.py"), encoding="utf-8") as f:
            cores = re.findall(r"#[0-9a-f]{6}", next(linha for linha in f if linha.startswith("CORES = ")))
        with open(os.path.join(RAIZ, "frontend", "sigweb-dashboard", "public", "mapa_oficial.html"), encoding="utf-8") as f:
            legenda = re.findall(r"#[0-9a-f]{6}", next(linha for linha in f if "const CLASSES_DESLIZAMENTO" in linha))
        self.assertEqual(len(cores), 5)
        self.assertEqual(cores, legenda)


if __name__ == "__main__":
    unittest.main()
