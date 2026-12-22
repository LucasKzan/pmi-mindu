// Dado ausente aparece como ausente, nunca como um valor padrão
export const comUnidade = (v, unidade) => (v === null || v === undefined ? 'indisponível' : `${v}${unidade}`);
export const numeroBR = (v) => (v === null || v === undefined ? '—' : v.toLocaleString('pt-BR'));

/** O arquivo do modelo HAND declara quando os valores são de teste */
export const handSimulado = (situacao) => /simulad/i.test(situacao?.modelo_hand?.natureza_dados || '');
