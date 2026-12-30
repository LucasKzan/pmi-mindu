#!/usr/bin/env python3
"""HEC-HMS em teste: confere o resultado gravado por analysis/22_hec_hms_teste.py."""

import json
import os
import unittest

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def ler(*partes):
    with open(os.path.join(RAIZ, *partes), encoding="utf-8") as f:
        return json.load(f)


class TestHecHms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = ler("data", "products", "hec_hms_teste.json")

    def test_diz_que_e_teste_sem_calibracao(self):
        self.assertIn("TESTE, sem calibração", self.d["situacao"])

    def test_programa_e_conta_independente_concordam(self):
        self.assertLess(self.d["conferencia_python_diferenca_max_pct"], 3)

    def test_todas_as_combinacoes_rodaram(self):
        self.assertEqual(len(self.d["rodadas"]), 48)

    def test_chuva_mais_rara_e_solo_que_infiltra_menos_dao_mais_vazao(self):
        pico = {(r["grupo_de_solo"], r["tempo_de_concentracao_h"], r["duracao_h"], r["tempo_de_retorno_anos"]): r["pico_m3s"]["J_saida"] for r in self.d["rodadas"]}
        for (g, tc, d, tr), q in pico.items():
            self.assertGreater(q, 0)
            if tr > 10:
                self.assertGreater(q, pico[(g, tc, d, {25: 10, 50: 25, 100: 50}[tr])])
            if g == "B":
                self.assertGreater(q, pico[("A", tc, d, tr)])

    def test_chuva_confere_com_a_tabela_do_sgb(self):
        # Tabela 01 do relatório IDF de Manaus (2015), duração de 6 h, em mm/h
        tabela = {10: 21.8, 25: 25.0, 50: 27.4, 100: 29.8}
        for r in self.d["rodadas"]:
            if r["duracao_h"] == 6:
                self.assertAlmostEqual(r["chuva_mm"], 6 * tabela[r["tempo_de_retorno_anos"]], delta=1.5)

    def test_sub_bacias_somam_a_area_que_chega_a_saida(self):
        area = sum(s["area_km2"] for s in self.d["sub_bacias"].values())
        self.assertAlmostEqual(area, 64.84 * 0.979, delta=0.5)

    def test_site_mostra_o_mesmo_resultado(self):
        self.assertEqual(self.d, ler("frontend", "sigweb-dashboard", "public", "data", "hec_hms_teste.json"))


if __name__ == "__main__":
    unittest.main()
