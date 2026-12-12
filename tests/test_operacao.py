#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes de operação: consulta da auditoria do ADM e logs estruturados sem dados pessoais."""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), "backend", "api"))

import seguranca
from test_autenticacao_adm import BaseAPI, chamar


class TestAuditoria(BaseAPI):
    def test_login_recusado_e_aceito_aparecem_na_auditoria(self):
        self.assertEqual(chamar("POST", "/api/adm/auth/login", {"senha": "errada-123"},
                                cabecalhos={"x-forwarded-for": "203.0.113.77"})[0], 401)
        token = self.entrar()
        status, texto = chamar("GET", "/api/adm/auditoria", token=token)
        self.assertEqual(status, 200)
        dados = json.loads(texto)
        acoes = [e["acao"] for e in dados["eventos"]]
        self.assertIn("LOGIN", acoes)
        self.assertIn("LOGIN_RECUSADO", acoes)
        self.assertEqual(dados["total"], len(dados["eventos"]))
        # mais recente primeiro
        ids = [e["id"] for e in dados["eventos"]]
        self.assertEqual(ids, sorted(ids, reverse=True))

    def test_filtro_por_acao_e_limite(self):
        token = self.entrar()
        self.entrar()
        _, texto = chamar("GET", "/api/adm/auditoria?acao=login&limite=1", token=token)
        eventos = json.loads(texto)["eventos"]
        self.assertEqual(len(eventos), 1)
        self.assertTrue(eventos[0]["acao"].startswith("LOGIN"))
        self.assertEqual(chamar("GET", "/api/adm/auditoria?limite=0", token=token)[0], 422)

    def test_ip_da_auditoria_sai_mascarado(self):
        token = self.entrar()
        _, texto = chamar("GET", "/api/adm/auditoria", token=token)
        for evento in json.loads(texto)["eventos"]:
            self.assertFalse(evento["ip"] not in ("", "?") and not evento["ip"].endswith((".0", "::")), evento["ip"])


class TestLogsEstruturados(BaseAPI):
    def test_log_nao_leva_query_nem_ip_completo(self):
        with self.assertLogs("sigweb", level="INFO") as capturado:
            chamar("GET", "/uploads/tg_1_abc.jpg?t=assinatura-secreta", cabecalhos={"x-forwarded-for": "198.51.100.23"})
        registros = [r for r in capturado.records if r.getMessage() == "requisicao"]
        self.assertTrue(registros)
        dados = registros[-1].dados
        self.assertEqual(dados["caminho"], "/uploads/tg_1_abc.jpg")
        self.assertNotIn("assinatura-secreta", json.dumps(dados))
        self.assertNotEqual(dados["ip"], "198.51.100.23")
        self.assertIn("status", dados)
        self.assertIn("ms", dados)

    def test_saude_nao_polui_o_log_em_nivel_info(self):
        with self.assertLogs("sigweb", level="INFO") as capturado:
            chamar("GET", "/api/saude")
            seguranca.logging.getLogger("sigweb").info("marcador")
        self.assertFalse([r for r in capturado.records if getattr(r, "dados", {}).get("caminho") == "/api/saude"])

    def test_formatador_gera_json_valido(self):
        registro = seguranca.logging.LogRecord("sigweb", seguranca.logging.INFO, "x", 1, "mensagem ç", None, None)
        registro.dados = {"status": 200}
        linha = json.loads(seguranca.FormatadorJson().format(registro))
        self.assertEqual(linha["mensagem"], "mensagem ç")
        self.assertEqual(linha["status"], 200)
        self.assertEqual(linha["nivel"], "INFO")

    def test_mascarar_ip(self):
        self.assertEqual(seguranca.mascarar_ip("203.0.113.77"), "203.0.113.0")
        self.assertEqual(seguranca.mascarar_ip("2001:db8:abcd:12::5"), "2001:0db8:abcd::")
        self.assertEqual(seguranca.mascarar_ip("lixo"), "?")
        self.assertEqual(seguranca.mascarar_ip(""), "?")


if __name__ == "__main__":
    unittest.main(verbosity=2)
