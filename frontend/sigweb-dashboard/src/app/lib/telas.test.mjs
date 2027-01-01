import assert from 'node:assert/strict';
import test from 'node:test';
import { AO_LADO_DO_MAPA, LARGURA_TOTAL, TITULOS, abasDaTela, grupoDaTela } from './telas.js';

test('Deslizamento, Propostas e Vazões são abas de Modelos, ao lado do mapa', () => {
  assert.deepEqual(abasDaTela('MODELOS'), [['MODELOS', 'Exposição'], ['DESLIZAMENTO', 'Deslizamento'], ['PROPOSTAS', 'Propostas'], ['VAZOES', 'Vazões (teste)']]);
  for (const tela of ['DESLIZAMENTO', 'PROPOSTAS', 'VAZOES']) {
    assert.equal(grupoDaTela(tela), 'MODELOS');
    assert.equal(TITULOS[tela], 'Modelos');
    assert.ok(AO_LADO_DO_MAPA.has(tela));
  }
});

test('Relevo 3D é tela própria do menu lateral e cobre o mapa na largura toda', () => {
  assert.equal(grupoDaTela('RELEVO3D'), 'RELEVO3D');
  assert.equal(abasDaTela('RELEVO3D'), null);
  assert.equal(TITULOS.RELEVO3D, 'Relevo 3D');
  assert.ok(!AO_LADO_DO_MAPA.has('RELEVO3D'));
  assert.ok(LARGURA_TOTAL.has('RELEVO3D'));
});
