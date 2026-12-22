export const SEM_FILTRO = { curso: 'TODOS', grau: 'TODOS', tipologia: 'TODOS', bairro: 'TODOS' };

const CAMPOS = { curso: 'codigo_curso', grau: 'grau_risco', tipologia: 'tipologia_principal', bairro: 'bairro' };
const igual = (a, b) => a?.toLowerCase() === b.toLowerCase();

export const temFiltro = (filtros) => Object.values(filtros).some((v) => v !== 'TODOS');

/** Setores que passam pelos quatro filtros: valem para o mapa, os números do topo e o boletim */
export const filtrarSetores = (setores, filtros) =>
  (setores ?? []).filter((s) => Object.entries(CAMPOS).every(([filtro, campo]) => filtros[filtro] === 'TODOS' || igual(s[campo], filtros[filtro])));

/** Busca por texto: vale só para a lista de laudos */
export const buscarLaudos = (setores, texto) => {
  const q = texto.trim().toLowerCase();
  return q ? setores.filter((s) => [s.local, s.bairro, s.cod_setor, s.descricao].some((t) => t?.toLowerCase().includes(q))) : setores;
};

/** Quantos setores a opção mostraria, mantidos os outros filtros */
export const contarOpcao = (setores, filtros, filtro, valor) =>
  setores ? filtrarSetores(setores, { ...filtros, [filtro]: valor }).length : '–';
