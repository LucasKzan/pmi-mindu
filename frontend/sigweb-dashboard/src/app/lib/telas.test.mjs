import assert from 'node:assert/strict';
import test from 'node:test';
import { AO_LADO_DO_MAPA, TITULOS, abasDaTela, grupoDaTela } from './telas.js';

test('Deslizamento e Propostas são abas de Modelos, ao lado do mapa', () => {
  assert.deepEqual(abasDaTela('MODELOS'), [['MODELOS', 'Exposição'], ['DESLIZAMENTO', 'Deslizamento'], ['PROPOSTAS', 'Propostas']]);
  for (const tela of ['DESLIZAMENTO', 'PROPOSTAS']) {
    assert.equal(grupoDaTela(tela), 'MODELOS');
    assert.equal(TITULOS[tela], 'Modelos');
    assert.ok(AO_LADO_DO_MAPA.has(tela));
  }
});
