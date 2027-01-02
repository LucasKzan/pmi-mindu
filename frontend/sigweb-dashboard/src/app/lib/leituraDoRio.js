const CHAVE = 'sigweb:ultima-leitura-rio-negro';
const VALIDADE_MS = 7 * 24 * 3600 * 1000;

/** A leitura mais nova entre as conhecidas; ignora as inválidas e as com mais de 7 dias */
export function maisRecente(leituras, agora = Date.now()) {
  return leituras
    .filter((l) => Number.isFinite(l?.cota_m) && agora - Date.parse(l.data_leitura) <= VALIDADE_MS)
    .sort((a, b) => Date.parse(b.data_leitura) - Date.parse(a.data_leitura))[0] ?? null;
}

/**
 * Guarda a leitura da ANA neste navegador, pois o servidor esquece a dele ao reiniciar.
 * Devolve a última conhecida, que serve só para informar: não entra em cálculo nem em alerta.
 */
export function lembrarLeituraDoRio(ana) {
  const atual = ana?.online ? { cota_m: ana.cota_rio_negro_m, data_leitura: ana.data_leitura } : ana?.ultima_conhecida;
  try {
    const ultima = maisRecente([atual, JSON.parse(localStorage.getItem(CHAVE))]);
    if (ultima) localStorage.setItem(CHAVE, JSON.stringify(ultima));
    return ultima;
  } catch {
    return maisRecente([atual]); // navegador sem armazenamento
  }
}
