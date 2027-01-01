/** Telas que dividem um item do menu aparecem como abas do mesmo painel */
const ABAS = {
  MODELOS: [['MODELOS', 'Exposição'], ['DESLIZAMENTO', 'Deslizamento'], ['PROPOSTAS', 'Propostas'], ['VAZOES', 'Vazões (teste)']],
  GERAL: [['GERAL', 'Laudos'], ['GRAFICOS', 'Gráficos']],
  FONTES: [['FONTES', 'Fontes'], ['PROGNOSIS', 'Diagnóstico e previsão']],
};

export const abasDaTela = (tela) => Object.values(ABAS).find((abas) => abas.some(([id]) => id === tela)) ?? null;
export const grupoDaTela = (tela) => abasDaTela(tela)?.[0][0] ?? tela;

export const TITULOS = {
  SIMULADOR: 'Simulador',
  PROGNOSIS: 'Diagnóstico e previsão',
  GRAFICOS: 'Setores de risco',
  GERAL: 'Setores de risco',
  MODELOS: 'Modelos',
  DESLIZAMENTO: 'Modelos',
  PROPOSTAS: 'Modelos',
  RELEVO3D: 'Relevo 3D',
  VAZOES: 'Modelos',
  DATAHUB: 'Extração e Download de Dados',
  CIDADAO: 'Registro de Ocorrência',
  TELEGRAM: 'Canal de Alertas no Telegram',
  FONTES: 'Fontes de Dados e Monitoramento',
};

// Ficam no lugar da coluna da direita, com o mapa visível; as demais cobrem o mapa
export const AO_LADO_DO_MAPA = new Set(['SIMULADOR', 'GERAL', 'MODELOS', 'DESLIZAMENTO', 'PROPOSTAS', 'VAZOES', 'FONTES']);

// Cobrem o mapa e usam a largura toda, sem a coluna de leitura
export const LARGURA_TOTAL = new Set(['RELEVO3D']);
