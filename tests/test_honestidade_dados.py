#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nenhum número sem fonte chega à tela, e o que é simulado vai identificado."""

import io
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), "backend", "api"))

from test_autenticacao_adm import BaseAPI, chamar, main

SEM_FONTE = ("sobreelevacao", "cota_efetiva", "domicilios_projetados", "leptospirose", "fracao_bacia")
SEM_REDE = {
    "buscar_telemetria_ana_manaus": {"cota_rio_negro_m": 20.0, "fonte_cota": "teste"},
    "buscar_meteorologia_tempo_real_manaus": {"chuva_momento_mm_h": 0.0, "previsao_24h_mm": 5.0},
    "buscar_chuva_cemaden": {"max_1h_mm": 0.0, "max_24h_mm": 0.0},
    "buscar_qualidade_ar_queimadas_manaus": {},
    "buscar_focos_queimadas_nasa": [],
}


class TestDiagnostico(BaseAPI):
    def setUp(self):
        super().setUp()
        for nome, valor in SEM_REDE.items():
            p = mock.patch.object(main, nome, return_value=valor)
            p.start()
            self.addCleanup(p.stop)

    def _tempo_real(self, consulta=""):
        status, texto = chamar("GET", "/api/hidrologia/tempo-real" + consulta)
        self.assertEqual(status, 200)
        return json.loads(texto)

    def test_coeficientes_sem_fonte_nao_saem_na_api(self):
        texto = json.dumps(self._tempo_real(), ensure_ascii=False).lower()
        for termo in SEM_FONTE:
            self.assertNotIn(termo, texto)

    def test_hand_informa_a_natureza_dos_dados(self):
        hand = self._tempo_real()["analise_situacional"]["modelo_hand"]
        self.assertEqual(hand["natureza_dados"], main._carregar_modelo_hand()["hand_principal"]["natureza_dados"])

    def test_sem_arquivo_hand_nao_inventa_domicilios(self):
        with mock.patch.object(main, "_carregar_modelo_hand", return_value={}):
            diag = main.calcular_diagnostico_prognostico(20.0, 0.0, 0.0)
        self.assertIsNone(diag["domicilios_afetados_cota"])
        self.assertIsNone(diag["area_inundada_estimada_km2"])

    def test_chuva_24h_simulada_vem_do_usuario(self):
        # 10 mm/h não é gatilho; 60 mm em 24h é emergência
        analise = self._tempo_real("?simular_chuva_mm_h=10&simular_chuva_24h_mm=60")["analise_situacional"]
        self.assertEqual(analise["cor_alerta"], "red")

    def test_chuva_de_uma_hora_nao_e_multiplicada(self):
        # antes, 14 mm/h viravam 35 mm em 24h e disparavam alerta
        analise = self._tempo_real("?simular_chuva_mm_h=14")["analise_situacional"]
        self.assertEqual(analise["cor_alerta"], "emerald")


class TestFontes(unittest.TestCase):
    def test_previsao_e_identificada_como_modelo(self):
        dados = {"current": {"time": "2026-12-21T10:00"}, "hourly": {}, "daily": {}}
        with mock.patch("urllib.request.urlopen", return_value=io.BytesIO(json.dumps(dados).encode())):
            fonte = main.buscar_meteorologia_tempo_real_manaus.__wrapped__()["fonte_meteo"]
        self.assertIn("modelo", fonte)
        self.assertNotIn("INMET", fonte)

    def test_series_nao_trazem_indices_sem_fonte(self):
        clima = {"daily": {"time": ["2026-12-20"], "precipitation_sum": [30], "precipitation_hours": [2], "temperature_2m_max": [31]}}
        dengue = [{"SE": 202650, "casos": 100, "nivel": 1, "data_iniSE": 1765670400000}]
        for funcao, dados in ((main.buscar_historico_online_manaus, clima), (main.buscar_infodengue_manaus_online, dengue)):
            with mock.patch("urllib.request.urlopen", return_value=io.BytesIO(json.dumps(dados).encode())):
                linhas = funcao.__wrapped__()
            self.assertEqual(len(linhas), 1)
            for termo in SEM_FONTE:
                self.assertNotIn(termo, json.dumps(linhas).lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
