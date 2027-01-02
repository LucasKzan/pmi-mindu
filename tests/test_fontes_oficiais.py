#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CEMADEN, INMET e ANA: resposta boa, vazia, velha e fora do ar. Toda a rede é simulada."""

import io
import json
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

from test_autenticacao_adm import BaseAPI, chamar

import fontes
import fontes_oficiais as oficiais
import main
from cache import limpar_cache

AGORA = datetime(2026, 12, 22, 3, 0, tzinfo=timezone.utc)


def responder(dados):
    corpo = dados if isinstance(dados, bytes) else json.dumps(dados).encode()
    return mock.patch("urllib.request.urlopen", side_effect=lambda *a, **k: io.BytesIO(corpo))


def estacao(idest, nome, hora="22/12/26 02:10", h1="-", h24="-", ibge=1302603):
    return {"idestacao": idest, "nomeestacao": nome, "codibge": ibge, "datahoraUltimovalor": hora,
            "acc1hr": h1, "acc3hr": h1, "acc6hr": h24, "acc12hr": h24, "acc24hr": h24, "acc48hr": h24,
            "acc72hr": h24, "acc96hr": h24, "tipoestacao": 1}


class Base(unittest.TestCase):
    def setUp(self):
        limpar_cache()
        self.addCleanup(limpar_cache)
        p = mock.patch.object(oficiais, "_agora", return_value=AGORA)
        p.start()
        self.addCleanup(p.stop)


class TestChuvaCemaden(Base):
    def test_usa_a_maior_chuva_das_estacoes_da_bacia(self):
        with responder([estacao(9708, "Flores", h1=3.2, h24=20), estacao(9711, "Jorge Teixeira", h1=12, h24=18),
                        estacao(9712, "Puraquequara", h1=50, h24=90), estacao(1, "Outra cidade", h1=80, ibge=1301852)]):
            chuva = oficiais.buscar_chuva_cemaden()
        self.assertTrue(chuva["online"])
        self.assertEqual((chuva["max_1h_mm"], chuva["estacao_1h"]), (12.0, "Jorge Teixeira"))
        self.assertEqual((chuva["max_24h_mm"], chuva["estacao_24h"]), (20.0, "Flores"))
        self.assertEqual(len(chuva["estacoes"]), 3)

    def test_traco_em_estacao_que_transmite_e_zero(self):
        with responder([estacao(9708, "Flores")]):
            chuva = oficiais.buscar_chuva_cemaden()
        self.assertEqual(chuva["max_24h_mm"], 0.0)
        self.assertEqual(chuva["ultima_leitura"], "2026-12-21T22:10-04:00")  # UTC convertido para Manaus

    def test_leitura_velha_nao_entra_no_calculo(self):
        with responder([estacao(9710, "Cidade de Deus", hora="18/12/26 22:20", h1=30, h24=70)]):
            chuva = oficiais.buscar_chuva_cemaden()
        self.assertFalse(chuva["online"])
        self.assertIsNone(chuva["max_1h_mm"])
        self.assertFalse(chuva["estacoes"][0]["atual"])
        self.assertIsNone(chuva["estacoes"][0]["acumulado_mm"]["24"])

    def test_vazia_ou_fora_do_ar(self):
        for simulacao in (responder([]), responder(b"<html>erro</html>"), mock.patch("urllib.request.urlopen", side_effect=OSError)):
            limpar_cache()
            with simulacao:
                chuva = oficiais.buscar_chuva_cemaden()
            self.assertEqual((chuva["online"], chuva["max_1h_mm"], chuva["estacoes"]), (False, None, []))


class TestNivelMindu(Base):
    def _serie(self, valores):
        inicio = AGORA - timedelta(hours=len(valores) - 1)
        return [{"datahora": (inicio + timedelta(hours=i)).strftime("%Y-%m-%d %H:%M:%S"), "valor": str(v)}
                for i, v in enumerate(valores)]

    def test_sensor_parado_e_identificado(self):
        with responder(self._serie([35.001] * 73)):
            nivel = oficiais.buscar_nivel_mindu_cemaden()
        self.assertEqual(nivel["situacao"], "travado")
        self.assertEqual(nivel["leituras_iguais"], 73)

    def test_leitura_que_varia_espera_validacao(self):
        with responder(self._serie([35.0, 35.2] * 20)):
            self.assertEqual(oficiais.buscar_nivel_mindu_cemaden()["situacao"], "em_validacao")

    def test_sem_dados(self):
        with responder([]):
            self.assertEqual(oficiais.buscar_nivel_mindu_cemaden()["situacao"], "sem_dados")


class TestAvisosInmet(Base):
    def _aviso(self, **mudancas):
        return {"id": 1, "geocodes": "1302603,1301852", "inicio": "2026-12-21 09:00", "fim": "2026-12-22 10:00",
                "encerrado": False, "descricao": "Chuvas Intensas", "severidade": "Perigo Potencial",
                "aviso_cor": "#FFFE00", "riscos": ["Chuva forte"], "instrucoes": ["Evite áreas alagadas"],
                "poligono": '{"type":"Polygon","coordinates":[[[-60,-3],[-59,-3],[-59,-4],[-60,-3]]]}', **mudancas}

    def test_so_avisos_de_manaus_ainda_validos(self):
        lista = {"hoje": [self._aviso(), self._aviso(id=2, geocodes="1600105"), self._aviso(id=3, fim="2026-12-21 20:00"),
                          self._aviso(id=4, encerrado=True)],
                 "futuro": [self._aviso(id=5, inicio="2026-12-23 00:00", fim="2026-12-23 23:59")]}
        with responder(lista):
            avisos = oficiais.buscar_avisos_inmet()
        self.assertEqual([(a["id"], a["vigente"]) for a in avisos["avisos"]], [(1, True), (5, False)])
        self.assertEqual(avisos["avisos"][0]["poligono"]["type"], "Polygon")
        self.assertEqual(avisos["avisos"][0]["fim"], "2026-12-22T09:00-04:00")  # Brasília -> Manaus

    def test_zero_avisos_e_diferente_de_fora_do_ar(self):
        with responder({"hoje": [], "futuro": []}):
            self.assertTrue(oficiais.buscar_avisos_inmet()["online"])
        limpar_cache()
        with mock.patch("urllib.request.urlopen", side_effect=OSError):
            self.assertFalse(oficiais.buscar_avisos_inmet()["online"])


class TestAna(Base):
    def test_serie_do_rio_negro(self):
        linhas = "".join(f"<DadosHidrometereologicos><DataHora>2026-12-21 {h}:00 </DataHora><Nivel>{n}</Nivel></DadosHidrometereologicos>"
                         for h, n in (("23:45", 1786), ("23:00", 1785), ("00:00", 1769)))
        with responder(f"<r>{linhas}</r>".encode()):
            ana = fontes.buscar_telemetria_ana_manaus()
        self.assertEqual(ana["cota_rio_negro_m"], 17.86)
        self.assertEqual(ana["variacao_24h_m"], 0.17)
        self.assertEqual(ana["serie"][-1], {"hora": "2026-12-21T22:45-04:00", "nivel_m": 17.86})
        self.assertEqual(ana["data_leitura"], "2026-12-21T22:45-04:00")  # a ANA informa em hora de Brasília

    def test_fora_do_ar_informa_a_ultima_leitura_sem_usar_como_atual(self):
        linha = "<DadosHidrometereologicos><DataHora>2026-12-21 23:45:00 </DataHora><Nivel>2950</Nivel></DadosHidrometereologicos>"
        with mock.patch.dict(fontes._ULTIMA_DO_RIO, clear=True):
            with responder(f"<r>{linha}</r>".encode()):
                fontes.buscar_telemetria_ana_manaus()
            limpar_cache()
            with responder(b""):
                ana = fontes.buscar_telemetria_ana_manaus()
        self.assertEqual((ana["online"], ana["cota_rio_negro_m"], ana["data_leitura"]), (False, None, None))
        self.assertEqual(ana["ultima_conhecida"], {"cota_m": 29.5, "data_leitura": "2026-12-21T22:45-04:00"})


class TestDiagnosticoComChuvaMedida(BaseAPI):
    def setUp(self):
        super().setUp()
        self.chuva = {"online": True, "max_1h_mm": 0.0, "max_24h_mm": 2.0, "estacoes": [], "ultima_leitura": None}
        for nome, valor in {
            "buscar_telemetria_ana_manaus": {"online": True, "cota_rio_negro_m": 17.86},
            "buscar_meteorologia_tempo_real_manaus": {"online": True, "chuva_momento_mm_h": 50.0, "previsao_24h_mm": 45.0},
            "buscar_chuva_cemaden": self.chuva,
        }.items():
            p = mock.patch.object(main, nome, return_value=valor)
            p.start()
            self.addCleanup(p.stop)

    def _tempo_real(self):
        status, texto = chamar("GET", "/api/hidrologia/tempo-real")
        self.assertEqual(status, 200)
        return json.loads(texto)

    def test_modelo_nao_dispara_o_nivel_atual(self):
        analise = self._tempo_real()["analise_situacional"]
        self.assertEqual(analise["cor_alerta"], "emerald")
        self.assertEqual(analise["prognostico_24h"]["cor"], "amber")
        self.assertEqual(analise["prognostico_24h"]["tendencia"], "PODE AGRAVAR")

    def test_sem_chuva_medida_nao_declara_normalidade(self):
        self.chuva.update(online=False, max_1h_mm=None, max_24h_mm=None)
        analise = self._tempo_real()["analise_situacional"]
        self.assertEqual(analise["cor_alerta"], "slate")
        self.assertIn("INCOMPLETOS", analise["nivel_alerta"])

    def test_status_das_fontes(self):
        status, texto = chamar("GET", "/api/fontes/status")
        self.assertEqual(status, 200)
        fontes_ = {f["id"]: f for f in json.loads(texto)["fontes"]}
        self.assertEqual(fontes_["cemaden_chuva"]["situacao"], "no_ar")
        self.assertEqual(fontes_["inmet_avisos"]["situacao"], "fora_do_ar")  # rede bloqueada
        self.assertEqual(fontes_["open_meteo"]["tipo"], "previsto")


if __name__ == "__main__":
    unittest.main(verbosity=2)
