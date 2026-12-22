#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quando as fontes externas falham, a API informa a indisponibilidade em vez de inventar dados.
Toda a rede é bloqueada ou simulada.
"""

import io
import json
import unittest
from unittest import mock

from test_autenticacao_adm import BaseAPI, chamar

import main
from cache import limpar_cache
import fontes


class TestFontesIndisponiveis(BaseAPI):
    def setUp(self):
        super().setUp()  # banco temporário e rede bloqueada
        p = mock.patch.object(fontes, "_CACHE_QUEIMADAS_NASA", {"timestamp": 0.0, "dados": None})
        p.start()
        self.addCleanup(p.stop)

    def test_leituras_ficam_vazias(self):
        self.assertIsNone(main.buscar_telemetria_ana_manaus()["cota_rio_negro_m"])
        meteo = main.buscar_meteorologia_tempo_real_manaus()
        for campo in ("temperatura_c", "umidade_pct", "chuva_momento_mm_h", "previsao_24h_mm"):
            self.assertIsNone(meteo[campo], campo)
        ar = main.buscar_qualidade_ar_queimadas_manaus()
        self.assertFalse(ar["online"])
        self.assertIsNone(ar["pm2_5"])
        self.assertIsNone(main.buscar_focos_queimadas_nasa())
        self.assertEqual(main.buscar_historico_online_manaus(), [])
        self.assertEqual(main.buscar_infodengue_manaus_online(), [])
        self.assertEqual(main.buscar_infraestrutura_osm_mindu(), [])

    def test_previsao_conta_as_proximas_horas_e_nao_desde_a_meia_noite(self):
        horas = [f"2026-01-{dia:02d}T{h:02d}:00" for dia in (1, 2, 3) for h in range(24)]
        # 10 mm por hora até 18h de hoje (passado), 1 mm por hora dali em diante
        chuva = [10.0 if i <= 18 else 1.0 for i in range(len(horas))]
        prob = [99 if i <= 18 else 40 for i in range(len(horas))]

        def consultar(agora, serie):
            resposta = {
                "current": {"time": agora},
                "hourly": {"time": horas, "precipitation": serie, "precipitation_probability": prob},
            }
            limpar_cache()  # cada chamada simula uma resposta diferente da fonte
            with mock.patch("urllib.request.urlopen", return_value=io.BytesIO(json.dumps(resposta).encode())):
                return main.buscar_meteorologia_tempo_real_manaus()

        meteo = consultar("2026-01-01T18:45", chuva)
        self.assertEqual(meteo["previsao_6h_mm"], 6.0)
        self.assertEqual(meteo["previsao_24h_mm"], 24.0)
        self.assertEqual(meteo["probabilidade_chuva_24h_pct"], 40)
        # Sem horário atual, ou sem 24 horas à frente, não há total
        self.assertIsNone(consultar(None, chuva)["previsao_24h_mm"])
        self.assertIsNone(consultar("2026-01-03T12:00", chuva)["previsao_24h_mm"])

    def test_tempo_real_nao_declara_alerta_nem_normalidade(self):
        status, texto = chamar("GET", "/api/hidrologia/tempo-real")
        self.assertEqual(status, 200)
        analise = json.loads(texto)["analise_situacional"]
        self.assertEqual(analise["cor_alerta"], "slate")
        self.assertIn("SEM DADOS", analise["nivel_alerta"])
        self.assertIsNone(analise["domicilios_afetados_cota"])
        self.assertEqual(analise["codigos_setores_criticos"], [])

    def test_dados_parciais(self):
        calmo = main.calcular_diagnostico_prognostico(None, 0.0, 0.0)
        self.assertEqual(calmo["nivel_alerta"], "DADOS INCOMPLETOS")
        self.assertIsNone(calmo["domicilios_afetados_cota"])
        chuva = main.calcular_diagnostico_prognostico(None, 45.0, 70.0)
        self.assertEqual(chuva["cor_alerta"], "red")
        self.assertIn("DADOS INCOMPLETOS", chuva["nivel_alerta"])

    def test_focos_de_queimada_nao_sao_inventados(self):
        status, texto = chamar("GET", "/api/queimadas/focos")
        self.assertEqual(status, 200)
        resposta = json.loads(texto)
        self.assertEqual((resposta["disponivel"], resposta["total"], resposta["focos"]), (False, None, []))

    def test_nasa_distingue_arquivo_vazio_de_zero_focos(self):
        cabecalho = "latitude,longitude,acq_date,frp\n"
        for csv_texto, esperado in ((cabecalho, None), (cabecalho + "-20.0,-45.0,2026-01-01,1.0\n", [])):
            with self.subTest(esperado=esperado), \
                    mock.patch("urllib.request.urlopen", return_value=io.BytesIO(csv_texto.encode())):
                self.assertEqual(main.buscar_focos_queimadas_nasa(), esperado)

    def test_exportacoes_e_hub_respondem_503(self):
        for url in (
            "/api/hub/preview?dataset=clima_hidrologia_online",
            "/api/hub/preview?dataset=saude_infodengue_online",
            "/api/hub/preview?dataset=equipamentos_osm_online",
            "/api/exportar/csv?tipo=historico_online",
            "/api/exportar/csv?tipo=simulacao",
        ):
            with self.subTest(url=url):
                self.assertEqual(chamar("GET", url)[0], 503)

    def test_boletim_automatico_nao_e_enviado(self):
        token = self.entrar()
        with mock.patch.object(main, "disparar_telegram_broadcast") as envio:
            status, _ = chamar("POST", "/api/adm/telegram/disparar-boletim", {}, token=token)
            self.assertEqual(status, 503)
            envio.assert_not_called()

    def test_comunicado_personalizado_declara_indisponibilidade(self):
        token = self.entrar()
        corpo = {"tipo_boletim": "PERSONALIZADO", "mensagem_customizada": "aviso"}
        with mock.patch.object(main, "disparar_telegram_broadcast", return_value={"status": "ok"}) as envio:
            self.assertEqual(chamar("POST", "/api/adm/telegram/disparar-boletim", corpo, token=token)[0], 200)
            self.assertIn("indisponível", envio.call_args.kwargs["texto_html"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
