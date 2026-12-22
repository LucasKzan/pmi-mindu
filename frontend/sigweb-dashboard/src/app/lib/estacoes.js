// Falta a coordenada oficial dos pluviômetros: cada um fica em um ponto do seu bairro, dentro da bacia.
// A estação "Igarapé do Mindu" (8747) não indica bairro e por isso não vai ao mapa.
const POSICAO_APROXIMADA = {
  9708: [-3.0529, -59.9893], // Flores
  9711: [-3.0281, -59.9268], // Jorge Teixeira
  9710: [-3.0274, -59.9474], // Cidade de Deus
  9713: [-3.0822, -60.0081], // Bairro da União, no Parque 10
};

export const estacoesNoMapa = (estacoes) =>
  (estacoes ?? [])
    .filter((e) => POSICAO_APROXIMADA[e.id])
    .map((e) => ({ id: e.id, nome: e.nome, mm: e.acumulado_mm['24'], lat: POSICAO_APROXIMADA[e.id][0], lng: POSICAO_APROXIMADA[e.id][1] }));
