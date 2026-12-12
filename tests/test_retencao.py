#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Retenção de 1 ano: o vencido é anonimizado, o recente não é tocado."""

import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), "backend", "api"))

from sqlalchemy import text

import main
import retencao
from test_autenticacao_adm import BaseAPI


class TestRetencao(BaseAPI):
    def setUp(self):
        super().setUp()
        self.fotos = tempfile.mkdtemp()
        for nome in ("velha.jpg", "nova.jpg"):
            with open(os.path.join(self.fotos, nome), "wb") as f:
                f.write(b"x")
        self.db = main.SessionLocal()
        self.addCleanup(self.db.close)
        for idade, foto in (("-400 days", "velha.jpg"), ("-10 days", "nova.jpg")):
            self.db.execute(text("""
                INSERT INTO relatos_comunidade (telefone_anonimizado, bairro_relatado, nivel_agua_estimado,
                    descricao, url_foto, latitude, longitude, status_validacao, data_relato)
                VALUES ('1234', 'FLORES', 'joelho', 'casa azul', :foto, -3.061234, -59.975678, 'APROVADO',
                    datetime('now', :idade))
            """), {"foto": f"/uploads/{foto}", "idade": idade})
        self.db.execute(text("INSERT INTO historico_disparos_telegram (tipo_alerta, mensagem, data_disparo)"
                             " VALUES ('X', 'casa azul', datetime('now', '-400 days'))"))
        self.db.execute(text("INSERT INTO auditoria_adm (acao, ip, data) VALUES ('LOGIN', '1.2.3.4', datetime('now', '-400 days'))"))
        self.db.commit()

    def relatos(self):
        return self.db.execute(text("SELECT * FROM relatos_comunidade ORDER BY id_relato")).fetchall()

    def test_anonimiza_so_o_que_venceu(self):
        feito = retencao.aplicar_retencao(self.db, self.fotos)
        self.assertEqual(feito, {"relatos": 1, "fotos": 1, "mensagens": 1, "ips": 1})
        velho, novo = self.relatos()
        self.assertEqual((velho.telefone_anonimizado, velho.descricao, velho.url_foto), ("", "", None))
        self.assertEqual((velho.latitude, velho.longitude), (-3.06, -59.98))
        self.assertEqual((velho.bairro_relatado, velho.nivel_agua_estimado), ("FLORES", "joelho"))
        self.assertEqual((novo.descricao, novo.url_foto, novo.latitude), ("casa azul", "/uploads/nova.jpg", -3.061234))
        self.assertEqual(os.listdir(self.fotos), ["nova.jpg"])

    def test_rodar_de_novo_nao_muda_nada(self):
        retencao.aplicar_retencao(self.db, self.fotos)
        self.assertEqual(retencao.aplicar_retencao(self.db, self.fotos),
                         {"relatos": 0, "fotos": 0, "mensagens": 0, "ips": 0})

    def test_prazo_padrao_e_trava_contra_valor_curto(self):
        for valor, esperado in (("", 365), ("0", 365), ("5", 365), ("abc", 365), ("-1", 365), ("730", 730)):
            with self.subTest(valor=valor), mock.patch.dict(os.environ, {"RETENCAO_DIAS": valor}):
                self.assertEqual(retencao.dias_de_retencao(), esperado)

    def test_execucao_pela_api_registra_na_auditoria(self):
        with mock.patch.object(main, "UPLOADS_DIR", self.fotos):
            main._executar_retencao()
        acoes = [r.acao for r in self.db.execute(text("SELECT acao FROM auditoria_adm")).fetchall()]
        self.assertIn("RETENCAO", acoes)


if __name__ == "__main__":
    unittest.main(verbosity=2)
