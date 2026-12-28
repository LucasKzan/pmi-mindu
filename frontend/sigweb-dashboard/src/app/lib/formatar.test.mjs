import test from 'node:test';
import assert from 'node:assert/strict';
import { horaDoBanco } from './formatar.js';

test('hora do banco (UTC) aparece em hora de Manaus', () => {
  assert.equal(horaDoBanco('2026-12-28 15:48:59'), '28/12/2026, 11:48');
  assert.equal(horaDoBanco('2026-12-28 02:10:00.123456'), '27/12/2026, 22:10'); // vira o dia
  assert.equal(horaDoBanco('2026-12-28 15:48:59+00:00'), '28/12/2026, 11:48');
  assert.equal(horaDoBanco('2026-12-28 15:48:59.123456+00'), '28/12/2026, 11:48');
});

test('hora do banco sem data não quebra a tela', () => {
  assert.equal(horaDoBanco(''), '');
  assert.equal(horaDoBanco(null), '');
  assert.equal(horaDoBanco('sem data'), 'sem data');
});
