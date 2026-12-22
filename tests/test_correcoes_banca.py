#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Disparo automático configurável, boletim igual ao site, mapa sem regra própria e nome honesto da base censitária."""

import os
import sys
import unittest
from unittest import mock

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(RAIZ, "backend", "api"))

from sqlalchemy import text

from test_autenticacao_adm import BaseAPI, chamar, main


class TestDisparoInicial(BaseAPI):
    def _auto_disparo_de_banco_novo(self, ambiente):
        # o setUp já criou a configuração: apaga para simular um banco novo
        with main.engine.begin() as conn:
            conn.execute(text("DELETE FROM config_telegram"))
        with mock.patch.dict(os.environ, ambiente):
            main.init_db()
        with main.engine.connect() as conn:
            return conn.execute(text("SELECT auto_disparo FROM config_telegram WHERE id = 1")).scalar()

    def test_variavel_desliga_o_disparo_em_banco_novo(self):
        self.assertEqual(self._auto_disparo_de_banco_novo({"TELEGRAM_AUTO_DISPARO": "0"}), 0)

    def test_sem_variavel_continua_ligado(self):
        self.assertEqual(self._auto_disparo_de_banco_novo({"TELEGRAM_AUTO_DISPARO": ""}), 1)


class TestBoletim(BaseAPI):
    def test_boletim_usa_o_mesmo_nivel_do_site(self):
        # Sem chuva medida e com 45 mm previstos, a situação atual continua verde
        token = self.entrar()
        meteo = {"previsao_24h_mm": 45.0, "chuva_momento_mm_h": 0.0, "temperatura_c": None,
                 "umidade_pct": None, "probabilidade_chuva_24h_pct": None}
        with mock.patch.object(main, "buscar_telemetria_ana_manaus", return_value={"cota_rio_negro_m": 20.0}), \
                mock.patch.object(main, "buscar_meteorologia_tempo_real_manaus", return_value=meteo), \
                mock.patch.object(main, "buscar_chuva_cemaden", return_value={"max_1h_mm": 0.0, "max_24h_mm": 0.0}), \
                mock.patch.object(main, "disparar_telegram_broadcast", return_value={"status": "ok"}) as envio:
            self.assertEqual(chamar("POST", "/api/adm/telegram/disparar-boletim", {}, token=token)[0], 200)
        esperado = main.calcular_diagnostico_prognostico(20.0, 0.0, 0.0)["nivel_alerta"]
        self.assertIn("VERDE", esperado)
        self.assertIn(f"Estágio Operacional:</b> {esperado}\n", envio.call_args.kwargs["texto_html"])


class TestMapaEHub(unittest.TestCase):
    def test_simulacao_pinta_so_os_setores_do_servidor(self):
        caminho = os.path.join(RAIZ, "frontend", "sigweb-dashboard", "public", "mapa_oficial.html")
        with open(caminho, encoding="utf-8") as f:
            self.assertNotIn("cota_media_m <= cotaEfetiva", f.read())

    def test_base_censitaria_tem_o_nome_do_que_entrega(self):
        status, texto = chamar("GET", "/api/hub/preview?dataset=bairros_censo_2022")
        self.assertEqual(status, 200)
        self.assertIn("NM_BAIRRO", texto)


if __name__ == "__main__":
    unittest.main(verbosity=2)
