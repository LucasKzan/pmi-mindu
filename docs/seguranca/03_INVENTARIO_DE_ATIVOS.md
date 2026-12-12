# Inventário e classificação de ativos (ISO/IEC 27002, 5.9 e 5.12)

## Classes
- **Pública:** pode ser divulgada.
- **Interna:** uso da equipe; divulgar causaria transtorno.
- **Restrita:** dado pessoal ou segredo; divulgar causaria dano.

## Informação

| Ativo | Onde está | Classe |
|---|---|---|
| Camadas e produtos geográficos tratados | `data/processed`, `data/products`, `public/data` | Pública |
| Acervo original dos pesquisadores | `data/raw` (fora do Git), computadores dos autores | Interna |
| Relatos aprovados (bairro, nível, descrição, local, foto) | banco SQLite, `backend/uploads` | Pública depois de aprovados |
| Relatos pendentes ou rejeitados, dígitos de telefone | banco SQLite, `backend/uploads` | Restrita |
| Identificadores do Telegram (chats e nomes) | tabela `destinos_telegram` | Restrita |
| Auditoria do ADM e logs | banco SQLite, painel do Render | Interna |
| Backups `.zip` | computador do operador | Restrita |
| Senha do ADM e token do bot | `backend/.env`, variáveis do Render | Restrita |

## Sistemas e serviços

| Ativo | Fornecedor | Se parar |
|---|---|---|
| API e banco | Render (plano gratuito, disco temporário) | sem relatos nem diagnóstico; o disco é perdido ao reiniciar |
| Site | Vercel | sem interface pública |
| Código e CI | GitHub | sem publicar mudanças; há cópia local |
| Bot e canal | Telegram | sem alertas nem relatos por mensagem |
| Fontes de dados | ANA, INMET, Open-Meteo, NASA, outras | campos aparecem como indisponíveis |
| Mapas de fundo e QR Code | ArcGIS, INPE, api.qrserver.com | mapa sem fundo ou sem QR |
| Computadores da equipe | — | ponto único para o acervo original |
