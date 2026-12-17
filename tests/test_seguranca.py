#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Testes das proteções da API (Semana 1 do cronograma de segurança).
Banco e pasta de fotos temporários; qualquer acesso à rede é bloqueado.
"""

import io
import json
import os
import shutil
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from unittest import mock

from PIL import Image

from test_autenticacao_adm import RELATO, BaseAPI, chamar

import main
import seguranca


def jpeg_com_exif() -> bytes:
    exif = Image.Exif()
    exif[0x010F] = "camera-do-morador"
    saida = io.BytesIO()
    Image.new("RGB", (8, 8), "blue").save(saida, "JPEG", exif=exif)
    return saida.getvalue()


class TestRelatoPublico(BaseAPI):
    def enviar(self, ip, **mudancas):
        return chamar("POST", "/api/webhook/relato", {**RELATO, **mudancas}, cabecalhos={"X-Forwarded-For": ip})

    def test_limite_de_envios_por_ip(self):
        for _ in range(10):
            self.assertEqual(self.enviar("200.1.1.1")[0], 201)
        self.assertEqual(self.enviar("200.1.1.1")[0], 429)
        self.assertEqual(self.enviar("200.2.2.2")[0], 201)

    def test_x_forwarded_for_forjado_nao_troca_o_ip(self):
        def pedido(direto, xff):
            return SimpleNamespace(client=SimpleNamespace(host=direto), headers={"x-forwarded-for": xff})

        self.assertEqual(seguranca.ip_do_cliente(pedido("10.0.0.1", "1.2.3.4, 200.9.9.9, 10.0.0.2")), "200.9.9.9")
        self.assertEqual(seguranca.ip_do_cliente(pedido("200.5.5.5", "1.2.3.4")), "200.5.5.5")

    def test_tamanho_e_coordenadas_sao_validados(self):
        for mudanca in ({"descricao": "x" * 1001}, {"bairro_relatado": "x" * 121},
                        {"latitude": 0}, {"longitude": -43.2}):
            with self.subTest(mudanca=list(mudanca)):
                self.assertEqual(self.enviar("200.1.1.1", **mudanca)[0], 422)

    def test_link_de_foto_enviado_pelo_publico_e_ignorado(self):
        self.assertEqual(self.enviar("200.1.1.1", url_foto="https://exemplo.invalido/x.jpg")[0], 201)
        gravados = json.loads(chamar("GET", "/api/adm/relatos", token=self.entrar())[1])["relatos"]
        self.assertIsNone(gravados[0]["foto"])

    def test_erro_interno_nao_vaza_detalhes(self):
        with main.engine.begin() as conn:
            conn.execute(main.text("DROP TABLE relatos_comunidade"))
        with self.assertLogs("sigweb", level="ERROR"):
            status, texto = self.enviar("200.1.1.1")
        self.assertEqual(status, 500)
        self.assertNotIn("relatos_comunidade", texto)


class TestArquivamento(BaseAPI):
    def setUp(self):
        super().setUp()
        self.id = json.loads(chamar("POST", "/api/webhook/relato", RELATO)[1])["id_relato"]
        self.token = self.entrar()

    def na_fila(self):
        return len(json.loads(chamar("GET", "/api/adm/relatos", token=self.token)[1])["relatos"])

    def na_exportacao(self):
        return chamar("GET", "/api/adm/exportar-relatos?formato=geojson", token=self.token)[1]

    def acoes(self):
        with main.engine.connect() as conn:
            return [r.acao for r in conn.execute(main.text("SELECT acao FROM auditoria_adm"))]

    def test_limpeza_exige_confirmacao(self):
        self.assertEqual(chamar("DELETE", "/api/webhook/relatos", token=self.token)[0], 400)
        self.assertEqual(self.na_fila(), 1)

    def test_limpeza_arquiva_em_vez_de_apagar(self):
        self.assertEqual(chamar("DELETE", "/api/webhook/relatos?confirmar=ARQUIVAR", token=self.token)[0], 200)
        self.assertEqual(self.na_fila(), 0)
        self.assertIn("ARQUIVADO", self.na_exportacao())
        self.assertIn("ARQUIVAMENTO_EM_MASSA", self.acoes())

    def test_excluir_arquiva_e_registra(self):
        url = f"/api/adm/relatos/{self.id}"
        self.assertEqual(chamar("PATCH", url, {"acao": "EXCLUIR"}, token=self.token)[0], 200)
        self.assertEqual(self.na_fila(), 0)
        self.assertIn("ARQUIVADO", self.na_exportacao())
        self.assertIn("RELATO_ARQUIVADO", self.acoes())

    def test_acao_desconhecida_e_relato_inexistente(self):
        self.assertEqual(chamar("PATCH", f"/api/adm/relatos/{self.id}", {"acao": "XYZ"}, token=self.token)[0], 422)
        self.assertEqual(chamar("PATCH", "/api/adm/relatos/999", {"acao": "APROVADO"}, token=self.token)[0], 404)


class TestFotos(BaseAPI):
    def setUp(self):
        super().setUp()
        pasta = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, pasta, True)
        p = mock.patch.object(main, "UPLOADS_DIR", pasta)
        p.start()
        self.addCleanup(p.stop)
        self.pasta = pasta
        self.nome = seguranca.salvar_imagem_limpa(jpeg_com_exif(), pasta)
        db = main.SessionLocal()
        self.addCleanup(db.close)
        self.id = main.receber_relato_cidadao(
            main.RelatoComunidadePayload(**RELATO), db, foto=f"/uploads/{self.nome}"
        )["id_relato"]

    def test_foto_pendente_nao_e_publica(self):
        self.assertEqual(chamar("GET", f"/uploads/{self.nome}")[0], 404)
        self.assertEqual(chamar("GET", f"/uploads/{self.nome}?t=9999999999.falso")[0], 404)

    def test_adm_ve_a_foto_pendente_pelo_link_assinado(self):
        itens = json.loads(chamar("GET", "/api/adm/relatos", token=self.entrar())[1])["relatos"]
        self.assertIn("?t=", itens[0]["foto"])
        self.assertEqual(chamar("GET", itens[0]["foto"])[0], 200)

    def test_foto_aprovada_vira_publica(self):
        chamar("PATCH", f"/api/adm/relatos/{self.id}", {"acao": "APROVADO"}, token=self.entrar())
        self.assertEqual(chamar("GET", f"/uploads/{self.nome}")[0], 200)

    def test_nome_fora_do_padrao_e_recusado(self):
        self.assertEqual(chamar("GET", "/uploads/..")[0], 404)
        self.assertEqual(chamar("GET", "/uploads/.env")[0], 404)

    def test_metadados_sao_removidos_e_arquivo_falso_recusado(self):
        with Image.open(os.path.join(self.pasta, self.nome)) as img:
            self.assertEqual(dict(img.getexif()), {})
        with self.assertRaises(ValueError):
            seguranca.salvar_imagem_limpa(b"<script>alert(1)</script>", self.pasta)


class TestCabecalhosESaidas(BaseAPI):
    def cabecalhos(self, url, origem=None):
        resposta = {}
        status, _ = chamar("GET", url, cabecalhos={"Origin": origem} if origem else None, resposta=resposta)
        return status, resposta

    def test_cors_somente_para_origens_conhecidas(self):
        for origem in ("https://pmi-mindu.vercel.app", "http://localhost:3000", "http://192.168.0.10:3000"):
            self.assertEqual(self.cabecalhos("/api/telegram/status", origem)[1].get("access-control-allow-origin"), origem)
        for origem in ("https://site-malicioso.invalido", "http://localhost.invalido:3000"):
            self.assertNotIn("access-control-allow-origin", self.cabecalhos("/api/telegram/status", origem)[1])
        self.assertNotIn("*", seguranca.origens_permitidas("*,https://a.invalido"))

    def test_documentacao_desligada_e_cabecalhos_presentes(self):
        self.assertEqual(self.cabecalhos("/docs")[0], 404)
        self.assertEqual(self.cabecalhos("/openapi.json")[0], 404)
        self.assertEqual(self.cabecalhos("/api/saude")[0], 200)
        cab = self.cabecalhos("/api/telegram/status")[1]
        self.assertEqual(cab["x-content-type-options"], "nosniff")
        self.assertEqual(cab["x-frame-options"], "DENY")
        self.assertEqual(self.cabecalhos("/api/adm/relatos")[1]["cache-control"], "no-store")

    def test_texto_do_usuario_e_escapado_no_telegram(self):
        db = main.SessionLocal()
        self.addCleanup(db.close)
        msg = main.formatar_template_alerta(db, "FLORES", "alto", '<a href="x">clique</a>', -3.06, -59.97, "ok")
        self.assertNotIn("<a href", msg)
        self.assertIn("&lt;a href", msg)

    def test_csv_nao_executa_formula(self):
        chamar("POST", "/api/webhook/relato", {**RELATO, "descricao": "=HYPERLINK(1)"})
        csv_texto = chamar("GET", "/api/adm/exportar-relatos", token=self.entrar())[1]
        self.assertIn("'=HYPERLINK(1)", csv_texto)
        self.assertIn("-3.06", csv_texto)
        self.assertNotIn("'-3.06", csv_texto)


class TestBotTelegram(BaseAPI):
    def test_foto_e_localizacao_viram_relato_pendente(self):
        chat = {"id": 99887766, "type": "private"}
        with mock.patch.object(main, "_tg_baixar_foto", return_value="/uploads/tg_1_a.jpg"), \
                mock.patch.object(main, "_tg_responder") as resposta, \
                mock.patch.object(main, "_TG_PENDENTES", {}), \
                mock.patch.object(main, "_TG_ULTIMO_RELATO", {}), mock.patch.object(main, "_TG_ULTIMA_FOTO", {}):
            main._tg_processar_mensagem("t", {"chat": chat, "photo": [{"file_id": "f"}], "caption": "x" * 1024})
            main._tg_processar_mensagem("t", {"chat": chat, "location": {"latitude": -3.06, "longitude": -59.97}})
        self.assertIn("Relato recebido", resposta.call_args[0][2])
        item = json.loads(chamar("GET", "/api/adm/relatos", token=self.entrar())[1])["relatos"][0]
        self.assertEqual((item["status"], len(item["descricao"])), ("PENDENTE", 1000))
        self.assertTrue(item["foto"].startswith("/uploads/tg_1_a.jpg?t="))



class AvisoDoBot(unittest.TestCase):
    def test_comando_privacidade_responde_o_aviso(self):
        with patch.object(main, "_tg_responder") as responder:
            main._tg_processar_mensagem("t", {"chat": {"type": "private", "id": 1}, "text": "/privacidade"})
        self.assertIn("1 ano", responder.call_args.args[2])

if __name__ == "__main__":
    unittest.main(verbosity=2)
