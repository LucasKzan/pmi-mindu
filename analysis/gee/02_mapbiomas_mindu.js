/**
 * 02_mapbiomas_mindu.js: recorte do MapBiomas (30 m) para a sub-bacia do Mindu, 2000 a 2024.
 *
 * Como usar: colar em https://code.earthengine.google.com/, clicar em Run e, na aba Tasks, em RUN.
 * O arquivo sai no Google Drive da conta, na pasta "sigweb_mindu". Guardar em data/raw/mapbiomas_gee/.
 * São dois arquivos: a série de 2000 a 2024 e o mapa de 1985, só para comparação.
 * Uma banda por ano (a2000 ... a2024). Classe 24 = área urbanizada.
 *
 * Fonte: Projeto MapBiomas, Coleção 10 (CC BY 4.0).
 * Executado em 26/12/2026. Exige conta e projeto no Earth Engine (uso não comercial).
 */
var ANOS = ee.List.sequence(2000, 2024);
var REGIAO = ee.Geometry.BBox(-60.04, -3.12, -59.91, -2.98); // bacia com folga

var mapbiomas = ee.ImageCollection('projects/mapbiomas-public/assets/brazil/lulc/v1')
  .filter(ee.Filter.eq('collection_id', 10.0))
  .filter(ee.Filter.eq('version', 'v1'));
var colecao = mapbiomas
  .filter(ee.Filter.inList('year', ANOS))
  .sort('year')
  .select('classification');

print('Imagens encontradas (esperado: 25)', colecao.size());
print('Anos', colecao.aggregate_array('year'));

var nomes = ANOS.map(function (ano) { return ee.String('a').cat(ee.Number(ano).format('%d')); });
var pilha = colecao.toBands().rename(nomes).toByte();

Map.centerObject(REGIAO, 12);
Map.addLayer(pilha.select('a2024').eq(24).selfMask().clip(REGIAO), {palette: ['d4271e']}, 'Urbano 2024');

Export.image.toDrive({
  image: pilha,
  description: 'mapbiomas_c10_mindu_2000_2024',
  folder: 'sigweb_mindu',
  region: REGIAO,
  scale: 30,
  crs: 'EPSG:32720' // o mesmo sistema das outras análises
});

var de1985 = mapbiomas.filter(ee.Filter.eq('year', 1985));
print('Imagens de 1985 (esperado: 1)', de1985.size());

Export.image.toDrive({
  image: de1985.first().select('classification').rename('a1985').toByte(),
  description: 'mapbiomas_c10_mindu_1985',
  folder: 'sigweb_mindu',
  region: REGIAO,
  scale: 30,
  crs: 'EPSG:32720'
});
