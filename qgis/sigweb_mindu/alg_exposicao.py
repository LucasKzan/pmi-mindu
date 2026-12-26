"""Ferramenta "Medir exposição": quanto de cada zona, e quantos pontos, estão dentro de uma mancha."""

from qgis.core import (
    NULL,
    QgsFeature,
    QgsFeatureSink,
    QgsField,
    QgsFields,
    QgsFillSymbol,
    QgsGeometry,
    QgsGraduatedSymbolRenderer,
    QgsProcessing,
    QgsProcessingAlgorithm,
    QgsProcessingException,
    QgsProcessingParameterFeatureSink,
    QgsProcessingParameterFeatureSource,
    QgsProcessingParameterField,
    QgsRendererRange,
    QgsSpatialIndex,
    QgsWkbTypes,
)
from qgis.PyQt.QtCore import QMetaType

from .geral import aplicar_estilo, exigir_projecao, hectares, ler_feicoes, medidor, percentual, so_poligonos


def preparar(geometria):
    """Motor que testa muitos pontos contra a mesma geometria com rapidez."""
    motor = QgsGeometry.createGeometryEngine(geometria.constGet())
    motor.prepareGeometry()
    return motor


class MedirExposicao(QgsProcessingAlgorithm):
    MANCHA, ZONAS, CAMPO, PONTOS, PESO, SAIDA = "MANCHA", "ZONAS", "CAMPO", "PONTOS", "PESO", "SAIDA"

    def name(self):
        return "medir_exposicao"

    def displayName(self):
        return "Medir exposição"

    def createInstance(self):
        return MedirExposicao()

    def shortHelpString(self):
        return (
            "Cruza uma mancha com zonas, como bairros, e mostra a área de cada zona dentro dela. Com uma camada de "
            "pontos, como domicílios, conta também quantos estão dentro.\n\n"
            "Mancha: a da ferramenta Calcular HAND ou qualquer outra em polígonos. Partes sobrepostas contam uma vez.\n"
            "Peso: campo numérico somado por ponto, como o número de moradores.\n\n"
            "Pontos fora de todas as zonas não entram na tabela; o total deles aparece no registro.\n"
            "Estar dentro da mancha indica exposição, e não que o local vá alagar."
        )

    def initAlgorithm(self, config=None):
        poligono = [QgsProcessing.TypeVectorPolygon]
        fonte = QgsProcessingParameterFeatureSource
        self.addParameter(fonte(self.MANCHA, "Mancha", poligono))
        self.addParameter(fonte(self.ZONAS, "Zonas (bairros, setores)", poligono))
        self.addParameter(QgsProcessingParameterField(
            self.CAMPO, "Campo com o nome da zona", parentLayerParameterName=self.ZONAS))
        self.addParameter(fonte(self.PONTOS, "Pontos (domicílios)", [QgsProcessing.TypeVectorPoint], optional=True))
        self.addParameter(QgsProcessingParameterField(
            self.PESO, "Campo de peso (pessoas)", parentLayerParameterName=self.PONTOS,
            type=QgsProcessingParameterField.Numeric, optional=True))
        self.addParameter(QgsProcessingParameterFeatureSink(self.SAIDA, "Exposição por zona", poligono[0]))

    def processAlgorithm(self, parametros, contexto, feedback):
        fontes = {n: self.parameterAsSource(parametros, n, contexto) for n in (self.MANCHA, self.ZONAS, self.PONTOS)}
        campo = self.parameterAsString(parametros, self.CAMPO, contexto)
        peso = self.parameterAsString(parametros, self.PESO, contexto)
        for n in (self.MANCHA, self.ZONAS):
            if fontes[n] is None:
                raise QgsProcessingException(self.invalidSourceError(parametros, n))
        for n, nome in ((self.MANCHA, "mancha"), (self.ZONAS, "zonas"), (self.PONTOS, "pontos")):
            if fontes[n] is not None:
                exigir_projecao(fontes[n].sourceCrs(), nome)
        com_pontos = fontes[self.PONTOS] is not None
        crs = fontes[self.ZONAS].sourceCrs()

        mancha = QgsGeometry.unaryUnion([f.geometry() for f in ler_feicoes(fontes[self.MANCHA], crs, contexto)])
        if mancha.isEmpty():
            raise QgsProcessingException("A camada da mancha não tem nenhum polígono.")
        zonas = list(ler_feicoes(fontes[self.ZONAS], crs, contexto))
        if not zonas:
            raise QgsProcessingException("A camada de zonas não tem nenhum polígono.")

        campos = QgsFields()
        campos.append(QgsField("zona", QMetaType.Type.QString))
        for nome in ("area_ha", "exposta_ha", "exposta_pct"):
            campos.append(QgsField(nome, QMetaType.Type.Double))
        if com_pontos:
            campos.append(QgsField("pontos", QMetaType.Type.Int))
            campos.append(QgsField("pontos_exp", QMetaType.Type.Int))
            campos.append(QgsField("pontos_pct", QMetaType.Type.Double))
            if peso:
                for nome in ("peso", "peso_exp", "peso_pct"):
                    campos.append(QgsField(nome, QMetaType.Type.Double))
        destino, id_destino = self.parameterAsSink(parametros, self.SAIDA, contexto, campos,
                                                   QgsWkbTypes.MultiPolygon, crs)
        if destino is None:
            raise QgsProcessingException(self.invalidSinkError(parametros, self.SAIDA))

        contagem = [[0, 0, 0.0, 0.0] for _ in zonas]  # pontos, expostos, peso, peso exposto
        if com_pontos and not self._contar(fontes[self.PONTOS], peso, crs, contexto, feedback, mancha, zonas, contagem):
            return {}

        da = medidor(crs, contexto)
        for i, zona in enumerate(zonas):
            if feedback.isCanceled():
                return {}
            total = hectares(da, zona.geometry())
            exposta = hectares(da, so_poligonos(zona.geometry().intersection(mancha)))
            atributos = [str(zona[campo]), round(total, 2), round(exposta, 2), percentual(exposta, total)]
            if com_pontos:
                n, n_exp, p, p_exp = contagem[i]
                atributos += [n, n_exp, percentual(n_exp, n)]
                if peso:
                    atributos += [p, p_exp, percentual(p_exp, p)]
            feicao = QgsFeature(campos)
            feicao.setGeometry(so_poligonos(zona.geometry()))
            feicao.setAttributes(atributos)
            destino.addFeature(feicao, QgsFeatureSink.FastInsert)
            feedback.setProgress(80 + 20 * (i + 1) / len(zonas))
        self.id_destino = id_destino
        return {self.SAIDA: id_destino}

    def postProcessAlgorithm(self, contexto, feedback):
        """Pinta as zonas pela parte da área que está dentro da mancha."""
        faixas = ((0, 10, "#efe5f3"), (10, 20, "#dcc3e3"), (20, 30, "#b98cc6"), (30, 50, "#8d4f9e"), (50, 100, "#5b2375"))
        aplicar_estilo(getattr(self, "id_destino", None), contexto, QgsGraduatedSymbolRenderer("exposta_pct", [
            QgsRendererRange(a, b, QgsFillSymbol.createSimple(
                {"color": cor, "outline_color": "#475569", "outline_width": "0.25"}), f"{a} a {b}% da área")
            for a, b, cor in faixas]))
        return {}

    def _contar(self, fonte, peso, crs, contexto, feedback, mancha, zonas, contagem):
        """Preenche a contagem de cada zona. Devolve False se a pessoa cancelar."""
        indice = QgsSpatialIndex()
        for i, zona in enumerate(zonas):
            indice.addFeature(i, zona.geometry().boundingBox())
        motores, motor_mancha = [preparar(z.geometry()) for z in zonas], preparar(mancha)
        total = expostos = fora = sem_peso = 0
        for k, ponto in enumerate(ler_feicoes(fonte, crs, contexto)):
            if k % 500 == 0:
                if feedback.isCanceled():
                    return False
                feedback.setProgress(80 * k / max(fonte.featureCount(), 1))
            geometria = ponto.geometry()
            exposto = motor_mancha.intersects(geometria.constGet())
            valor = 0.0
            if peso:
                if ponto[peso] is None or ponto[peso] == NULL:
                    sem_peso += 1
                else:
                    valor = float(ponto[peso])
            total += 1
            expostos += exposto
            achou = False
            for i in indice.intersects(geometria.boundingBox()):
                if motores[i].intersects(geometria.constGet()):
                    achou = True
                    c = contagem[i]
                    c[0] += 1
                    c[1] += exposto
                    c[2] += valor
                    c[3] += valor * exposto
            fora += not achou
        feedback.pushInfo(f"Pontos dentro da mancha: {expostos} de {total}.")
        if fora:
            feedback.pushWarning(f"{fora} pontos estão fora de todas as zonas e não entraram na tabela.")
        if sem_peso:
            feedback.pushWarning(f"{sem_peso} pontos estão sem peso e contaram como zero.")
        return True
