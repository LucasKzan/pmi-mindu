#!/usr/bin/env python3
"""Backup e restauração do SIGWEB (banco SQLite e fotos dos relatos).

  python scripts/backup_sigweb.py baixar --url https://pmi-mindu-backend.onrender.com --saida backups
  python scripts/backup_sigweb.py verificar backups/sigweb_backup_20261211_210000.zip
  python scripts/backup_sigweb.py restaurar backups/sigweb_backup_20261211_210000.zip --destino restaurado

A senha do ADM é pedida no terminal (não aparece na tela e não vai para o histórico de comandos).
O .zip contém dados de moradores: guarde em local privado, nunca no repositório.
"""
import argparse
import getpass
import json
import os
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend", "api"))
from backup import restaurar_backup, verificar_backup  # noqa: E402


def _pedido(url, corpo=None, token=None, metodo="GET"):
    cabecalhos = {"User-Agent": "sigweb-backup/1.0"}
    dados = None
    if corpo is not None:
        dados = json.dumps(corpo).encode()
        cabecalhos["Content-Type"] = "application/json"
    if token:
        cabecalhos["Authorization"] = f"Bearer {token}"
    return urllib.request.Request(url, data=dados, headers=cabecalhos, method=metodo)


def baixar(args):
    base = args.url.rstrip("/")
    if not base.startswith(("https://", "http://localhost", "http://127.0.0.1")):
        sys.exit("Use https:// (ou localhost): a senha não deve trafegar sem criptografia.")
    senha = getpass.getpass("Senha do ADM: ")
    try:
        with urllib.request.urlopen(_pedido(f"{base}/api/adm/auth/login", {"senha": senha}, metodo="POST"), timeout=90) as r:
            token = json.loads(r.read())["token"]
        with urllib.request.urlopen(_pedido(f"{base}/api/adm/backup", token=token), timeout=300) as r:
            conteudo = r.read()
            nome = r.headers.get_filename() or "sigweb_backup.zip"
    except urllib.error.HTTPError as erro:
        sys.exit(f"O servidor recusou (HTTP {erro.code}). Confira a senha e o endereço.")
    manifesto = verificar_backup(conteudo)
    os.makedirs(args.saida, exist_ok=True)
    caminho = os.path.join(args.saida, os.path.basename(nome))
    with open(caminho, "wb") as f:
        f.write(conteudo)
    print(f"Backup salvo e conferido: {caminho}")
    print(f"  relatos: {manifesto['relatos_no_banco']} | fotos: {manifesto['fotos']} | criado em {manifesto['criado_em']}")


def verificar(args):
    with open(args.arquivo, "rb") as f:
        manifesto = verificar_backup(f.read())
    print(f"OK: {len(manifesto['arquivos'])} arquivos conferidos (SHA-256). Relatos: {manifesto['relatos_no_banco']}.")


def restaurar(args):
    with open(args.arquivo, "rb") as f:
        manifesto = restaurar_backup(f.read(), args.destino)
    print(f"Restaurado em {args.destino}: banco em banco/sigweb.db e {manifesto['fotos']} foto(s) em uploads/.")
    print("Para usar: copie o banco para onde DATABASE_URL aponta e as fotos para backend/uploads/.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="comando", required=True)
    b = sub.add_parser("baixar", help="baixa um backup do servidor")
    b.add_argument("--url", required=True)
    b.add_argument("--saida", default="backups")
    b.set_defaults(funcao=baixar)
    v = sub.add_parser("verificar", help="confere a integridade de um backup")
    v.add_argument("arquivo")
    v.set_defaults(funcao=verificar)
    r = sub.add_parser("restaurar", help="restaura em uma pasta vazia")
    r.add_argument("arquivo")
    r.add_argument("--destino", required=True)
    r.set_defaults(funcao=restaurar)
    args = p.parse_args()
    try:
        args.funcao(args)
    except ValueError as erro:
        sys.exit(f"ERRO: {erro}")


if __name__ == "__main__":
    main()
