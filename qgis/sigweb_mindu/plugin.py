"""Liga o plugin ao QGIS: botão, menu, painel e ferramentas de Processamento."""

import os

from qgis.core import QgsApplication, QgsProcessingProvider
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QIcon

from .alg_exposicao import MedirExposicao
from .alg_hand import CalcularHand
from .painel import Painel

ICONE = os.path.join(os.path.dirname(__file__), "icone.svg")


class Provedor(QgsProcessingProvider):
    def id(self):
        return "sigweb"

    def name(self):
        return "SIGWEB"

    def icon(self):
        return QIcon(ICONE)

    def loadAlgorithms(self):
        self.addAlgorithm(CalcularHand())
        self.addAlgorithm(MedirExposicao())


class PluginSigweb:
    def __init__(self, iface):
        self.iface = iface
        self.provedor = self.painel = self.acao = None

    def initProcessing(self):
        self.provedor = Provedor()
        QgsApplication.processingRegistry().addProvider(self.provedor)

    def initGui(self):
        self.initProcessing()
        self.painel = Painel(self._abrir_ferramenta, self._avisar, self.iface.mainWindow())
        self.iface.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.painel)
        self.painel.hide()
        self.acao = self.painel.toggleViewAction()
        self.acao.setIcon(QIcon(ICONE))
        self.iface.addToolBarIcon(self.acao)
        self.iface.addPluginToMenu("SIGWEB Mindu", self.acao)

    def unload(self):
        if self.painel is not None:
            self.painel.encerrar()
            self.iface.removePluginMenu("SIGWEB Mindu", self.acao)
            self.iface.removeToolBarIcon(self.acao)
            self.iface.removeDockWidget(self.painel)
            self.painel.deleteLater()
            self.painel = self.acao = None
        if self.provedor is not None:
            QgsApplication.processingRegistry().removeProvider(self.provedor)
            self.provedor = None

    def _abrir_ferramenta(self, alg):
        import processing  # só existe com o QGIS aberto e o Processamento ligado

        processing.execAlgorithmDialog(alg)

    def _avisar(self, texto):
        self.iface.messageBar().pushWarning("SIGWEB Mindu", texto)
