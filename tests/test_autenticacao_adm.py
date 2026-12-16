#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Testes de autenticação das rotas administrativas.
Usam um banco SQLite temporário e bloqueiam qualquer acesso à rede.
"""

import asyncio
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock
from urllib.parse import urlsplit

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(BASE_DIR, "backend", "api"))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import main
from cache import limpar_cache

SENHA = "senha-apenas-de-teste"

ROTAS_PROTEGIDAS = [
    ("GET", "/api/adm/relatos"),
    ("GET", "/api/adm/historico"),
    ("GET", "/api/adm/auditoria"),
    ("GET", "/api/adm/exportar-relatos"),
    ("GET", "/api/adm/telegram/status"),
    ("GET", "/api/adm/telegram/descobrir-chats"),
    ("GET", "/api/mapa/relatos?incluir_pendentes=true"),
    ("POST", "/api/adm/auth/logout"),
    ("POST", "/api/adm/aprovar-lote-alta"),
    ("POST", "/api/adm/telegram/config"),
    ("POST", "/api/adm/telegram/disparar-boletim"),
    ("PATCH", "/api/adm/relatos/1"),
    ("DELETE", "/api/webhook/relatos"),
]

RELATO = {
    "telefone_anonimizado": "0000", "bairro_relatado": "FLORES", "nivel_agua_estimado": "teste",
    "descricao": "teste", "latitude": -3.06, "longitude": -59.97,
}


def chamar(metodo, url, corpo=None, token=None, cabecalhos=None, resposta=None):
    """Chama o app ASGI em memória (sem evento de startup, logo sem o poller do Telegram)."""
    u = urlsplit(url)
    body = json.dumps(corpo if corpo is not None else {}).encode()
    headers = [(b"content-type", b"application/json")]
    if token:
        headers.append((b"authorization", f"Bearer {token}".encode()))
    headers += [(k.lower().encode(), v.encode()) for k, v in (cabecalhos or {}).items()]
    escopo = {
        "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": metodo,
        "scheme": "http", "path": u.path, "raw_path": u.path.encode(), "query_string": u.query.encode(),
        "headers": headers, "client": ("127.0.0.1", 1), "server": ("test", 80), "root_path": "",
    }
    saida = {"status": 0, "body": b""}

    async def executar():
        enviado = False

        async def receive():
            nonlocal enviado
            if not enviado:
                enviado = True
                return {"type": "http.request", "body": body, "more_body": False}
            await asyncio.sleep(3600)

        async def send(m):
            if m["type"] == "http.response.start":
                saida["status"] = m["status"]
                if resposta is not None:
                    resposta.update({k.decode().lower(): v.decode() for k, v in m["headers"]})
            else:
                saida["body"] += m.get("body", b"")

        await main.app(escopo, receive, send)

    asyncio.run(executar())
    return saida["status"], saida["body"].decode("utf-8-sig", errors="replace")


class BaseAPI(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.mkdtemp()
        engine = create_engine(
            "sqlite:///" + os.path.join(pasta, "t.db").replace("\\", "/"),
            connect_args={"check_same_thread": False},
        )
        self.addCleanup(shutil.rmtree, pasta, True)
        self.addCleanup(engine.dispose)
        for alvo, valor in (
            ("engine", engine),
            ("SessionLocal", sessionmaker(autocommit=False, autoflush=False, bind=engine)),
            ("ADMIN_KEY", SENHA),
            ("TELEGRAM_BOT_TOKEN", ""),
            ("_SESSOES_ADM", {}),
            ("_FALHAS_LOGIN", {}),
            ("_LIMITE_RELATO", main.LimitePorChave(10, 600)),
        ):
            p = mock.patch.object(main, alvo, valor)
            p.start()
            self.addCleanup(p.stop)
        rede = mock.patch("urllib.request.urlopen", side_effect=OSError("rede bloqueada no teste"))
        rede.start()
        self.addCleanup(rede.stop)
        main.init_db()
        limpar_cache()  # nenhum teste herda respostas de fontes de outro

    def entrar(self):
        status, texto = chamar("POST", "/api/adm/auth/login", {"senha": SENHA})
        self.assertEqual(status, 200)
        return json.loads(texto)["token"]


class TestAutenticacaoADM(BaseAPI):
    def test_rotas_adm_exigem_sessao(self):
        for metodo, url in ROTAS_PROTEGIDAS:
            for token in (None, "token-inventado", SENHA):
                with self.subTest(metodo=metodo, url=url, token=token):
                    self.assertEqual(chamar(metodo, url, token=token)[0], 401)

    def test_login_devolve_token_e_nao_a_senha(self):
        token = self.entrar()
        self.assertNotEqual(token, SENHA)
        self.assertEqual(chamar("GET", "/api/adm/relatos", token=token)[0], 200)
        self.assertEqual(chamar("GET", "/api/adm/telegram/status", token=token)[0], 200)

    def test_logout_e_expiracao_invalidam_o_token(self):
        token = self.entrar()
        self.assertEqual(chamar("POST", "/api/adm/auth/logout", token=token)[0], 200)
        self.assertEqual(chamar("GET", "/api/adm/relatos", token=token)[0], 401)
        token = self.entrar()
        main._SESSOES_ADM[token] = 0
        self.assertEqual(chamar("GET", "/api/adm/relatos", token=token)[0], 401)

    def test_sem_senha_ou_senha_fraca_desativa_o_adm(self):
        for fraca in ("", "123", "sua_senha_segura_aqui"):
            with self.subTest(senha=fraca), mock.patch.object(main, "ADMIN_KEY", fraca):
                self.assertEqual(chamar("POST", "/api/adm/auth/login", {"senha": fraca})[0], 503)

    def test_tentativas_erradas_sao_limitadas(self):
        for _ in range(main.LOGIN_MAX_FALHAS):
            self.assertEqual(chamar("POST", "/api/adm/auth/login", {"senha": "errada"})[0], 401)
        self.assertEqual(chamar("POST", "/api/adm/auth/login", {"senha": SENHA})[0], 429)

    def test_rotas_publicas(self):
        self.assertEqual(chamar("POST", "/api/webhook/relato", RELATO)[0], 201)
        status, texto = chamar("GET", "/api/mapa/relatos")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(texto)["features"], [])  # relato anônimo fica pendente
        status, texto = chamar("GET", "/api/telegram/status")
        self.assertEqual(status, 200)
        for campo in ("assinantes_ativos", "chat_id", "template_alerta", "status_envio"):
            self.assertNotIn(campo, texto)

    def test_relato_devolve_o_numero_gravado_como_protocolo(self):
        ids = [json.loads(chamar("POST", "/api/webhook/relato", RELATO)[1])["id_relato"] for _ in range(2)]
        self.assertEqual(ids[1], ids[0] + 1)
        gravados = json.loads(chamar("GET", "/api/adm/relatos", token=self.entrar())[1])
        self.assertIn(str(ids[1]), json.dumps(gravados))
        linhas = main.SessionLocal()
        self.addCleanup(linhas.close)
        foto = linhas.execute(main.text("SELECT url_foto FROM relatos_comunidade WHERE id_relato = :i"), {"i": ids[1]}).scalar()
        self.assertIsNone(foto)

    def test_publicacao_direta_exige_sessao(self):
        oficial = {**RELATO, "publicar_direto_adm": True}
        self.assertEqual(chamar("POST", "/api/webhook/relato", oficial)[0], 401)
        status, texto = chamar("POST", "/api/webhook/relato", oficial, token=self.entrar())
        self.assertEqual(status, 201)
        self.assertEqual(json.loads(texto)["status"], "APROVADO")


if __name__ == "__main__":
    unittest.main(verbosity=2)
