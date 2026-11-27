/**
 * =============================================================================
 * 01_classificacao_rf_mindu.js — Protocolo Google Earth Engine (Seção 5.5)
 * =============================================================================
 * Classificação multitemporal de Uso e Cobertura do Solo da Sub-Bacia do Mindu
 * utilizando ee.Classifier.smileRandomForest com separação espacial de amostras.
 *
 * Diretrizes atendidas (Seção 5.5, Etapas 3 a 6):
 *  - Produtos de reflectância de superfície (Landsat SR / Sentinel-2 SR)
 *    em condições sazonais comparáveis, com máscara de nuvens e sombras.
 *  - 4 classes padronizadas (preservando "area_construida" sem equiparar
 *    automaticamente à impermeabilização integral):
 *      0: area_construida
 *      1: vegetacao
 *      2: solo_exposto
 *      3: agua
 *  - Hiperparâmetros registrados:
 *      numberOfTrees: 200 | variablesPerSplit: null (sqrt) |
 *      minLeafPopulation: 1 | bagFraction: 0.5 | seed: 42
 *  - Separação espacial estrita entre blocos de treino e validação
 *    (evitando vazamento de pixels vizinhos).
 *  - Exportação de matriz de confusão, acurácia global, omissão e comissão
 *    por classe, áreas em hectares por setor (Alto, Médio e Baixo Curso) e
 *    matriz de transição temporal.
 */

// -----------------------------------------------------------------------------
// 1. PARÂMETROS DOCUMENTADOS DO PROTOCOLO
// -----------------------------------------------------------------------------
var CONFIG = {
  seed: 42,
  numberOfTrees: 200,
  variablesPerSplit: null, // padrão sqrt(n_bandas)
  minLeafPopulation: 1,
  bagFraction: 0.5,
  escalaM: 30,             // suporte espacial harmonizado (30m Landsat / reamostragem)
  crsSaida: 'EPSG:31980',  // SIRGAS 2000 / UTM zone 21S
  janelaSazonalInicio: '-06-01', // período menos chuvoso em Manaus
  janelaSazonalFim: '-10-31',
  classes: {
    0: 'area_construida',
    1: 'vegetacao',
    2: 'solo_exposto',
    3: 'agua'
  }
};

// Substituir pelos assets oficiais carregados no GEE:
// var bacia = ee.FeatureCollection('users/SEU_USUARIO/bacia_mindu_oficial');
// var cursos = ee.FeatureCollection('users/SEU_USUARIO/cursos_mindu');
// var amostrasPoligonos = ee.FeatureCollection('users/SEU_USUARIO/amostras_mindu_blocos');
// Nota: cada polígono em amostrasPoligonos deve conter os campos:
//   - 'classe' (0, 1, 2 ou 3)
//   - 'grupo_espacial' ('TREINO' ou 'VALIDACAO', blocos espacialmente disjuntos)

// -----------------------------------------------------------------------------
// 2. MÁSCARA DE NUVENS E SOMBRAS (LANDSAT 8/9 COLLECTION 2 LEVEL 2 SR)
// -----------------------------------------------------------------------------
function mascaraNuvensLandsatL2(img) {
  var qa = img.select('QA_PIXEL');
  var dilatedCloud = 1 << 1;
  var cirrus = 1 << 2;
  var cloud = 1 << 3;
  var cloudShadow = 1 << 4;
  var mask = qa.bitwiseAnd(dilatedCloud).eq(0)
    .and(qa.bitwiseAnd(cirrus).eq(0))
    .and(qa.bitwiseAnd(cloud).eq(0))
    .and(qa.bitwiseAnd(cloudShadow).eq(0));

  var optical = img.select('SR_B.*').multiply(0.0000275).add(-0.2);
  return img.addBands(optical, null, true)
    .updateMask(mask)
    .select(['SR_B2', 'SR_B3', 'SR_B4', 'SR_B5', 'SR_B6', 'SR_B7'],
            ['BLUE', 'GREEN', 'RED', 'NIR', 'SWIR1', 'SWIR2']);
}

// Índices espectrais documentados por produto e resolução
function adicionarIndices(img) {
  var ndvi = img.normalizedDifference(['NIR', 'RED']).rename('NDVI');
  var ndbi = img.normalizedDifference(['SWIR1', 'NIR']).rename('NDBI');
  var mndwi = img.normalizedDifference(['GREEN', 'SWIR1']).rename('MNDWI');
  return img.addBands([ndvi, ndbi, mndwi]);
}

var BANDAS_MODELO = ['BLUE', 'GREEN', 'RED', 'NIR', 'SWIR1', 'SWIR2', 'NDVI', 'NDBI', 'MNDWI'];

// -----------------------------------------------------------------------------
// 3. COMPOSIÇÃO, TREINO RANDOM FOREST E AVALIAÇÃO ESPACIALMENTE SEPARADA
// -----------------------------------------------------------------------------
function executarData(ano, bacia, cursos, amostrasPoligonos) {
  var inicio = ano + CONFIG.janelaSazonalInicio;
  var fim = ano + CONFIG.janelaSazonalFim;

  var colecao = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
    .merge(ee.ImageCollection('LANDSAT/LC09/C02/T1_L2'))
    .filterBounds(bacia)
    .filterDate(inicio, fim)
    .filter(ee.Filter.lt('CLOUD_COVER', 35))
    .map(mascaraNuvensLandsatL2)
    .map(adicionarIndices);

  var composicao = colecao.median().clip(bacia);

  // Separação espacial estrita por blocos pré-definidos (sem mistura de pixels vizinhos)
  var polTreino = amostrasPoligonos.filter(ee.Filter.eq('grupo_espacial', 'TREINO'));
  var polValidacao = amostrasPoligonos.filter(ee.Filter.eq('grupo_espacial', 'VALIDACAO'));

  var amostrasTreino = composicao.select(BANDAS_MODELO).sampleRegions({
    collection: polTreino,
    properties: ['classe'],
    scale: CONFIG.escalaM,
    tileScale: 4
  });

  var amostrasValidacao = composicao.select(BANDAS_MODELO).sampleRegions({
    collection: polValidacao,
    properties: ['classe'],
    scale: CONFIG.escalaM,
    tileScale: 4
  });

  // Classificador smileRandomForest com parâmetros explícitos (Seção 5.5, Etapa 5)
  var classificador = ee.Classifier.smileRandomForest({
    numberOfTrees: CONFIG.numberOfTrees,
    variablesPerSplit: CONFIG.variablesPerSplit,
    minLeafPopulation: CONFIG.minLeafPopulation,
    bagFraction: CONFIG.bagFraction,
    seed: CONFIG.seed
  }).train({
    features: amostrasTreino,
    classProperty: 'classe',
    inputProperties: BANDAS_MODELO
  });

  var classificada = composicao.select(BANDAS_MODELO).classify(classificador).rename('classe');

  // Avaliação independente (Seção 5.5, Etapa 6): Matriz de confusão, acurácia, omissão e comissão
  var validado = amostrasValidacao.classify(classificador);
  var matrizConfusao = validado.errorMatrix('classe', 'classification');

  print('=== AVALIAÇÃO ANO ' + ano + ' ===');
  print('Matriz de Confusão:', matrizConfusao);
  print('Acurácia Global:', matrizConfusao.accuracy());
  print('Acurácia do Produtor (1 - Omissão):', matrizConfusao.producersAccuracy());
  print('Acurácia do Usuário (1 - Comissão):', matrizConfusao.consumersAccuracy());

  // Cálculo de área em hectares por classe e por setor (Alto, Médio, Baixo Curso)
  var areaHaImg = ee.Image.pixelArea().divide(10000).addBands(classificada);
  var areasPorSetor = cursos.map(function(setor) {
    var stats = areaHaImg.reduceRegion({
      reducer: ee.Reducer.sum().group({ groupField: 1, groupName: 'classe' }),
      geometry: setor.geometry(),
      scale: CONFIG.escalaM,
      maxPixels: 1e9
    });
    return setor.set('ano', ano).set('areas_ha_por_classe', stats.get('groups'));
  });

  return {
    imagem: classificada,
    matrizConfusao: matrizConfusao,
    areasPorSetor: areasPorSetor
  };
}

print('Protocolo GEE Random Forest PMI-Mindu carregado. Configure os assets da bacia, cursos e amostras em blocos espaciais para executar.');

// =========================================================================
// EXPORTAÇÃO DA CENA USGS LANDSAT RECORTADA PARA A BACIA DO MINDU (GeoTIFF)
// =========================================================================
function exportarCenaUsgsMindu(ano, baciaGeom) {
  var composicao = prepararComposicaoAnual(ano, baciaGeom);
  Export.image.toDrive({
    image: composicao.select(['SR_B4', 'SR_B3', 'SR_B2', 'NDVI', 'NDBI', 'NDWI']).toFloat(),
    description: 'USGS_Landsat_Mindu_' + ano,
    folder: 'PMI_Mindu_USGS',
    fileNamePrefix: 'usgs_landsat_mindu_' + ano,
    region: baciaGeom,
    scale: CONFIG.escalaM,
    crs: 'EPSG:31980',
    maxPixels: 1e9
  });
}
