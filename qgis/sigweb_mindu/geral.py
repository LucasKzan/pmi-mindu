"""Funções usadas pelas duas ferramentas de Processamento."""

from qgis.core import (
    Qgis,
    QgsDistanceArea,
    QgsFeatureRequest,
    QgsGeometry,
    QgsProcessingException,
    QgsProcessingFeatureSource,
    QgsProcessingUtils,
    QgsWkbTypes,
)

AVISO_HAND = (
    "Suscetibilidade do terreno em relação à drenagem. Não é profundidade, probabilidade "
    "nem previsão de alagamento, e não substitui a Defesa Civil (199)."
)


def exigir_projecao(crs, nome):
    if not crs.isValid():
        raise QgsProcessingException(f"A camada de {nome} está sem projeção definida. Defina a projeção e tente de novo.")


def medidor(crs, contexto):
    """Mede área sobre o elipsoide: vale para camadas em graus e em qualquer projeção."""
    da = QgsDistanceArea()
    da.setSourceCrs(crs, contexto.transformContext())
    da.setEllipsoid(crs.ellipsoidAcronym() or "EPSG:7030")
    return da


def hectares(da, geometria):
    return da.convertAreaMeasurement(da.measureArea(geometria), Qgis.AreaUnit.Hectares)


def aplicar_estilo(id_camada, contexto, estilo):
    camada = QgsProcessingUtils.mapLayerFromString(id_camada, contexto) if id_camada else None
    if camada is not None:
        camada.setRenderer(estilo)
        camada.triggerRepaint()


def percentual(parte, todo):
    return round(100.0 * parte / todo, 2) if todo else None


def ler_feicoes(fonte, crs, contexto):
    """Feições com geometria, já na projeção pedida e com os polígonos corrigidos."""
    pedido = QgsFeatureRequest().setDestinationCrs(crs, contexto.transformContext())
    for feicao in fonte.getFeatures(pedido, QgsProcessingFeatureSource.FlagSkipGeometryValidityChecks):
        geometria = feicao.geometry()
        if geometria.isEmpty():
            continue
        if geometria.type() == QgsWkbTypes.PolygonGeometry and not geometria.isGeosValid():
            feicao.setGeometry(so_poligonos(geometria.makeValid()))
        yield feicao


def so_poligonos(geometria):
    """Descarta pontos e linhas soltos que as operações entre polígonos podem devolver."""
    geometria = QgsGeometry(geometria)
    geometria.convertGeometryCollectionToSubclass(QgsWkbTypes.PolygonGeometry)
    geometria.convertToMultiType()
    return geometria
