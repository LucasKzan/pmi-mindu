#!/usr/bin/env python3
"""Barra o commit se o que foi preparado (staged) contém segredo ou arquivo que não deve ir ao Git.

Uso: instalado como hook pré-commit por `scripts/instalar_hooks.ps1`.
Não substitui o gitleaks do CI: é a primeira barreira, antes de o segredo sair do computador.
"""
import re
import subprocess
import sys

ARQUIVOS_PROIBIDOS = [
    (re.compile(r"(^|/)\.env($|\.(?!example$))"), "arquivo .env (guarda senhas)"),
    (re.compile(r"\.(db|sqlite3?)$"), "banco de dados local"),
    (re.compile(r"(^|/)backend/uploads/"), "fotos de moradores"),
    (re.compile(r"\.(pem|key|p12|pfx)$"), "chave privada ou certificado"),
]

PADROES = [
    (re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b"), "token de bot do Telegram"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "chave privada"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"), "token do GitHub"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "chave de acesso AWS"),
    (re.compile(r"(?i)\b(SIGWEB_ADMIN_KEY|TELEGRAM_BOT_TOKEN|SECRET|PASSWORD|SENHA)\s*=\s*[\"']?(?!sua_|<|\s|$|[\"'])[^\s\"']{8,}"),
     "senha ou token atribuído a variável"),
]

IGNORAR_CONTEUDO = ("scripts/verificar_segredos.py", ".gitleaks.toml", "tests/")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout


def main():
    achados = []
    for linha in git("diff", "--cached", "--name-status", "--diff-filter=AM").splitlines():
        _, _, nome = linha.partition("\t")
        for regex, motivo in ARQUIVOS_PROIBIDOS:
            if regex.search(nome):
                achados.append(f"{nome}: {motivo}")

    arquivo_atual = ""
    for linha in git("diff", "--cached", "-U0", "--no-color").splitlines():
        if linha.startswith("+++ b/"):
            arquivo_atual = linha[6:]
            continue
        if not linha.startswith("+") or linha.startswith("+++"):
            continue
        if arquivo_atual.endswith(IGNORAR_CONTEUDO) or arquivo_atual.startswith(IGNORAR_CONTEUDO):
            continue
        for regex, motivo in PADROES:
            if regex.search(linha):
                achados.append(f"{arquivo_atual}: possível {motivo}")
                break

    if achados:
        print("COMMIT BLOQUEADO: possível segredo ou arquivo sensível preparado para envio.\n", file=sys.stderr)
        for item in sorted(set(achados)):
            print(f"  - {item}", file=sys.stderr)
        print("\nRemova do commit (git restore --staged <arquivo>) ou mova o valor para backend/.env.", file=sys.stderr)
        print("Se for um falso positivo, avise para ajustar a regra; não use --no-verify.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
