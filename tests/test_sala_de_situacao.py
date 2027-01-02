#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O que a tela da sala de situação espera do servidor."""

import io
import json
import unittest
from unittest import mock

from test_autenticacao_adm import BaseAPI  # noqa: F401  (prepara o banco de teste)

import fontes
import main
from cache import limpar_cache


class TestOrdemDeAtencao(unittest.TestCase):
    def test_risco_muito_alto_vem_antes_e_depois_conta_o_numero_de_pessoas(self):
        analise = main.calcular_diagnostico_prognostico(20.0, 50.0, 60.0)
        setores = {s["cod_setor"]: s for s in main.carregar_analytics()["setores_risco"]}
        ordem = [setores[c] for c in analise["codigos_setores_criticos"]]
        self.assertGreater(len(ordem), 15)
        chave = [(s["grau_risco"].lower() != "muito alto", -s["pessoas"]) for s in ordem]
        self.assertEqual(chave, sorted(chave))
        self.assertEqual([s["cod_setor"] for s in analise["top_setores_criticos"]], analise["codigos_setores_criticos"][:15])


class TestRioNegroSoComoNivel(unittest.TestCase):
    """A régua do Porto e a cota do terreno têm referências verticais diferentes: não se comparam."""

    def test_rio_na_cheia_de_2021_sem_chuva_da_alerta_mas_nao_aponta_setores(self):
        analise = main.calcular_diagnostico_prognostico(30.02, 0.0, 0.0)
        self.assertEqual((analise["cor_alerta"], analise["gatilhos_ativos"]), ("red", ["cota_rio_m"]))
        self.assertEqual(analise["codigos_setores_criticos"], [])

    def test_com_chuva_o_nivel_do_rio_nao_muda_a_lista(self):
        seco, cheio = (main.calcular_diagnostico_prognostico(cota, 16.0, 0.0) for cota in (18.0, 30.02))
        self.assertGreater(len(seco["codigos_setores_criticos"]), 0)
        self.assertEqual(seco["codigos_setores_criticos"], cheio["codigos_setores_criticos"])


class TestReferenciaDaCheiaDe2021(unittest.TestCase):
    """Mancha oficial do SGB: aparece como fato passado, sem virar alerta nem contagem."""

    def test_so_aparece_a_partir_da_cota_de_inundacao(self):
        for cota, aparece in ((None, False), (27.49, False), (27.5, True), (30.02, True)):
            referencia = main.calcular_diagnostico_prognostico(cota, 0.0, 0.0)["referencia_cheia_2021"]
            self.assertEqual(referencia is not None, aparece, cota)

    def test_cita_a_fonte_e_nao_soma_pessoas(self):
        analise = main.calcular_diagnostico_prognostico(30.02, 0.0, 0.0)
        referencia = analise["referencia_cheia_2021"]
        self.assertEqual((referencia["cod_setor"], referencia["cota_cheia_m"]), ("AM_MANAUS_SR_173_SGB", 30.02))
        self.assertEqual(referencia["local"], "Vila Amazonas, Nossa Senhora das Graças")
        self.assertIn("rigeo.sgb.gov.br", referencia["fonte_url"])
        self.assertEqual((analise["codigos_setores_criticos"], analise["pessoas_expostas_momento"]), ([], 0))


class TestMotivoDaSituacao(unittest.TestCase):
    def test_envia_os_limiares_que_o_painel_desenha(self):
        analise = main.calcular_diagnostico_prognostico(19.3, 0.0, 0.6)
        self.assertEqual(analise["limiares"], main.LIMIARES)

    def test_diz_quais_valores_usou_e_o_que_passou_do_limiar(self):
        analise = main.calcular_diagnostico_prognostico(20.0, 22.0, 48.0)
        self.assertEqual((analise["chuva_1h_mm"], analise["chuva_24h_mm"]), (22.0, 48.0))
        self.assertEqual(analise["gatilhos_ativos"], ["chuva_1h_mm", "chuva_24h_mm"])
        self.assertEqual(main.calcular_diagnostico_prognostico(28.0, 0.0, 0.0)["gatilhos_ativos"], ["cota_rio_m"])
        self.assertEqual(main.calcular_diagnostico_prognostico(None, None, None)["gatilhos_ativos"], [])


class TestPrevisaoHoraria(unittest.TestCase):
    def setUp(self):
        limpar_cache()
        self.addCleanup(limpar_cache)

    def test_traz_as_24_horas_seguintes_com_o_horario_de_manaus(self):
        horas = [f"2026-12-{d}T{h:02d}:00" for d in (21, 22, 23) for h in range(24)]
        corpo = {"current": {"time": "2026-12-21T22:15", "precipitation": 0}, "daily": {},
                 "hourly": {"time": horas, "precipitation": [i / 10 for i in range(72)], "precipitation_probability": [10] * 72}}
        with mock.patch("urllib.request.urlopen", side_effect=lambda *a, **k: io.BytesIO(json.dumps(corpo).encode())):
            serie = fontes.buscar_meteorologia_tempo_real_manaus()["previsao_horaria"]
        self.assertEqual(len(serie), 24)
        self.assertEqual(serie[0], {"hora": "2026-12-21T23:00-04:00", "mm": 2.3})

    def test_fora_do_ar_nao_inventa_serie(self):
        with mock.patch("urllib.request.urlopen", side_effect=OSError):
            self.assertEqual(fontes.buscar_meteorologia_tempo_real_manaus()["previsao_horaria"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
