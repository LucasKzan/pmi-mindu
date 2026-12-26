"""Ferramenta "Calcular HAND": do relevo e do limite da bacia à mancha suscetível."""

import math
import os

import numpy as np
from osgeo import gdal, ogr, osr
from qgis.core import (
    QgsFeature,
    QgsFeatureSink,
    QgsField,
    QgsFields,
    QgsFillSymbol,
    QgsGeometry,
    QgsPointXY,
    QgsProcessing,
    QgsProcessingAlgorithm,
    QgsProcessingException,
    QgsProcessingParameterFeatureSink,
    QgsProcessingParameterFeatureSource,
    QgsProcessingParameterField,
    QgsProcessingParameterNumber,
    QgsProcessingParameterRasterDestination,
    QgsProcessingParameterRasterLayer,
    QgsRasterFileWriter,
    QgsRectangle,
    QgsSingleSymbolRenderer,
    QgsWkbTypes,
)
from qgis.PyQt.QtCore import QMetaType

from . import hand as calculo
from .geral import (
    AVISO_HAND,
    aplicar_estilo,
    exigir_projecao,
    hectares,
    ler_feicoes,
    medidor,
    percentual,
    so_poligonos,
)

MAX_CELULAS = 5_000_000
SEM_DADO = -9999.0
MEMORIA = "MEM" if int(gdal.VersionInfo()) >= 3110000 else "Memory"  # o nome mudou no GDAL 3.11


class Cancelado(Exception):
    pass


class CalcularHand(QgsProcessingAlgorithm):
    RELEVO, BACIA, SETORES, CAMPO = "RELEVO", "BACIA", "SETORES", "CAMPO"
    LIMIAR, CORTE, FOLGA = "LIMIAR", "CORTE", "FOLGA"
    HAND, DRENAGEM, MANCHA, TABELA = "HAND", "DRENAGEM", "MANCHA", "TABELA"

    def name(self):
        return "calcular_hand"

    def displayName(self):
        return "Calcular HAND"

    def createInstance(self):
        return CalcularHand()

    def shortHelpString(self):
        return (
            "Calcula a altura de cada ponto acima da drenagem mais próxima (HAND) e separa a área mais baixa que o "
            "corte escolhido.\n\n"
            "Relevo: raster de altitude em metros que cubra a bacia com sobra, como o ANADEM ou o Copernicus de 30 m. "
            "É usada a primeira banda.\n"
            "Setores: divisão opcional da bacia para a tabela de áreas. Onde houver sobreposição, vale só um setor.\n"
            "Limiar de drenagem: área mínima que forma um canal. Quanto menor, mais canais e maior a mancha.\n"
            "Corte: altura máxima acima da drenagem considerada suscetível.\n"
            "Folga: faixa calculada além da bacia, para a borda do recorte não afetar o resultado.\n\n"
            "No Mindu, o SIGWEB usa como principal o HAND publicado pela ANA. Esta ferramenta faz o cálculo próprio da "
            "pesquisa, usado como análise de sensibilidade, e dá uma área maior. Os números não são os mesmos do site.\n"
            f"{AVISO_HAND} O erro vertical dos relevos de 30 m pode ser tão grande quanto o corte: "
            "use para comparar áreas, não para avaliar uma casa."
        )

    def initAlgorithm(self, config=None):
        poligono = [QgsProcessing.TypeVectorPolygon]
        numero = QgsProcessingParameterNumber
        self.addParameter(QgsProcessingParameterRasterLayer(self.RELEVO, "Relevo (altitude em metros)"))
        self.addParameter(QgsProcessingParameterFeatureSource(self.BACIA, "Limite da bacia", poligono))
        self.addParameter(QgsProcessingParameterFeatureSource(self.SETORES, "Setores da bacia", poligono, optional=True))
        self.addParameter(QgsProcessingParameterField(
            self.CAMPO, "Campo com o nome do setor", parentLayerParameterName=self.SETORES, optional=True))
        self.addParameter(numero(self.LIMIAR, "Limiar de drenagem (ha)", numero.Double, 10.0, minValue=0.01))
        self.addParameter(numero(self.CORTE, "Corte de altura (m)", numero.Double, 4.0, minValue=0.0))
        self.addParameter(numero(self.FOLGA, "Folga ao redor da bacia (m)", numero.Double, 2000.0, minValue=0.0))
        self.addParameter(QgsProcessingParameterRasterDestination(self.HAND, "HAND (m)"))
        self.addParameter(QgsProcessingParameterRasterDestination(self.DRENAGEM, "Drenagem calculada"))
        self.addParameter(QgsProcessingParameterFeatureSink(self.MANCHA, "Mancha suscetível", poligono[0]))
        self.addParameter(QgsProcessingParameterFeatureSink(
            self.TABELA, "Área suscetível por setor", QgsProcessing.TypeVector))

    def processAlgorithm(self, parametros, contexto, feedback):
        relevo = self.parameterAsRasterLayer(parametros, self.RELEVO, contexto)
        fonte_bacia = self.parameterAsSource(parametros, self.BACIA, contexto)
        fonte_setores = self.parameterAsSource(parametros, self.SETORES, contexto)
        campo = self.parameterAsString(parametros, self.CAMPO, contexto)
        limiar = self.parameterAsDouble(parametros, self.LIMIAR, contexto)
        corte = self.parameterAsDouble(parametros, self.CORTE, contexto)
        folga = self.parameterAsDouble(parametros, self.FOLGA, contexto)
        if relevo is None:
            raise QgsProcessingException(self.invalidRasterError(parametros, self.RELEVO))
        if fonte_bacia is None:
            raise QgsProcessingException(self.invalidSourceError(parametros, self.BACIA))
        crs = relevo.crs()
        exigir_projecao(crs, "relevo")
        exigir_projecao(fonte_bacia.sourceCrs(), "bacia")
        if fonte_setores is not None:
            exigir_projecao(fonte_setores.sourceCrs(), "setores")

        bacia = QgsGeometry.unaryUnion([f.geometry() for f in ler_feicoes(fonte_bacia, crs, contexto)])
        if bacia.isEmpty():
            raise QgsProcessingException("A camada da bacia não tem nenhum polígono.")

        mde, validas, transf = self._ler_recorte(relevo, bacia, folga, contexto, feedback)
        forma = mde.shape
        na_bacia = self._queimar([(bacia, 1)], forma, transf) == 1
        if not (na_bacia & validas).any():
            raise QgsProcessingException("O relevo não tem altitude válida dentro da bacia.")
        sem_altitude = int((na_bacia & ~validas).sum())
        if sem_altitude:
            feedback.pushWarning(f"{sem_altitude} células da bacia estão sem altitude e ficaram fora do cálculo.")

        area = self._area_das_celulas(forma, transf, crs, contexto)
        if limiar < area.max():
            feedback.pushWarning("O limiar é menor que uma célula do relevo: toda a bacia vira drenagem.")

        def avisar(fracao):
            if feedback.isCanceled():
                raise Cancelado
            feedback.setProgress(70 * fracao)

        try:
            fluxo = calculo.direcionar(mde, validas, avisar)
        except Cancelado:
            return {}
        drenagem = calculo.area_acumulada(fluxo, area) >= limiar
        feedback.setProgress(80)
        hand = calculo.calcular_hand(fluxo, drenagem)
        if not (drenagem & na_bacia).any():
            raise QgsProcessingException(
                f"Nenhum canal se forma dentro da bacia com o limiar de {limiar:g} ha. Use um limiar menor.")
        if feedback.isCanceled():
            return {}

        sem_hand = na_bacia & validas & np.isnan(hand)
        if sem_hand.any():
            feedback.pushWarning(f"{int(sem_hand.sum())} células escoam para fora do recorte sem encontrar um canal "
                                 "e ficaram sem valor. Uma folga maior pode resolver.")
        with np.errstate(invalid="ignore"):
            suscetivel = na_bacia & (hand <= corte)

        wkt = crs.toWkt()
        saida_hand = self.parameterAsOutputLayer(parametros, self.HAND, contexto)
        saida_drenagem = self.parameterAsOutputLayer(parametros, self.DRENAGEM, contexto)
        self._gravar(saida_hand, np.where(na_bacia & ~np.isnan(hand), hand, SEM_DADO), gdal.GDT_Float32, SEM_DADO,
                     transf, wkt)
        self._gravar(saida_drenagem, drenagem & na_bacia, gdal.GDT_Byte, 0, transf, wkt)
        feedback.setProgress(85)

        self.id_mancha = id_mancha = self._gravar_mancha(parametros, contexto, suscetivel, area, transf, crs, limiar, corte)
        feedback.setProgress(95)
        id_tabela = self._gravar_tabela(parametros, contexto, fonte_setores, campo, crs, transf,
                                        na_bacia, suscetivel, na_bacia & np.isnan(hand), area, limiar, corte)
        feedback.pushInfo(f"Área suscetível: {area[suscetivel].sum():.1f} ha "
                          f"({percentual(area[suscetivel].sum(), area[na_bacia].sum())}% da bacia).")
        feedback.pushInfo(AVISO_HAND)
        return {self.HAND: saida_hand, self.DRENAGEM: saida_drenagem, self.MANCHA: id_mancha, self.TABELA: id_tabela}

    def postProcessAlgorithm(self, contexto, feedback):
        aplicar_estilo(getattr(self, "id_mancha", None), contexto, QgsSingleSymbolRenderer(
            QgsFillSymbol.createSimple({"color": "47,111,176,130", "outline_color": "#1d4a7a", "outline_width": "0.2"})))
        return {}

    # ------------------------------------------------------------------ leitura
    def _ler_recorte(self, relevo, bacia, folga, contexto, feedback):
        """Lê só a janela do relevo que cobre a bacia com a folga pedida."""
        ds = gdal.Open(relevo.source()) if relevo.providerType() == "gdal" else None
        if ds is None:
            raise QgsProcessingException("O relevo precisa ser um arquivo raster, como GeoTIFF, e não um serviço de mapa.")
        x0, dx, giro_x, y0, giro_y, dy = ds.GetGeoTransform()
        if giro_x or giro_y or dx <= 0 or dy >= 0:
            raise QgsProcessingException("O relevo está girado. Reprojete o raster antes de usar.")

        q = bacia.boundingBox()
        grade = QgsRectangle(x0, y0 + dy * ds.RasterYSize, x0 + dx * ds.RasterXSize, y0)
        if not grade.contains(q):
            raise QgsProcessingException("O relevo não cobre toda a bacia. Use um raster maior.")

        # Metros por unidade do mapa, medidos no centro da bacia (serve para graus e para metros)
        da, centro = medidor(relevo.crs(), contexto), q.center()
        por_x = da.measureLine(centro, QgsPointXY(centro.x() + dx, centro.y())) / dx
        por_y = da.measureLine(centro, QgsPointXY(centro.x(), centro.y() + dy)) / -dy
        c0 = math.floor((q.xMinimum() - folga / por_x - x0) / dx)
        c1 = math.ceil((q.xMaximum() + folga / por_x - x0) / dx)
        l0 = math.floor((q.yMaximum() + folga / por_y - y0) / dy)
        l1 = math.ceil((q.yMinimum() - folga / por_y - y0) / dy)
        if c0 < 0 or l0 < 0 or c1 > ds.RasterXSize or l1 > ds.RasterYSize:
            feedback.pushWarning("O relevo termina antes da folga pedida; o resultado perto da borda é menos confiável.")
        c0, l0, c1, l1 = max(c0, 0), max(l0, 0), min(c1, ds.RasterXSize), min(l1, ds.RasterYSize)
        colunas, linhas = c1 - c0, l1 - l0
        if colunas * linhas > MAX_CELULAS:
            raise QgsProcessingException(
                f"O recorte tem {colunas * linhas / 1e6:.1f} milhões de células; o limite é {MAX_CELULAS / 1e6:.0f}. "
                "Use uma bacia menor ou um relevo menos detalhado.")

        banda = ds.GetRasterBand(1)
        dados = banda.ReadAsArray(c0, l0, colunas, linhas)
        if dados is None:
            raise QgsProcessingException("Não foi possível ler o relevo.")
        validas = np.isfinite(dados)
        sem_dado = banda.GetNoDataValue()
        if sem_dado is not None:
            # Compara no tipo do próprio raster: -3,4e38 em 32 bits não é igual ao mesmo número em 64
            validas &= ~np.isclose(dados, sem_dado, rtol=1e-6, atol=0)
        escala, base = banda.GetScale() or 1.0, banda.GetOffset() or 0.0
        return (dados.astype("float64") * escala + base, validas,
                (x0 + c0 * dx, dx, 0.0, y0 + l0 * dy, 0.0, dy))

    @staticmethod
    def _queimar(geometrias, forma, transf):
        """Grade com o número da geometria que contém o centro de cada célula; 0 fora de todas."""
        fonte = ogr.GetDriverByName(MEMORIA).CreateDataSource("")
        # A mesma referência nos dois lados: as geometrias já estão na projeção do relevo
        srs = osr.SpatialReference()
        srs.ImportFromEPSG(3857)
        camada = fonte.CreateLayer("g", srs, ogr.wkbUnknown)
        camada.CreateField(ogr.FieldDefn("n", ogr.OFTInteger))
        for geometria, numero in geometrias:
            f = ogr.Feature(camada.GetLayerDefn())
            f.SetField("n", numero)
            f.SetGeometry(ogr.CreateGeometryFromWkb(bytes(geometria.asWkb())))
            camada.CreateFeature(f)
        grade = gdal.GetDriverByName("MEM").Create("", forma[1], forma[0], 1, gdal.GDT_Int32)
        grade.SetGeoTransform(transf)
        grade.SetProjection(srs.ExportToWkt())
        gdal.RasterizeLayer(grade, [1], camada, options=["ATTRIBUTE=n"])
        return grade.ReadAsArray()

    @staticmethod
    def _area_das_celulas(forma, transf, crs, contexto):
        """Área em hectares; muda com a latitude, por isso é medida linha a linha."""
        x0, dx, _, y0, _, dy = transf
        x = x0 + dx * (forma[1] // 2)
        da = medidor(crs, contexto)
        por_linha = [hectares(da, QgsGeometry.fromRect(QgsRectangle(x, y0 + dy * (i + 1), x + dx, y0 + dy * i)))
                     for i in range(forma[0])]
        return np.repeat(np.array(por_linha)[:, None], forma[1], axis=1)

    # ------------------------------------------------------------------ gravação
    @staticmethod
    def _gravar(caminho, dados, tipo, sem_dado, transf, wkt):
        memoria = gdal.GetDriverByName("MEM").Create("", dados.shape[1], dados.shape[0], 1, tipo)
        memoria.SetGeoTransform(transf)
        memoria.SetProjection(wkt)
        memoria.GetRasterBand(1).SetNoDataValue(sem_dado)
        memoria.GetRasterBand(1).WriteArray(dados.astype("uint8" if tipo == gdal.GDT_Byte else "float32"))
        formato = QgsRasterFileWriter.driverForExtension(os.path.splitext(caminho)[1]) or "GTiff"
        opcoes = ["COMPRESS=DEFLATE"] if formato == "GTiff" else []
        if gdal.GetDriverByName(formato).CreateCopy(caminho, memoria, options=opcoes) is None:
            raise QgsProcessingException(f"Não foi possível gravar {caminho}.")

    def _gravar_mancha(self, parametros, contexto, suscetivel, area, transf, crs, limiar, corte):
        campos = QgsFields()
        for nome, tipo in (("limiar_ha", QMetaType.Type.Double), ("corte_m", QMetaType.Type.Double),
                           ("area_ha", QMetaType.Type.Double), ("aviso", QMetaType.Type.QString)):
            campos.append(QgsField(nome, tipo))
        destino, id_destino = self.parameterAsSink(parametros, self.MANCHA, contexto, campos,
                                                   QgsWkbTypes.MultiPolygon, crs)
        if destino is None:
            raise QgsProcessingException(self.invalidSinkError(parametros, self.MANCHA))
        if suscetivel.any():
            grade = gdal.GetDriverByName("MEM").Create("", suscetivel.shape[1], suscetivel.shape[0], 1, gdal.GDT_Byte)
            grade.SetGeoTransform(transf)
            banda = grade.GetRasterBand(1)
            banda.WriteArray(suscetivel.astype("uint8"))
            fonte = ogr.GetDriverByName(MEMORIA).CreateDataSource("")
            camada = fonte.CreateLayer("m", None, ogr.wkbPolygon)
            gdal.Polygonize(banda, banda, camada, -1)
            partes = []
            for f in camada:
                parte = QgsGeometry()
                parte.fromWkb(bytes(f.GetGeometryRef().ExportToWkb()))
                partes.append(parte)
            feicao = QgsFeature(campos)
            feicao.setGeometry(so_poligonos(QgsGeometry.unaryUnion(partes)))
            feicao.setAttributes([limiar, corte, round(float(area[suscetivel].sum()), 2), AVISO_HAND])
            destino.addFeature(feicao, QgsFeatureSink.FastInsert)
        return id_destino

    def _gravar_tabela(self, parametros, contexto, fonte_setores, campo, crs, transf,
                       na_bacia, suscetivel, sem_valor, area, limiar, corte):
        campos = QgsFields()
        campos.append(QgsField("setor", QMetaType.Type.QString))
        for nome in ("limiar_ha", "corte_m", "area_ha", "suscetivel_ha", "suscetivel_pct", "sem_valor_ha"):
            campos.append(QgsField(nome, QMetaType.Type.Double))
        destino, id_destino = self.parameterAsSink(parametros, self.TABELA, contexto, campos)
        if destino is None:
            raise QgsProcessingException(self.invalidSinkError(parametros, self.TABELA))

        zonas = []
        if fonte_setores is not None:
            numeros, geometrias = {}, []
            for f in ler_feicoes(fonte_setores, crs, contexto):
                nome = str(f[campo]) if campo else f"Setor {f.id()}"
                geometrias.append((f.geometry(), numeros.setdefault(nome, len(numeros) + 1)))
            grade = np.where(na_bacia, self._queimar(geometrias, na_bacia.shape, transf), 0)
            zonas = [(nome, grade == numero) for nome, numero in numeros.items()]
        zonas.append(("Bacia inteira", na_bacia))

        for nome, mascara in zonas:
            total, dentro = float(area[mascara].sum()), float(area[mascara & suscetivel].sum())
            feicao = QgsFeature(campos)
            feicao.setAttributes([nome, limiar, corte, round(total, 2), round(dentro, 2), percentual(dentro, total),
                                  round(float(area[mascara & sem_valor].sum()), 2)])
            destino.addFeature(feicao, QgsFeatureSink.FastInsert)
        return id_destino
