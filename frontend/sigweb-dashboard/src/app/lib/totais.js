// Contagens tiradas dos dados carregados, para não repetir números no código
export const contarPor = (setores, campo, valor) =>
  setores ? setores.filter((s) => s[campo]?.toLowerCase() === valor.toLowerCase()).length : '—';
