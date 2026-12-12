# Operação e DevSecOps

Como o projeto se mantém seguro e no ar. Complementa o manual em `01_ARQUITETURA_E_MANUAL_DO_SISTEMA.md`.

## 1. Verificações automáticas (GitHub Actions)

A cada envio à `main` e a cada pull request, o arquivo `.github/workflows/ci.yml` roda:

| Verificação | Ferramenta | O que pega |
|---|---|---|
| Qualidade do Python | `ruff` (regras em `ruff.toml`) | erros de lógica e armadilhas comuns |
| Segurança do código Python | `bandit` (regras em `.bandit`), severidade média ou alta | SQL montado por texto, XML inseguro, etc. |
| Vulnerabilidades em dependências Python | `pip-audit` | pacotes com falha conhecida |
| Testes da API | `unittest` | comportamento e regras de segurança |
| Lint e build do site | `npm run lint`, `npm run build` | erros de código e de compilação |
| Vulnerabilidades em dependências do site | `npm audit --omit=dev` | pacotes com falha conhecida (alta ou crítica) |
| Segredos no histórico | `gitleaks` (regras em `.gitleaks.toml`) | tokens, senhas e chaves enviados ao Git |

Além disso, o `codeql.yml` faz análise estática do GitHub (Python e JavaScript) a cada envio e toda segunda-feira, e o `dependabot.yml` abre pull requests semanais quando uma dependência tem versão nova ou falha de segurança.

### Rodar as mesmas verificações no seu computador

```powershell
pip install ruff bandit pip-audit
python -m ruff check backend tests
python -m bandit -r backend/api -ll -c .bandit
python -m pip_audit -r backend/requirements.txt
python -m unittest discover -s tests
```

### Hook local contra segredos
`scripts/verificar_segredos.py` impede o commit se houver token do Telegram, chave privada, `.env`, banco ou fotos de moradores preparados para envio. Ativar uma vez por computador:

```powershell
./scripts/instalar_hooks.ps1
```

O hook é a primeira barreira; o `gitleaks` do CI é a segunda.

## 2. Proteção da branch `main` (feita no site do GitHub)

Em **Settings → Branches → Add branch ruleset** (ou *Branch protection rule*) para `main`:

1. Exigir *status checks* antes do merge: `API (testes, qualidade, segurança)`, `Site (lint, build, auditoria)` e `Busca por segredos no histórico`.
2. Bloquear *force push* e a exclusão da branch.
3. Exigir pull request antes do merge (opcional, recomendado se houver mais de uma pessoa).

Em **Settings → Code security**: ativar *Dependabot alerts*, *Dependabot security updates*, *Secret scanning* e *Push protection*.

## 3. Disponibilidade

- `GET /api/saude` responde `{"status":"ok"}` sem consultar banco nem fontes externas. O `HEALTHCHECK` do Docker o usa.
- Monitor externo gratuito (por exemplo UptimeRobot): criar um monitor HTTP em `https://pmi-mindu-backend.onrender.com/api/saude` a cada 5 minutos. Isso avisa por e-mail se a API cair e, no plano gratuito do Render, evita que ela adormeça.

## 4. Logs

Cada linha é um JSON, o que facilita busca no painel do Render.

```json
{"hora": "2026-12-11T21:27:01-0400", "nivel": "INFO", "mensagem": "requisicao", "metodo": "POST", "caminho": "/api/webhook/relato", "status": 201, "ms": 7, "ip": "203.0.113.0"}
```

- O caminho vai **sem a query** (ela pode carregar links assinados de fotos).
- O IP sai com o último trecho zerado, porque o IP completo é dado pessoal (LGPD).
- Nunca são registrados senhas, tokens, descrições de relatos nem telefones.
- `LOG_LEVEL` (padrão `INFO`) muda o nível. As chamadas de `/api/saude` só aparecem em `DEBUG`.

## 5. Auditoria do ADM

A tabela `auditoria_adm` registra login (aceito e recusado), moderação, aprovação em lote, publicação direta, arquivamento em massa, exportação, configuração do Telegram, disparo de boletim e backup.

Consulta (exige login do ADM): `GET /api/adm/auditoria?limite=100&acao=LOGIN`. O IP sai mascarado.

## 6. Backup e restauração

**Por que importa:** no plano gratuito do Render o disco é apagado a cada reinício, então os relatos e as fotos são perdidos se não houver cópia.

Baixar um backup (a senha é pedida no terminal, sem aparecer):

```powershell
python scripts/backup_sigweb.py baixar --url https://pmi-mindu-backend.onrender.com --saida backups
```

Conferir a integridade e restaurar numa pasta vazia:

```powershell
python scripts/backup_sigweb.py verificar backups/sigweb_backup_AAAAMMDD_HHMMSS.zip
python scripts/backup_sigweb.py restaurar backups/sigweb_backup_AAAAMMDD_HHMMSS.zip --destino restaurado
```

O `.zip` contém o banco (cópia consistente, feita pelo próprio SQLite) e as fotos, com o SHA-256 de cada arquivo. A restauração confere esses valores antes de gravar e nunca sobrescreve uma pasta que já tenha arquivos.

**Cuidados**
- O backup tem dados de moradores (bairro, descrição, últimos 4 dígitos do telefone, fotos): guarde em pasta privada ou drive restrito. A pasta `backups/` está no `.gitignore`.
- Sugestão de rotina: baixar após cada evento de chuva forte e, no mínimo, uma vez por semana. O teste de restauração é automatizado em `tests/test_backup.py`.
- A solução definitiva é um banco que persista (disco do Render pago ou PostgreSQL gerenciado). Está fora desta fase.
