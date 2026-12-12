# Gestão de riscos (ISO/IEC 27005; 27001, 6.1)

## Método
1. Identificar: o que pode acontecer, com qual ativo e por qual causa.
2. Avaliar: **probabilidade** (1 a 5) × **impacto** (1 a 5).
3. Tratar: reduzir, evitar, transferir ou aceitar.
4. Reavaliar o que sobra (risco residual) e revisar.

| Nota | Probabilidade | Impacto |
|---|---|---|
| 1 | muito improvável | incômodo passageiro |
| 2 | improvável | falha limitada, corrigida no dia |
| 3 | possível | perda parcial de dados ou serviço |
| 4 | provável | exposição de dados pessoais ou informação errada ao público |
| 5 | quase certa | dano a pessoas (alerta falso ou omitido, vazamento amplo) |

| Resultado | Nível | Decisão |
|---|---|---|
| 15 a 25 | Alto | tratar antes de publicar |
| 8 a 14 | Médio | tratar no cronograma ou aceitar por escrito |
| 1 a 6 | Baixo | aceitar e acompanhar |

## Resumo por tema

| Tema | Principais controles existentes |
|---|---|
| Vazamento de segredo | variáveis de ambiente, gitleaks no CI, *push protection*, sem senha padrão |
| Relato falso gerar alerta | moderação humana, limite de envios, validação de coordenadas |
| Perda de relatos | backup com restauração verificada (execução manual) |
| Exposição de foto ou localização | foto privada até aprovar, metadados removidos, retenção de 1 ano |
| Invasão do ADM | limite de tentativas, sessão de 8 h, auditoria |
| Ataque pela interface | escape de textos, lista de origens, cabeçalhos de segurança |
| Falha em dependência | pip-audit, npm audit, Dependabot, CodeQL |
| Indisponibilidade numa cheia | aviso de que não é canal oficial; rota de saúde |
| Dado externo errado ou antigo | data e fonte exibidas; "indisponível" quando falha |

O registro com cada risco, nota, responsável e pendência é mantido pela equipe **fora do repositório** (`docs/seguranca/privado/`, ignorado pelo Git).
