"""Downloads dos modelos exploratórios: cada base abre em todos os formatos e diz de onde veio."""
import asyncio
import io
import json
import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(__file__))

import geopandas as gpd
import pandas as pd

from test_autenticacao_adm import chamar, main

BASES = {"exposicao_setores": 875, "suscetibilidade_deslizamento": 5, "iva_microbacias": 161}
CLASSES = ["Muito baixa", "Baixa", "Média", "Alta", "Muito alta"]
KML = "{http://www.opengis.net/kml/2.2}"


def baixar(dataset, formato):
    """Bytes do arquivo, sem passar pelo texto (gpkg e zip são binários)."""
    gdf = main.construir_geodataframe_hub(dataset)
    resposta = main.exportar_geodataframe_multiformato(gdf, formato, dataset)

    async def juntar():
        return b"".join([p if isinstance(p, bytes) else p.encode() async for p in resposta.body_iterator])
    return asyncio.run(juntar())


def abrir(dataset, formato):
    dados = baixar(dataset, formato)
    if formato == "csv":
        return pd.read_csv(io.BytesIO(dados), sep=";", encoding="utf-8-sig")
    with tempfile.TemporaryDirectory() as pasta:
        if formato == "shp":
            zipfile.ZipFile(io.BytesIO(dados)).extractall(pasta)
            return gpd.read_file(os.path.join(pasta, f"{dataset}.shp"))
        caminho = os.path.join(pasta, f"{dataset}.{formato}")
        with open(caminho, "wb") as f:
            f.write(dados)
        return gpd.read_file(caminho)


class TestDownloadsDosModelos(unittest.TestCase):
    def test_todos_os_formatos_abrem_com_natureza_fonte_e_data(self):
        for dataset, total in BASES.items():
            for formato in ("csv", "geojson", "gpkg", "shp"):
                with self.subTest(dataset=dataset, formato=formato):
                    g = abrir(dataset, formato)
                    self.assertEqual(len(g), total)
                    self.assertEqual(set(g.natureza), {"Resultado exploratório"})
                    self.assertTrue(g.fonte.str.len().min() > 20)
                    self.assertTrue(g[[c for c in g if c.startswith("gerado_em")][0]].notna().all())
                    if formato != "csv":
                        self.assertEqual(g.crs.to_epsg(), 4326)
                        self.assertTrue(g.is_valid.all())

    def test_kml_mantem_origem_e_furos(self):
        for dataset, total in BASES.items():
            with self.subTest(dataset=dataset):
                marcas = ET.fromstring(baixar(dataset, "kml")).findall(f".//{KML}Placemark")
                self.assertEqual(len(marcas), total)
                for m in marcas:
                    descricao = m.find(f"{KML}description").text
                    for campo in ("Resultado exploratório", "fonte: ", "gerado_em_utc: "):
                        self.assertIn(campo, descricao)
        esperado = sum(len(p.interiors) for g in main.construir_geodataframe_hub("suscetibilidade_deslizamento").geometry for p in g.geoms)
        self.assertGreater(esperado, 0)
        self.assertEqual(baixar("suscetibilidade_deslizamento", "kml").count(b"<innerBoundaryIs>"), esperado)

    def test_previa_responde_mesmo_com_campo_vazio(self):
        for dataset, total in BASES.items():
            status, corpo = chamar("GET", f"/api/hub/preview?dataset={dataset}")
            self.assertEqual(status, 200, dataset)
            r = json.loads(corpo)
            self.assertEqual((r["total_registros"], r["amostra"][0]["natureza"]), (total, "Resultado exploratório"))

    def test_download_pela_rota(self):
        cabecalhos = {}
        status, corpo = chamar("GET", "/api/hub/download?dataset=suscetibilidade_deslizamento&formato=geojson", resposta=cabecalhos)
        self.assertEqual(status, 200)
        self.assertEqual(len(json.loads(corpo)["features"]), 5)
        self.assertIn("suscetibilidade_deslizamento", cabecalhos["content-disposition"])

    def test_exposicao_fecha_com_o_resumo_e_filtra_por_bairro(self):
        self.assertEqual(main.construir_geodataframe_hub("exposicao_setores").domicilios_expostos.sum(), 15372)
        flores = main.construir_geodataframe_hub("exposicao_setores", bairro="FLORES")
        self.assertEqual(set(flores.NM_BAIRRO), {"Flores"})

    def test_deslizamento_tem_as_5_classes_e_as_areas_do_resumo(self):
        g = main.construir_geodataframe_hub("suscetibilidade_deslizamento")
        with open(os.path.join(main.PUBLIC_DATA_DIR, "deslizamento_resumo.json"), encoding="utf-8") as f:
            bacia = json.load(f)["areas_ha"]["Bacia"]
        self.assertEqual(list(g.classe), [1, 2, 3, 4, 5])
        self.assertEqual(list(g.suscetibilidade), CLASSES)
        self.assertEqual(list(g.area_ha), [bacia[c] for c in CLASSES])
        for desenhada, oficial in zip(g.to_crs(32720).area / 1e4, g.area_ha, strict=True):
            self.assertAlmostEqual(desenhada, oficial, delta=0.005 * oficial)

    def test_so_modelos_publicados_sao_oferecidos(self):
        self.assertEqual(set(main.MODELOS_HUB), set(BASES))
        for dataset in BASES:
            self.assertNotIn("erosão", baixar(dataset, "csv").decode("utf-8-sig").lower())


if __name__ == "__main__":
    unittest.main()
