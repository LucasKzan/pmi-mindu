import assert from 'node:assert/strict';
import test from 'node:test';
import { AO_LADO_DO_MAPA, TITULOS, abasDaTela, grupoDaTela } from './telas.js';

test('Propostas é aba de Modelos, ao lado do mapa', () => {
  assert.equal(grupoDaTela('PROPOSTAS'), 'MODELOS');
  assert.deepEqual(abasDaTela('MODELOS'), [['MODELOS', 'Exposição'], ['PROPOSTAS', 'Propostas']]);
  assert.equal(TITULOS.PROPOSTAS, 'Modelos');
  assert.ok(AO_LADO_DO_MAPA.has('PROPOSTAS'));
});
