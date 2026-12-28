// Dado ausente aparece como ausente, nunca como um valor padrão
export const comUnidade = (v, unidade) => (v === null || v === undefined ? 'indisponível' : `${v.toLocaleString('pt-BR', { maximumFractionDigits: 2 })}${unidade}`);
export const numeroBR = (v) => (v === null || v === undefined ? '—' : v.toLocaleString('pt-BR'));

/** Concordância simples de singular e plural para contagens exibidas na interface */
export const plural = (n, singular, pluralForma) =>
  n == null ? '—' : `${numeroBR(Number(n))} ${Number(n) === 1 ? singular : pluralForma}`;

/** Normaliza texto para busca sem diferenciar acentos ou maiúsculas */
export const normalizarBusca = (texto) =>
  String(texto || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .trim();

const PREPOSICOES_BAIRRO = new Set(['de', 'da', 'do', 'das', 'dos', 'e']);

/** Formata nomes de bairros em português correto ("Cidade de Deus", "Parque 10 de Novembro") */
export const formatarNomeBairro = (nome) => {
  if (!nome) return '';
  return String(nome)
    .trim()
    .toLowerCase()
    .split(/\s+/)
    .map((palavra, idx) => {
      if (idx > 0 && PREPOSICOES_BAIRRO.has(palavra)) return palavra;
      return palavra.charAt(0).toUpperCase() + palavra.slice(1);
    })
    .join(' ');
};

/** Limpa espaços e pontuação inconsistentes vindos dos laudos brutos do SGB */
export const limparTextoSgb = (texto) => {
  if (!texto) return '';
  return String(texto)
    .replace(/\s+([.,;:])/g, '$1')
    .replace(/([.,;])([A-Za-zÀ-ÿ])/g, '$1 $2')
    .replace(/([a-zà-ÿ])([A-ZÀ-Ý])/g, '$1 $2')
    .replace(/\s{2,}/g, ' ')
    .trim();
};

/** O arquivo do modelo HAND declara quando os valores são de teste */
export const handSimulado = (situacao) => /simulad/i.test(situacao?.modelo_hand?.natureza_dados || '');

/** "2026-12-21T22:10-04:00" -> "21/12 22:10", sempre em hora de Manaus */
export const horaDaLeitura = (iso) =>
  iso
    ? new Date(iso).toLocaleString('pt-BR', {
        timeZone: 'America/Manaus',
        day: '2-digit',
        month: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
      }).replace(',', '')
    : 'sem leitura';

const emManaus = (data, partes) => new Date(data).toLocaleString('pt-BR', { timeZone: 'America/Manaus', ...partes });

/** O banco grava em UTC, sem dizer o fuso: "2026-12-28 15:48:59" -> "28/12/2026, 11:48" */
export const horaDoBanco = (data) => {
  const iso = String(data ?? '').replace(' ', 'T');
  const d = new Date(/(Z|[+-]\d{2}(:?\d{2})?)$/.test(iso.slice(19)) ? iso.replace(/([+-]\d{2})$/, '$1:00') : `${iso}Z`);
  return Number.isNaN(d.getTime()) ? String(data ?? '') : emManaus(d, { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' });
};

/** "22h10" */
export const horaCurta = (data) => emManaus(data, { hour: '2-digit', minute: '2-digit' }).replace(':', 'h');

/** "22/12, 9h" */
export const diaEHora = (data) =>
  `${emManaus(data, { day: '2-digit', month: '2-digit' })}, ${horaCurta(data).replace(/^0/, '').replace(/h00$/, 'h')}`;
