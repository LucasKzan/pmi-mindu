import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { SEM_FILTRO, buscarLaudos, contarOpcao, filtrarSetores, temFiltro } from './filtros.js';
import { formatarNomeBairro, limparTextoSgb, normalizarBusca, plural } from './formatar.js';

const { setores_risco: setores } = JSON.parse(readFileSync(new URL('../../../public/data/dashboard_analytics.json', import.meta.url)));

test('sem filtro, entram todos os setores', () => {
  assert.equal(filtrarSetores(setores, SEM_FILTRO).length, 79);
  assert.equal(temFiltro(SEM_FILTRO), false);
});

test('buscar um laudo não muda os setores filtrados', () => {
  const filtrados = filtrarSetores(setores, SEM_FILTRO);
  assert.equal(buscarLaudos(filtrados, 'texto que não existe').length, 0);
  assert.equal(filtrados.length, 79);
});

test('a busca acha por local, sem diferenciar maiúsculas nem espaços nas pontas', () => {
  assert.equal(buscarLaudos(setores, '  VASCO DE ATAIDE ').length, 2);
  assert.equal(buscarLaudos(setores, '   ').length, 79);
});

test('o número de cada opção é o que ela mostraria com os outros filtros ligados', () => {
  const filtros = { ...SEM_FILTRO, curso: 'alto_curso', grau: 'Alto' };
  for (const grau of ['Alto', 'Muito alto']) {
    assert.equal(contarOpcao(setores, filtros, 'grau', grau), filtrarSetores(setores, { ...filtros, grau }).length);
  }
  assert.equal(contarOpcao(setores, filtros, 'grau', 'TODOS'), 31);
  assert.equal(contarOpcao(null, filtros, 'grau', 'Alto'), '–');
});

test('limparTextoSgb e plural corrigem textos crus dos laudos', () => {
  assert.equal(limparTextoSgb('Rua Seis . JorgeTeixeira'), 'Rua Seis. Jorge Teixeira');
  assert.equal(plural(1, 'edificação', 'edificações'), '1 edificação');
  assert.equal(plural(2, 'edificação', 'edificações'), '2 edificações');
});

test('formatarNomeBairro e normalizarBusca respeitam português e ignoram acentos', () => {
  assert.equal(formatarNomeBairro('CIDADE DE DEUS'), 'Cidade de Deus');
  assert.equal(formatarNomeBairro('PARQUE 10 DE NOVEMBRO'), 'Parque 10 de Novembro');
  assert.equal(formatarNomeBairro('NOSSA SENHORA DAS GRAÇAS'), 'Nossa Senhora das Graças');
  assert.equal(normalizarBusca('São José Operário'), 'sao jose operario');
  assert.equal(normalizarBusca('  sao jose '), 'sao jose');
});
