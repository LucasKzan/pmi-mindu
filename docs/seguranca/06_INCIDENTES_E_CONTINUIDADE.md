# Incidentes e continuidade (ISO/IEC 27002, 5.24 a 5.30)

## Classificação

| Gravidade | Exemplos | Prazo para agir |
|---|---|---|
| Crítica | dados de moradores expostos; alerta falso enviado; ADM invadido | imediato |
| Alta | token ou senha expostos; site ou API fora do ar em período de chuva | até 4 horas |
| Média | falha conhecida em dependência; spam de relatos | até 3 dias |

## Passos em qualquer incidente
1. **Conter:** cortar o acesso (trocar credencial, pausar o serviço).
2. **Preservar:** baixar backup e copiar os logs antes de reiniciar, porque o disco é temporário.
3. **Avaliar:** o que foi afetado, quais dados e quantas pessoas.
4. **Corrigir e recuperar.**
5. **Comunicar:** se houver risco relevante a titulares, avisar a ANPD e as pessoas afetadas (LGPD, art. 48) no prazo definido pela ANPD (hoje, 3 dias úteis; confirmar na data).
6. **Registrar:** data, o que houve, o que foi feito e o que muda para não repetir.

## Roteiros

**Token do bot ou senha expostos**
1. Token: no @BotFather, `/revoke`. Senha: definir outra em `SIGWEB_ADMIN_KEY`.
2. Atualizar a variável no Render e reiniciar (encerra as sessões do ADM).
3. Conferir `GET /api/adm/auditoria` e o canal do Telegram.
4. Remover o segredo do repositório. Apagar do histórico não basta: um segredo exposto deve ser trocado.

**Alerta falso ou indevido**
1. Encerrar o relato no `/adm` (avisa o canal).
2. Publicar a correção no canal.
3. Se veio da conta ADM, tratar como senha exposta.

**Perda do banco (reinício do provedor)**
1. `python scripts/backup_sigweb.py restaurar <arquivo.zip> --destino restaurado`
2. Repor o banco e as fotos. No plano gratuito do Render isso **não persiste** ao próximo reinício.
3. Informar o intervalo perdido.

**API ou site fora do ar numa cheia**
1. Publicar no canal que a ferramenta está indisponível e indicar a Defesa Civil (199) e os Bombeiros (193).
2. Verificar o painel do Render ou da Vercel; se uma versão nova causou a falha, voltar à anterior.

**Spam de relatos**
1. Arquivar os pendentes no `/adm`.
2. Se persistir, desativar temporariamente o envio e revisar os limites.

## Continuidade

| Item | Objetivo | Situação |
|---|---|---|
| Tempo para voltar (site e API) | 1 dia | republicar a partir do GitHub |
| Perda máxima de relatos | 7 dias | depende de baixar o backup semanalmente, o que começa quando o sistema estiver em uso |
| Acervo original | nenhuma perda | manter segunda cópia fora do computador; conferir com `data/raw/MANIFESTO_SHA256.txt` |

**Exercício:** uma vez por ano, restaurar um backup real em pasta vazia e anotar o resultado.
