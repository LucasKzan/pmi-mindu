#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Backup: gera, confere, detecta adulteração e restaura (teste de restauração completo)."""

import io
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), "backend", "api"))

import backup
from test_autenticacao_adm import RELATO, BaseAPI, chamar


class TestBackupModulo(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.pasta, True)
        self.banco = os.path.join(self.pasta, "origem.db")
        con = sqlite3.connect(self.banco)
        con.execute("CREATE TABLE relatos_comunidade (id INTEGER PRIMARY KEY, descricao TEXT)")
        con.executemany("INSERT INTO relatos_comunidade (descricao) VALUES (?)", [("água na rua ç",), ("outro",), ("terceiro",)])
        con.commit()
        con.close()
        self.fotos = os.path.join(self.pasta, "fotos")
        os.makedirs(self.fotos)
        with open(os.path.join(self.fotos, "tg_1_a.jpg"), "wb") as f:
            f.write(b"\xff\xd8conteudo-de-foto")

    def test_ciclo_completo_backup_e_restauracao(self):
        conteudo = backup.criar_backup(self.banco, self.fotos)
        manifesto = backup.verificar_backup(conteudo)
        self.assertEqual(manifesto["relatos_no_banco"], 3)
        self.assertEqual(manifesto["fotos"], 1)

        destino = os.path.join(self.pasta, "restaurado")
        backup.restaurar_backup(conteudo, destino)
        con = sqlite3.connect(os.path.join(destino, "banco", "sigweb.db"))
        self.assertEqual(con.execute("SELECT COUNT(*) FROM relatos_comunidade").fetchone()[0], 3)
        self.assertEqual(con.execute("SELECT descricao FROM relatos_comunidade WHERE id=1").fetchone()[0], "água na rua ç")
        con.close()
        with open(os.path.join(destino, "uploads", "tg_1_a.jpg"), "rb") as f:
            self.assertEqual(f.read(), b"\xff\xd8conteudo-de-foto")

    def test_arquivo_adulterado_e_recusado(self):
        conteudo = backup.criar_backup(self.banco, self.fotos)
        origem = zipfile.ZipFile(io.BytesIO(conteudo))
        adulterado = io.BytesIO()
        with zipfile.ZipFile(adulterado, "w") as z:
            for nome in origem.namelist():
                z.writestr(nome, b"FOTO TROCADA" if nome.endswith(".jpg") else origem.read(nome))
        with self.assertRaisesRegex(ValueError, "corrompido"):
            backup.verificar_backup(adulterado.getvalue())

    def test_lixo_e_manifesto_ausente_sao_recusados(self):
        with self.assertRaises(ValueError):
            backup.verificar_backup(b"isto nao e um zip")
        vazio = io.BytesIO()
        with zipfile.ZipFile(vazio, "w") as z:
            z.writestr("qualquer.txt", "x")
        with self.assertRaisesRegex(ValueError, "MANIFESTO"):
            backup.verificar_backup(vazio.getvalue())

    def test_restauracao_nao_sobrescreve_pasta_com_arquivos(self):
        conteudo = backup.criar_backup(self.banco, self.fotos)
        with self.assertRaisesRegex(ValueError, "vazia"):
            backup.restaurar_backup(conteudo, self.fotos)

    def test_caminho_malicioso_no_zip_e_recusado(self):
        manifesto = {"formato": backup.FORMATO, "criado_em": "x", "relatos_no_banco": 0, "fotos": 0,
                     "arquivos": {"../fora.txt": {"sha256": backup._sha256(b"x"), "bytes": 1}}}
        saida = io.BytesIO()
        with zipfile.ZipFile(saida, "w") as z:
            z.writestr("MANIFESTO.json", json.dumps(manifesto))
            z.writestr("../fora.txt", b"x")
        with self.assertRaisesRegex(ValueError, "inseguro"):
            backup.restaurar_backup(saida.getvalue(), os.path.join(self.pasta, "novo"))
        self.assertFalse(os.path.exists(os.path.join(self.pasta, "fora.txt")))


class TestBackupRota(BaseAPI):
    def test_rota_exige_adm_e_devolve_zip_valido(self):
        self.assertEqual(chamar("GET", "/api/adm/backup")[0], 401)
        self.assertEqual(chamar("GET", "/api/adm/backup", token="inventado")[0], 401)

        self.assertEqual(chamar("POST", "/api/webhook/relato", RELATO)[0], 201)
        token = self.entrar()
        resposta = {}
        status, _ = chamar("GET", "/api/adm/backup", token=token, resposta=resposta)
        self.assertEqual(status, 200)
        self.assertEqual(resposta["content-type"], "application/zip")
        self.assertIn("attachment", resposta["content-disposition"])
        self.assertEqual(resposta["cache-control"], "no-store")
        _, texto = chamar("GET", "/api/adm/auditoria?acao=backup", token=token)
        self.assertEqual(len(json.loads(texto)["eventos"]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
