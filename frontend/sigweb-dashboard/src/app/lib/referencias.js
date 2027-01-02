/**
 * Referências científicas, publicações autorais e bases normativas que fundamentam o SIGWEB Mindu.
 * Para incluir novas obras ou atualizar links/DOIs, basta acrescentar um item na seção correspondente.
 */

export const PUBLICACOES_AUTORA = [
  {
    id: 'amaral-wachholz-2026',
    selo: 'Artigo Premiado · 3º lugar — TCE-AM / MPC-AM',
    citacao:
      'AMARAL, Adrielly Fernanda de Souza; WACHHOLZ, Flavio. Geotecnologias no controle externo ambiental com aplicação piloto na sub-bacia do Mindu. Revista de Artigos Científicos do Tribunal de Contas e do Ministério Público de Contas do Estado do Amazonas — Edição Especial Dossiê Amazônia, v. 1, n. 2, 2026.',
    premiacao:
      'III Concurso de Artigos Científicos TCE-AM / MPC-AM — Categoria Auditoria Ambiental e Governança Climática (Dossiê Amazônia).',
    contribuicao:
      'Fundamenta o Índice de Vulnerabilidade Ambiental (IVA) por microbacia exibido em Modelos → Propostas, integrando déficit de cobertura vegetal, proximidade à rede de drenagem e declividade do terreno no apoio ao diagnóstico ambiental e ao controle externo na sub-bacia do Igarapé do Mindu.',
    url: 'https://www.tce.am.gov.br',
    rotuloLink: 'Portal oficial do TCE-AM',
  },
];

export const REFERENCIAS_METODO = [
  {
    id: 'renno-2008',
    citacao:
      'RENNÓ, C. D. et al. HAND, a new terrain descriptor using SRTM-DEM: Mapping terra-firme rainforest environments in Amazonia. Remote Sensing of Environment, v. 112, n. 9, p. 3469–3481, 2008.',
    aplicacao: 'Definição conceitual do descritor topográfico HAND.',
    url: 'https://doi.org/10.1016/j.rse.2008.03.018',
    rotuloLink: 'DOI',
  },
  {
    id: 'nobre-2011',
    citacao:
      'NOBRE, A. D. et al. Height Above the Nearest Drainage – a hydrologically relevant new terrain model. Journal of Hydrology, v. 404, n. 1–2, p. 13–29, 2011.',
    aplicacao: 'Base metodológica do modelo HAND aplicado à análise de suscetibilidade.',
    url: 'https://doi.org/10.1016/j.jhydrol.2011.03.051',
    rotuloLink: 'DOI',
  },
  {
    id: 'nobre-2016',
    citacao:
      'NOBRE, A. D. et al. HAND contour: a new proxy predictor of inundation extent. Hydrological Processes, v. 30, n. 2, p. 320–333, 2016.',
    aplicacao: 'Uso de contornos HAND como estimador preliminar da extensão de inundação.',
    url: 'https://doi.org/10.1002/hyp.10581',
    rotuloLink: 'DOI',
  },
  {
    id: 'laipelt-2024',
    citacao:
      'LAIPELT, L.; ANDRADE, B. C. de; COLLISCHONN, W.; TEIXEIRA, A. de A.; PAIVA, R. C. D. de; RUHOFF, A. ANADEM: A Digital Terrain Model for South America. Remote Sensing, v. 16, n. 13, art. 2321, 2024.',
    aplicacao: 'Modelo digital de terreno (30 m) adotado no HAND, Relevo 3D e encostas.',
    url: 'https://doi.org/10.3390/rs16132321',
    rotuloLink: 'DOI',
  },
  {
    id: 'wang-liu-2006',
    citacao:
      'WANG, L.; LIU, H. An efficient method for identifying and filling surface depressions in digital elevation models for hydrologic analysis and modelling. International Journal of Geographical Information Science, v. 20, n. 2, p. 193–213, 2006.',
    aplicacao: 'Algoritmo de preenchimento de depressões para extração de fluxo D8.',
    url: 'https://doi.org/10.1080/13658810500433453',
    rotuloLink: 'DOI',
  },
  {
    id: 'sartori-2005',
    citacao:
      'SARTORI, A.; LOMBARDI NETO, F.; GENOVEZ, A. M. Classificação hidrológica de solos brasileiros para a estimativa da chuva excedente com o método do Serviço de Conservação do Solo dos Estados Unidos — Parte 1. Revista Brasileira de Recursos Hídricos (RBRH), v. 10, n. 4, p. 5–18, 2005.',
    aplicacao: 'Enquadramento hidrológico dos solos no teste experimental HEC-HMS.',
  },
  {
    id: 'nrcs-1986',
    citacao:
      'NATURAL RESOURCES CONSERVATION SERVICE (NRCS/USDA). Urban Hydrology for Small Watersheds — Technical Release 55 (TR-55). Washington, D.C., 1986.',
    aplicacao: 'Tabela de referência de Curve Number (CN) para simulação chuva-vazão.',
    url: 'https://www.hydrocad.net/pdf/TR-55%20Manual.pdf',
    rotuloLink: 'Manual TR-55',
  },
];

export const ESTUDOS_MINDU = [
  {
    id: 'queiroz-2020',
    citacao:
      'QUEIROZ, M. S. de; BATISTA, S. P. M.; ALVES, N. de S. Análise hidrológica do igarapé do Mindu, Manaus, Amazonas, Brasil. Revista da Casa da Geografia de Sobral, v. 22, n. 3, p. 57–71, 2020.',
    aplicacao: 'Parâmetros morfométricos, tempo de concentração e medições em campo no Mindu.',
    url: 'https://doi.org/10.35701/rcgs.v22n3.704',
    rotuloLink: 'DOI',
  },
  {
    id: 'malinconico-2026',
    citacao:
      'MALINCONICO, C. H. da S. Avaliação dos efeitos da urbanização sobre a resposta hidrológica [...] na bacia do rio Tejipió, Recife-PE. Dissertação (Mestrado em Engenharia Civil), Universidade Federal de Pernambuco (UFPE), 2026.',
    aplicacao: 'Referência de tempos de retorno e parâmetros na modelagem HEC-HMS experimental.',
    url: 'https://attena.ufpe.br/handle/123456789/72130',
    rotuloLink: 'Repositório UFPE',
  },
  {
    id: 'manaus-2025',
    citacao:
      'PREFEITURA DE MANAUS. Plano Municipal de Saneamento Básico — Diagnóstico e Prognóstico da Drenagem Urbana. Manaus, 2025.',
    aplicacao: 'Contextualização institucional da drenagem urbana e da sub-bacia do Mindu.',
    url: 'https://planodesaneamento.manaus.am.gov.br/wp-content/uploads/2025/12/Diagnostico-e-Prognostico-Drenagem-Urbana.pdf',
    rotuloLink: 'Documento PDF',
  },
  {
    id: 'viva-mindu-2024',
    citacao:
      'FRATEC ENGENHARIA et al. Projeto Viva Mindu: Estudo Técnico (compilando SEMMAS, 2019; Souza et al., 2020; Vidal, 2022; Vilhena/UFAM, 2023). Manaus, 2024.',
    aplicacao: 'Séries multitemporais de cobertura vegetal e indicadores de saneamento básico.',
  },
];

export const BASES_E_NORMAS = [
  {
    id: 'ana-2025',
    citacao:
      'AGÊNCIA NACIONAL DE ÁGUAS E SANEAMENTO BÁSICO (ANA). ANADEM v1.0, produto HAND derivado, Nota Técnica nº 3/2025/CCOGI/SHE e Estação Fluviométrica 14990000 (Porto de Manaus).',
    url: 'https://metadados.snirh.gov.br/geonetwork/srv/api/records/93664c15-1ff8-4e87-bbed-2bb69d321309',
    rotuloLink: 'Catálogo ANA',
  },
  {
    id: 'sgb-cprm',
    citacao:
      'SERVIÇO GEOLÓGICO DO BRASIL (SGB/CPRM). Cartografia de Risco Geológico: Atualização de Mapeamento, Manaus-AM (2025); Equação IDF de Manaus (2015); Cotas de Referência para Alerta Hidrológico (2021) e Mancha da Cheia de 2021.',
    url: 'https://rigeo.sgb.gov.br/handle/doc/25628',
    rotuloLink: 'RIGEO / SGB',
  },
  {
    id: 'ibge-2022',
    citacao:
      'INSTITUTO BRASILEIRO DE GEOGRAFIA E ESTATÍSTICA (IBGE). Censo Demográfico 2022 (malha de setores, bairros e CNEFE) e Banco de Dados e Informações Ambientais (BDIA — Pedologia 1:250.000).',
  },
  {
    id: 'mapbiomas-copernicus',
    citacao:
      'PROJETO MAPBIOMAS. Coleção 10 (1985–2024) e mapa de cobertura e uso da terra de 2025 (30 m). ESA / COPERNICUS. Imagens Sentinel-2 L2A (10 m) para cálculo exploratório de NDVI.',
  },
  {
    id: 'iso-ogc',
    citacao:
      'ISO 19115-1:2014 (Metadados geográficos); ISO 19157-1:2023 (Qualidade de dados geográficos); especificações OGC WMS 1.3.0 / WFS / OGC API – Features.',
  },
];
