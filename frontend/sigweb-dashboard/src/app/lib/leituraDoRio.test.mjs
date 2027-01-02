import assert from 'node:assert/strict';
import test from 'node:test';
import { lembrarLeituraDoRio, maisRecente } from './leituraDoRio.js';

const agora = Date.parse('2027-01-02T12:00-04:00');
const ontem = { cota_m: 19.3, data_leitura: '2027-01-01T20:45-04:00' };
const hoje = { cota_m: 19.4, data_leitura: '2027-01-02T09:00-04:00' };

test('escolhe a leitura mais nova e ignora as inválidas', () => {
  assert.deepEqual(maisRecente([ontem, null, hoje, { cota_m: null, data_leitura: hoje.data_leitura }, { cota_m: 20 }], agora), hoje);
});

test('não mostra leitura com mais de 7 dias', () => {
  assert.equal(maisRecente([{ cota_m: 19, data_leitura: '2026-12-20T09:00-04:00' }], agora), null);
});

test('com a ANA fora do ar, lembra a leitura guardada no navegador', () => {
  const memoria = new Map();
  globalThis.localStorage = { getItem: (c) => memoria.get(c) ?? null, setItem: (c, v) => memoria.set(c, v) };
  const data_leitura = new Date().toISOString();
  lembrarLeituraDoRio({ online: true, cota_rio_negro_m: 19.3, data_leitura });
  assert.deepEqual(lembrarLeituraDoRio({ online: false, cota_rio_negro_m: null, ultima_conhecida: null }), { cota_m: 19.3, data_leitura });
});
