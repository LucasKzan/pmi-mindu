"""Backup e restauração do banco SQLite e das fotos dos relatos.

O backup é um .zip com: banco (cópia consistente, feita pela API de backup do SQLite, segura
mesmo com a API em uso), fotos e um MANIFESTO.json com o SHA-256 de cada arquivo.
A restauração confere esses SHA-256 antes de gravar qualquer coisa.

Atenção (LGPD): o .zip contém dados de moradores (bairro, descrição, últimos dígitos do telefone, fotos).
Guarde em local privado e restrito, nunca em repositório público.
"""
import hashlib
import io
import json
import os
import sqlite3
import tempfile
import time
import zipfile

FORMATO = "sigweb-backup-1"
NOME_BANCO = "banco/sigweb.db"
PASTA_FOTOS = "uploads/"


def _sha256(dados: bytes) -> str:
    return hashlib.sha256(dados).hexdigest()


def _copia_consistente_do_banco(caminho_banco: str) -> bytes:
    origem = sqlite3.connect(caminho_banco)
    with tempfile.TemporaryDirectory() as pasta:
        destino_caminho = os.path.join(pasta, "copia.db")
        destino = sqlite3.connect(destino_caminho)
        try:
            origem.backup(destino)
        finally:
            destino.close()
            origem.close()
        with open(destino_caminho, "rb") as f:
            return f.read()


def contar_relatos(dados_banco: bytes) -> int:
    with tempfile.TemporaryDirectory() as pasta:
        caminho = os.path.join(pasta, "c.db")
        with open(caminho, "wb") as f:
            f.write(dados_banco)
        con = sqlite3.connect(caminho)
        try:
            return con.execute("SELECT COUNT(*) FROM relatos_comunidade").fetchone()[0]
        finally:
            con.close()


def criar_backup(caminho_banco: str, pasta_fotos: str) -> bytes:
    """Devolve o conteúdo de um .zip de backup."""
    banco = _copia_consistente_do_banco(caminho_banco)
    arquivos = {NOME_BANCO: banco}
    if os.path.isdir(pasta_fotos):
        for nome in sorted(os.listdir(pasta_fotos)):
            caminho = os.path.join(pasta_fotos, nome)
            if os.path.isfile(caminho) and not nome.startswith("."):
                with open(caminho, "rb") as f:
                    arquivos[PASTA_FOTOS + nome] = f.read()
    manifesto = {
        "formato": FORMATO,
        "criado_em": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "relatos_no_banco": contar_relatos(banco),
        "fotos": sum(1 for n in arquivos if n.startswith(PASTA_FOTOS)),
        "arquivos": {nome: {"sha256": _sha256(d), "bytes": len(d)} for nome, d in arquivos.items()},
    }
    saida = io.BytesIO()
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("MANIFESTO.json", json.dumps(manifesto, ensure_ascii=False, indent=2))
        for nome, dados in arquivos.items():
            z.writestr(nome, dados)
    return saida.getvalue()


def verificar_backup(conteudo_zip: bytes) -> dict:
    """Confere formato e SHA-256 de cada arquivo. Devolve o manifesto ou levanta ValueError."""
    try:
        z = zipfile.ZipFile(io.BytesIO(conteudo_zip))
    except zipfile.BadZipFile as erro:
        raise ValueError("Arquivo não é um .zip válido") from erro
    with z:
        if "MANIFESTO.json" not in z.namelist():
            raise ValueError("Backup sem MANIFESTO.json")
        manifesto = json.loads(z.read("MANIFESTO.json"))
        if manifesto.get("formato") != FORMATO:
            raise ValueError("Formato de backup desconhecido")
        for nome, info in manifesto["arquivos"].items():
            if nome not in z.namelist():
                raise ValueError(f"Arquivo ausente no backup: {nome}")
            if _sha256(z.read(nome)) != info["sha256"]:
                raise ValueError(f"Arquivo corrompido ou alterado: {nome}")
    return manifesto


def restaurar_backup(conteudo_zip: bytes, pasta_destino: str) -> dict:
    """Restaura em uma pasta NOVA ou vazia (nunca sobrescreve): devolve o manifesto."""
    manifesto = verificar_backup(conteudo_zip)
    if os.path.isdir(pasta_destino) and os.listdir(pasta_destino):
        raise ValueError("A pasta de destino precisa estar vazia: nada foi restaurado")
    os.makedirs(pasta_destino, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(conteudo_zip)) as z:
        for nome in manifesto["arquivos"]:
            alvo = os.path.normpath(os.path.join(pasta_destino, nome))
            if not alvo.startswith(os.path.normpath(pasta_destino) + os.sep):
                raise ValueError(f"Caminho inseguro no backup: {nome}")
            os.makedirs(os.path.dirname(alvo), exist_ok=True)
            with open(alvo, "wb") as f:
                f.write(z.read(nome))
    return manifesto
