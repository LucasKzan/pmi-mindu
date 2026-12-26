"""Painel lateral: situação atual e camadas do Mindu."""

import configparser
import json
import os
import shutil
from datetime import datetime

from qgis.core import (
    QgsApplication,
    QgsCategorizedSymbolRenderer,
    QgsFillSymbol,
    QgsGraduatedSymbolRenderer,
    QgsLineSymbol,
    QgsMarkerSymbol,
    QgsNetworkAccessManager,
    QgsProject,
    QgsRendererCategory,
    QgsRendererRange,
    QgsSingleSymbolRenderer,
    QgsVectorLayer,
)
from qgis.PyQt.QtCore import Qt, QUrl
from qgis.PyQt.QtNetwork import QNetworkReply, QNetworkRequest
from qgis.PyQt.QtWidgets import (
    QCheckBox,
    QDockWidget,
    QFormLayout,
    QGroupBox,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

URL_SITUACAO = "https://pmi-mindu-backend.onrender.com/api/hidrologia/tempo-real"
TENTATIVAS = 2  # a API hospedada pode estar dormindo e perder a primeira consulta
PASTA_PLUGIN = os.path.dirname(__file__)
GRUPO = "SIGWEB Mindu"
INDISPONIVEL = "indisponível"


# ------------------------------------------------------------------ cores do site (mapa_oficial.html)
def _area(cor, contorno, largura="0.4", opacidade=1.0, estilo="solid"):
    simbolo = QgsFillSymbol.createSimple(
        {"color": cor, "style": estilo, "outline_color": contorno, "outline_width": largura})
    simbolo.setOpacity(opacidade)
    return simbolo


def _bacia():
    return QgsSingleSymbolRenderer(_area("#173f2f", "#173f2f", "0.8", estilo="no"))


def _drenagem():
    return QgsSingleSymbolRenderer(QgsLineSymbol.createSimple({"color": "#2f6fb0", "width": "0.4"}))


def _cursos():
    cores = (("alto_curso", "#c9a227", "Alto Curso"), ("medio_curso", "#4f78c4", "Médio Curso"),
             ("baixo_curso", "#8d4f9e", "Baixo Curso"))
    return QgsCategorizedSymbolRenderer(
        "codigo", [QgsRendererCategory(v, _area(c, c, opacidade=0.35), r) for v, c, r in cores])


def _risco():
    return QgsCategorizedSymbolRenderer("GRAU_RISCO", [
        QgsRendererCategory("Muito alto", _area("#d6261c", "#7a0d07", opacidade=0.8), "Muito alto"),
        QgsRendererCategory("Alto", _area("#f08c00", "#8a4b00", opacidade=0.8), "Alto"),
    ])


def _bairros():
    faixas = ((0, 0, "#efe5f3", "Nenhum"), (1, 300, "#dcc3e3", "1 a 300"), (301, 1500, "#b98cc6", "301 a 1.500"),
              (1501, 3000, "#8d4f9e", "1.501 a 3.000"), (3001, 1e9, "#5b2375", "Mais de 3.000"))
    return QgsGraduatedSymbolRenderer("domicilios_inundacao", [
        QgsRendererRange(a, b, _area(c, "#475569", "0.25", 0.5), r) for a, b, c, r in faixas])


def _domicilios():
    return QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple(
        {"name": "circle", "color": "#5b2375", "size": "0.8", "outline_style": "no"}))


# (arquivo, nome, estilo, marcada ao abrir), de cima para baixo no mapa
CAMADAS = (
    ("domicilios_inundacao.geojson", "Domicílios em área de inundação", _domicilios, False),
    ("areas_risco_cprm.geojson", "Setores de risco (SGB/CPRM)", _risco, True),
    ("rede_drenagem_mindu.geojson", "Rede de drenagem", _drenagem, True),
    ("bacia_mindu_oficial.geojson", "Limite da bacia", _bacia, True),
    ("bairros_mindu.geojson", "Bairros (domicílios em área de inundação)", _bairros, False),
    ("cursos_mindu.geojson", "Alto, Médio e Baixo Curso", _cursos, False),
)


def pasta_dados():
    """Copia as camadas para o perfil do QGIS e devolve a pasta.

    Abertas de dentro do plugin, elas ficariam presas no Windows e impediriam atualizar ou desinstalar; e os
    projetos salvos perderiam as camadas. A pasta leva a versão: ao mudar os dados, mude a versão do plugin.
    """
    metadados = configparser.ConfigParser(interpolation=None)
    metadados.read(os.path.join(PASTA_PLUGIN, "metadata.txt"), encoding="utf-8")
    pasta = os.path.join(QgsApplication.qgisSettingsDirPath(), "sigweb_mindu_dados", metadados["general"]["version"])
    os.makedirs(pasta, exist_ok=True)
    for arquivo, *_ in CAMADAS:
        destino = os.path.join(pasta, arquivo)
        if not os.path.exists(destino):
            shutil.copyfile(os.path.join(PASTA_PLUGIN, "dados", arquivo), destino + ".parcial")
            os.replace(destino + ".parcial", destino)
    return pasta


def carregar_camadas(arquivos, projeto=None):
    """Põe as camadas pedidas no grupo do plugin, sem repetir as que já estão lá. Devolve as que falharam."""
    projeto = projeto or QgsProject.instance()
    raiz = projeto.layerTreeRoot()
    grupo = raiz.findGroup(GRUPO) or raiz.insertGroup(0, GRUPO)
    presentes = {no.layer().name() for no in grupo.findLayers() if no.layer()}
    falhas, pasta = [], pasta_dados()
    for arquivo, nome, estilo, _ in CAMADAS:
        if arquivo not in arquivos or nome in presentes:
            continue
        camada = QgsVectorLayer(os.path.join(pasta, arquivo), nome, "ogr")
        if not camada.isValid():
            falhas.append(nome)
            continue
        camada.setRenderer(estilo())
        camada.setReadOnly(True)
        projeto.addMapLayer(camada, False)
        # Mantém a ordem de CAMADAS mesmo quando as camadas entram em momentos diferentes
        nomes = [c[1] for c in CAMADAS]
        acima = [no for no in grupo.findLayers() if no.layer() and no.layer().name() in nomes[:nomes.index(nome)]]
        grupo.insertLayer(len(acima), camada)
    return falhas


# ------------------------------------------------------------------ leitura da API
def _numero(valor, unidade, casas):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return INDISPONIVEL
    return f"{valor:.{casas}f} {unidade}".replace(".", ",")


def _hora(texto):
    try:
        return datetime.fromisoformat(texto).strftime("\nlido em %d/%m às %H:%M")
    except (TypeError, ValueError):
        return ""


def resumir_situacao(corpo):
    """Textos do painel a partir da resposta da API. O que faltar aparece como indisponível, nunca estimado."""
    textos = {"rio": INDISPONIVEL, "chuva_1h": INDISPONIVEL, "chuva_24h": INDISPONIVEL}
    try:
        telemetria = json.loads(corpo)["telemetria_tempo_real"]
        rio, chuva = telemetria.get("ana_hidrologia") or {}, telemetria.get("chuva_medida") or {}
        if rio.get("online"):
            textos["rio"] = _numero(rio.get("cota_rio_negro_m"), "m", 2)
            if textos["rio"] != INDISPONIVEL:
                textos["rio"] += _hora(rio.get("data_leitura"))
        if chuva.get("online"):
            for chave, campo in (("chuva_1h", "max_1h_mm"), ("chuva_24h", "max_24h_mm")):
                textos[chave] = _numero(chuva.get(campo), "mm", 1)
                if textos[chave] != INDISPONIVEL:
                    textos[chave] += _hora(chuva.get("ultima_leitura"))
    except (ValueError, KeyError, TypeError, AttributeError):
        pass
    return textos


class Painel(QDockWidget):
    def __init__(self, abrir_ferramenta, avisar, pai=None):
        super().__init__("SIGWEB Mindu", pai)
        self.setObjectName("PainelSigwebMindu")
        self._avisar = avisar
        self._resposta = None

        situacao = QGroupBox("Situação atual")
        linhas = QFormLayout(situacao)
        self.textos = {}
        for chave, rotulo in (("rio", "Rio Negro"), ("chuva_1h", "Maior chuva em 1 h"),
                              ("chuva_24h", "Maior chuva em 24 h")):
            self.textos[chave] = QLabel("clique em Atualizar")
            self.textos[chave].setWordWrap(True)
            # Já reserva as duas linhas da leitura: senão os botões descem quando ela chega
            self.textos[chave].setMinimumHeight(2 * self.textos[chave].fontMetrics().lineSpacing() + 2)
            linhas.addRow(f"{rotulo}:", self.textos[chave])
        fontes = QLabel("Fontes: ANA (Porto de Manaus) e pluviômetros do CEMADEN na bacia.")
        fontes.setWordWrap(True)
        linhas.addRow(fontes)
        self.botao_atualizar = QPushButton("Atualizar")
        self.botao_atualizar.clicked.connect(lambda: self.atualizar())
        linhas.addRow(self.botao_atualizar)

        camadas = QGroupBox("Camadas do Mindu")
        coluna = QVBoxLayout(camadas)
        self.caixas = {}
        for arquivo, nome, _, marcada in CAMADAS:
            self.caixas[arquivo] = QCheckBox(nome)
            self.caixas[arquivo].setChecked(marcada)
            coluna.addWidget(self.caixas[arquivo])
        botao = QPushButton("Carregar camadas")
        botao.clicked.connect(lambda: self.carregar())
        coluna.addWidget(botao)

        ferramentas = QGroupBox("Ferramentas para qualquer bacia")
        coluna = QVBoxLayout(ferramentas)
        for texto, alg in (("Calcular HAND", "sigweb:calcular_hand"), ("Medir exposição", "sigweb:medir_exposicao")):
            botao = QPushButton(texto)
            botao.clicked.connect(lambda _=False, a=alg: abrir_ferramenta(a))
            coluna.addWidget(botao)

        origem = QLabel("No Mindu, o site usa o HAND da ANA. O cálculo daqui é próprio e dá uma área maior.")
        origem.setWordWrap(True)
        coluna.addWidget(origem)

        aviso = QLabel("Ferramenta de pesquisa. Não substitui os alertas da Defesa Civil (199).")
        aviso.setWordWrap(True)
        corpo = QWidget()
        coluna = QVBoxLayout(corpo)
        for item in (situacao, camadas, ferramentas, aviso):
            coluna.addWidget(item)
        coluna.addStretch()
        self.setWidget(corpo)
        self.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea | Qt.DockWidgetArea.RightDockWidgetArea)

    def carregar(self):
        try:
            falhas = carregar_camadas([a for a, caixa in self.caixas.items() if caixa.isChecked()])
        except OSError as erro:
            self._avisar(f"Não foi possível copiar as camadas para o perfil do QGIS: {erro}")
            return
        if falhas:
            self._avisar("Não foi possível abrir: " + ", ".join(falhas) + ". Reinstale o plugin.")

    # -------------------------------------------------------------- consulta em segundo plano
    def atualizar(self, restantes=TENTATIVAS):
        if self._resposta is not None:
            return
        self.botao_atualizar.setEnabled(False)
        for rotulo in self.textos.values():
            rotulo.setText("consultando...")
        self._resposta = QgsNetworkAccessManager.instance().get(QNetworkRequest(QUrl(URL_SITUACAO)))
        self._resposta.finished.connect(lambda: self._receber(restantes - 1))

    def _receber(self, restantes):
        resposta, self._resposta = self._resposta, None
        if resposta is None:  # painel encerrado durante a consulta
            return
        ok = resposta.error() == QNetworkReply.NetworkError.NoError
        corpo = bytes(resposta.readAll()) if ok else b""
        resposta.deleteLater()
        if not ok and restantes > 0:
            self.atualizar(restantes)
            return
        for chave, texto in resumir_situacao(corpo).items():
            self.textos[chave].setText(texto)
        self.botao_atualizar.setEnabled(True)

    def encerrar(self):
        """Interrompe a consulta em andamento, para nada chegar depois que o painel deixar de existir."""
        resposta, self._resposta = self._resposta, None
        if resposta is not None:
            resposta.abort()
            resposta.deleteLater()
