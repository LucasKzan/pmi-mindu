"""Testa o ZIP do plugin dentro do QGIS, sem abrir a janela e sem internet.

    python qgis/empacotar.py
    & "C:\\Program Files\\QGIS 3.44.15\\bin\\python-qgis-ltr.bat" qgis\\testar_no_qgis.py
"""

import itertools
import json
import os
import sys
import tempfile
import time
import unittest
import zipfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
from osgeo import gdal, osr  # noqa: E402
from qgis.core import (  # noqa: E402
    QgsApplication,
    QgsFeature,
    QgsGeometry,
    QgsProcessingContext,
    QgsProcessingException,
    QgsProcessingFeedback,
    QgsProject,
    QgsRenderContext,
    QgsVectorLayer,
)
from qgis.PyQt.QtWidgets import QMainWindow  # noqa: E402

gdal.DontUseExceptions()  # como dentro do QGIS
ZIP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist", "sigweb_mindu.zip")
TEMP = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
zipfile.ZipFile(ZIP).extractall(TEMP.name)
sys.path.insert(0, TEMP.name)

app = QgsApplication([], True, os.path.join(TEMP.name, "perfil"))  # sem tocar no perfil da pessoa
app.initQgis()

import sigweb_mindu  # noqa: E402
from sigweb_mindu import painel as p  # noqa: E402

LINHAS, COLUNAS, CENTRO, CELULA = 60, 41, 20, 30.0
X0, Y0 = 170000.0, 9660000.0  # Manaus, em UTM 20S
LESTE, SUL = X0 + COLUNAS * CELULA, Y0 - LINHAS * CELULA


NUMERO = itertools.count()


def novo_arquivo():
    """Nome inédito: no Windows, um raster ainda aberto não pode ser regravado."""
    return os.path.join(TEMP.name, f"{next(NUMERO)}.tif")


class Registro(QgsProcessingFeedback):
    def __init__(self):
        super().__init__(False)
        self.avisos = []

    def pushWarning(self, texto):
        self.avisos.append(texto)


class Janela(QMainWindow):
    """O mínimo da interface do QGIS que o plugin usa."""

    def mainWindow(self):
        return self

    def addToolBarIcon(self, _):
        pass

    removeToolBarIcon = addToolBarIcon

    def addPluginToMenu(self, *_):
        pass

    removePluginMenu = addPluginToMenu


def retangulo(x0, y0, x1, y1):
    return f"POLYGON(({x0} {y0},{x1} {y0},{x1} {y1},{x0} {y1},{x0} {y0}))"


def camada(tipo, itens, campos="nome:string", crs="EPSG:32720"):
    c = QgsVectorLayer(f"{tipo}?crs={crs}&field=" + "&field=".join(campos.split(",")), "t", "memory")
    for wkt, *valores in itens:
        f = QgsFeature(c.fields())
        f.setGeometry(QgsGeometry.fromWkt(wkt))
        f.setAttributes(valores)
        assert c.dataProvider().addFeature(f)
    return c


def relevo(dados=None):
    """Vale em V: canal no meio, encosta sobe 2 m por célula para cada lado."""
    if dados is None:
        lin, col = np.mgrid[0:LINHAS, 0:COLUNAS]
        dados = 10 + 0.001 * (LINHAS - 1 - lin) + 2.0 * np.abs(col - CENTRO)
    caminho = novo_arquivo()
    ds = gdal.GetDriverByName("GTiff").Create(caminho, COLUNAS, LINHAS, 1, gdal.GDT_Float32)
    ds.SetGeoTransform((X0, CELULA, 0, Y0, 0, -CELULA))
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(32720)
    ds.SetProjection(srs.ExportToWkt())
    ds.GetRasterBand(1).SetNoDataValue(-9999)
    ds.GetRasterBand(1).WriteArray(dados)
    return caminho


# Bacia: 30 linhas e 21 colunas centradas no canal
BACIA = (X0 + 10 * CELULA, Y0 - 50 * CELULA, X0 + 31 * CELULA, Y0 - 20 * CELULA)


class TestPlugin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.janela = Janela()
        cls.plugin = sigweb_mindu.classFactory(cls.janela)
        cls.plugin.initGui()

    @classmethod
    def tearDownClass(cls):
        cls.plugin.unload()

    def rodar(self, alg, parametros):
        contexto, registro = QgsProcessingContext(), Registro()
        contexto.setProject(QgsProject.instance())
        algoritmo = QgsApplication.processingRegistry().algorithmById(alg).create()
        valido, motivo = algoritmo.checkParameterValues(parametros, contexto)
        self.assertTrue(valido, motivo)
        saida, ok = algoritmo.run(parametros, contexto, registro, catchExceptions=False)
        self.assertTrue(ok)
        self.contexto = contexto  # as camadas temporárias vivem enquanto o contexto existir
        return {k: contexto.takeResultLayer(v) or v for k, v in saida.items()}, registro

    def hand(self, **mudancas):
        parametros = {"RELEVO": relevo(), "BACIA": camada("Polygon", [(retangulo(*BACIA), "b")]),
                      "LIMIAR": 5.0, "CORTE": 5.0, "FOLGA": 270.0,
                      "HAND": novo_arquivo(), "DRENAGEM": novo_arquivo(),
                      "MANCHA": "memory:", "TABELA": "memory:"}
        self.arquivo_hand = parametros["HAND"]
        return self.rodar("sigweb:calcular_hand", {**parametros, **mudancas})

    # ---------------------------------------------------------------- HAND
    def test_hand_do_vale(self):
        meio = (BACIA[1] + BACIA[3]) / 2
        setores = camada("Polygon", [(retangulo(BACIA[0], meio, BACIA[2], BACIA[3]), "Norte"),
                                     (retangulo(BACIA[0], BACIA[1], BACIA[2], meio), "Sul")])
        saida, registro = self.hand(SETORES=setores, CAMPO="nome")
        self.assertEqual(registro.avisos, [])
        linhas = {f["setor"]: f for f in saida["TABELA"].getFeatures()}
        self.assertEqual(set(linhas), {"Norte", "Sul", "Bacia inteira"})
        # Até 5 m: o canal e duas células de cada lado = 5 das 21 colunas, em 30 linhas
        esperado = 5 * 30 * CELULA * CELULA / 1e4
        self.assertAlmostEqual(linhas["Bacia inteira"]["suscetivel_ha"], esperado, delta=esperado * 0.003)
        self.assertAlmostEqual(linhas["Bacia inteira"]["suscetivel_pct"], 100 * 5 / 21, delta=0.01)
        self.assertAlmostEqual(linhas["Norte"]["suscetivel_ha"], linhas["Sul"]["suscetivel_ha"], delta=0.01)
        mancha = next(saida["MANCHA"].getFeatures())
        self.assertAlmostEqual(mancha.geometry().area(), esperado * 1e4, delta=1)
        self.assertIn("Não é profundidade", mancha["aviso"])
        hand = gdal.Open(self.arquivo_hand).ReadAsArray()
        self.assertAlmostEqual(float(hand[hand != -9999].max()), 20.0, delta=0.02)

    def test_hand_em_graus_da_a_mesma_area(self):
        graus = novo_arquivo()
        gdal.Warp(graus, relevo(), dstSRS="EPSG:4326", resampleAlg="near", dstNodata=-9999)
        saida, _ = self.hand(RELEVO=graus)
        area = next(saida["TABELA"].getFeatures())["area_ha"]
        self.assertAlmostEqual(area, 21 * 30 * 0.09, delta=21 * 30 * 0.09 * 0.02)

    def test_hand_recusa_entradas_impossiveis(self):
        fora = camada("Polygon", [(retangulo(X0 - 500, SUL, LESTE, Y0), "b")])
        with self.assertRaisesRegex(QgsProcessingException, "não cobre"):
            self.hand(BACIA=fora)
        with self.assertRaisesRegex(QgsProcessingException, "limiar menor"):
            self.hand(LIMIAR=99999.0)
        with self.assertRaisesRegex(QgsProcessingException, "sem projeção"):
            self.hand(BACIA=camada("Polygon", [(retangulo(*BACIA), "b")], crs=""))
        with self.assertRaisesRegex(QgsProcessingException, "nenhum polígono"):
            self.hand(BACIA=camada("Polygon", []))

    def test_hand_avisa_sobre_buraco_e_folga(self):
        dados = np.full((LINHAS, COLUNAS), 10.0) + 2.0 * np.abs(np.arange(COLUNAS) - CENTRO)
        dados[30, 12] = -9999
        _, registro = self.hand(RELEVO=relevo(dados), FOLGA=5000.0)
        self.assertTrue(any("sem altitude" in a for a in registro.avisos), registro.avisos)
        self.assertTrue(any("antes da folga" in a for a in registro.avisos), registro.avisos)

    # ---------------------------------------------------------------- exposição
    def test_exposicao(self):
        # Duas zonas de 1 km x 1 km; a mancha (duas partes sobrepostas) cobre a metade sul da primeira
        zonas = camada("Polygon", [(retangulo(X0, Y0, X0 + 1000, Y0 + 1000), "A"),
                                   (retangulo(X0 + 1000, Y0, X0 + 2000, Y0 + 1000), "B")])
        mancha = camada("Polygon", [(retangulo(X0, Y0, X0 + 1000, Y0 + 400), "1"),
                                    (retangulo(X0, Y0 + 300, X0 + 1000, Y0 + 500), "2")])
        pontos = camada("Point", [(f"POINT({X0 + 500} {Y0 + 350})", 3), (f"POINT({X0 + 500} {Y0 + 900})", 1),
                                  (f"POINT({X0 + 1500} {Y0 + 100})", None), (f"POINT({X0 - 50} {Y0})", 9)],
                        "pessoas:integer")
        saida, registro = self.rodar("sigweb:medir_exposicao", {
            "MANCHA": mancha, "ZONAS": zonas, "CAMPO": "nome", "PONTOS": pontos, "PESO": "pessoas", "SAIDA": "memory:"})
        a, b = sorted(saida["SAIDA"].getFeatures(), key=lambda f: f["zona"])
        self.assertAlmostEqual(a["area_ha"], 100, delta=0.3)
        self.assertAlmostEqual(a["exposta_pct"], 50, delta=0.01)
        self.assertEqual((a["pontos"], a["pontos_exp"], a["peso"], a["peso_exp"]), (2, 1, 4.0, 3.0))
        self.assertEqual((b["exposta_ha"], b["pontos"], b["pontos_exp"], b["peso"]), (0.0, 1, 0, 0.0))
        self.assertTrue(any("fora de todas" in t for t in registro.avisos))
        self.assertTrue(any("sem peso" in t for t in registro.avisos))

    def test_exposicao_sem_pontos_e_com_projecoes_diferentes(self):
        zona = camada("Polygon", [("POLYGON((-60 -3,-59.99 -3,-59.99 -3.01,-60 -3.01,-60 -3))", "Z")], crs="EPSG:4326")
        # Polígono em laço: precisa ser corrigido antes do cruzamento
        mancha = camada("Polygon", [("POLYGON((-60 -3,-59.99 -3.01,-59.99 -3,-60 -3.01,-60 -3))", "m")],
                        crs="EPSG:4674")
        saida, _ = self.rodar("sigweb:medir_exposicao",
                              {"MANCHA": mancha, "ZONAS": zona, "CAMPO": "nome", "SAIDA": "memory:"})
        f = next(saida["SAIDA"].getFeatures())
        self.assertAlmostEqual(f["exposta_pct"], 50, delta=0.1)
        self.assertEqual(saida["SAIDA"].fields().indexOf("pontos"), -1)

    # ---------------------------------------------------------------- painel
    def test_camadas_abrem_com_estilo_e_sem_repetir(self):
        projeto = QgsProject()
        arquivos = [c[0] for c in p.CAMADAS]
        self.assertEqual(p.carregar_camadas(arquivos[3:], projeto), [])
        self.assertEqual(p.carregar_camadas(arquivos, projeto), [])
        for c in projeto.mapLayers().values():
            self.assertNotIn(os.path.normcase(p.PASTA_PLUGIN), os.path.normcase(os.path.abspath(c.source())))
        ordem = [no.layer().name() for no in projeto.layerTreeRoot().findGroup(p.GRUPO).findLayers()]
        self.assertEqual(ordem, [c[1] for c in p.CAMADAS])
        contagem = {c.name(): c.featureCount() for c in projeto.mapLayers().values()}
        self.assertEqual(contagem["Domicílios em área de inundação"], 15372)
        self.assertEqual(contagem["Setores de risco (SGB/CPRM)"], 79)

    def test_modelos_classificam_todas_as_feicoes(self):
        projeto = QgsProject()
        arquivos = ["agrupamentos_setores.geojson", "iva_microbacias.geojson", "suscetibilidade_deslizamento.geojson"]
        self.assertEqual(p.carregar_camadas(arquivos, projeto), [])
        contagens = {}
        for c in projeto.mapLayers().values():
            contexto, estilo, por_classe = QgsRenderContext(), c.renderer().clone(), {}
            contexto.setExpressionContext(c.createExpressionContext())
            estilo.startRender(contexto, c.fields())
            nomes = {i.ruleKey(): i.label() for i in estilo.legendSymbolItems()}
            for f in c.getFeatures():
                contexto.expressionContext().setFeature(f)
                chaves = estilo.legendKeysForFeature(f, contexto) & set(nomes)  # sem a regra raiz
                self.assertEqual(len(chaves), 1, f.attributes())  # nem de fora, nem em duas classes
                rotulo = nomes[next(iter(chaves))]
                por_classe[rotulo] = por_classe.get(rotulo, 0) + 1
            estilo.stopRender(contexto)
            contagens[c.name().split()[0]] = por_classe
        # Os mesmos números de docs/10_MODELOS_EXPLORATORIOS.md
        self.assertEqual(contagens["Exposição"], {"Nenhum domicílio": 540, "Até 10%": 104, "10% a 30%": 90,
                                                  "30% a 60%": 59, "Mais de 60%": 25, "Menos de 20 domicílios": 57})
        self.assertEqual(contagens["IVA"]["Microbacia sem nota"], 68)
        self.assertEqual(len(contagens["Suscetibilidade"]), 5)

    def test_situacao_nunca_inventa_valor(self):
        nada = {"rio": p.INDISPONIVEL, "chuva_1h": p.INDISPONIVEL, "chuva_24h": p.INDISPONIVEL}
        for corpo in (b"", b"<html>", b"[]", b"{}", b'{"telemetria_tempo_real": null}',
                      b'{"telemetria_tempo_real": {"ana_hidrologia": {"online": false, "cota_rio_negro_m": 20}}}'):
            self.assertEqual(p.resumir_situacao(corpo), nada, corpo)
        textos = p.resumir_situacao(json.dumps({"telemetria_tempo_real": {
            "ana_hidrologia": {"online": True, "cota_rio_negro_m": 21.5, "data_leitura": "2026-12-26T10:15:00-04:00"},
            "chuva_medida": {"online": True, "max_1h_mm": 0.0, "max_24h_mm": None}}}))
        self.assertEqual(textos, {"rio": "21,50 m\nlido em 26/12 às 10:15", "chuva_1h": "0,0 mm",
                                  "chuva_24h": p.INDISPONIVEL})

    def test_botoes_nao_mudam_de_lugar_quando_a_leitura_chega(self):
        painel = p.Painel(lambda _: None, lambda _: None)
        painel.resize(300, 700)
        painel.show()
        app.processEvents()
        antes = [caixa.mapTo(painel, caixa.rect().topLeft()).y() for caixa in painel.caixas.values()]
        for texto in ("consultando...", "21,50 m\nlido em 26/12 às 10:15", p.INDISPONIVEL):
            for rotulo in painel.textos.values():
                rotulo.setText(texto)
            app.processEvents()
            depois = [caixa.mapTo(painel, caixa.rect().topLeft()).y() for caixa in painel.caixas.values()]
            self.assertEqual(antes, depois, texto)
        painel.close()

    def test_sem_conexao_mostra_indisponivel_e_libera_o_botao(self):
        original, p.URL_SITUACAO = p.URL_SITUACAO, "http://127.0.0.1:9/"
        try:
            painel = self.plugin.painel
            painel.atualizar()
            for _ in range(2000):
                app.processEvents()
                if painel.botao_atualizar.isEnabled():
                    break
                time.sleep(0.01)
            self.assertTrue(painel.botao_atualizar.isEnabled())
            self.assertEqual(painel.textos["rio"].text(), p.INDISPONIVEL)
        finally:
            p.URL_SITUACAO = original

    def test_desligar_durante_a_consulta_e_religar(self):
        original, p.URL_SITUACAO = p.URL_SITUACAO, "http://127.0.0.1:9/"
        try:
            plugin = sigweb_mindu.classFactory(self.janela)
            type(self).plugin.unload()
            plugin.initGui()
            plugin.painel.atualizar()
            plugin.unload()
            for _ in range(50):
                app.processEvents()
            plugin.initGui()
            self.assertIsNotNone(QgsApplication.processingRegistry().algorithmById("sigweb:calcular_hand"))
            type(self).plugin = plugin
        finally:
            p.URL_SITUACAO = original


if __name__ == "__main__":
    resultado = unittest.main(exit=False, verbosity=2).result
    QgsProject.instance().clear()
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0 if resultado.wasSuccessful() else 1)  # o QGIS pode travar ao encerrar sem janela
