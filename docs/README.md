# Documentação do SIGWEB / PMI-Mindu

Cada documento atende um leitor diferente. Por isso não foram fundidos.

| Para quem | Documento |
|---|---|
| Quem opera ou instala o sistema | [01_ARQUITETURA_E_MANUAL_DO_SISTEMA.md](01_ARQUITETURA_E_MANUAL_DO_SISTEMA.md) |
| Quem usa ou audita os dados | [02_DICIONARIO_DE_DADOS_E_METODOLOGIA_SIG.md](02_DICIONARIO_DE_DADOS_E_METODOLOGIA_SIG.md) |
| Ministério Público, Defesa Civil, planejamento urbano | [03_DOSSIE_TECNICO_RACISMO_AMBIENTAL.md](03_DOSSIE_TECNICO_RACISMO_AMBIENTAL.md) e o resumo [DOSSIE_TECNICO_SUMARIO.md](DOSSIE_TECNICO_SUMARIO.md) |
| Quem quer replicar o estudo | [04_PACOTE_REPLICACAO_CUSTOS_E_CONFORMIDADE.md](04_PACOTE_REPLICACAO_CUSTOS_E_CONFORMIDADE.md) |
| Quem opera o sistema (verificações, logs, backup) | [06_OPERACAO_E_DEVSECOPS.md](06_OPERACAO_E_DEVSECOPS.md) |
| Quem atualiza as fontes de dados | [05_CRONOGRAMA_ATUALIZACAO_FONTES_E_METADADOS.md](05_CRONOGRAMA_ATUALIZACAO_FONTES_E_METADADOS.md) |
| Orientador e banca | [00_DISSERTACAO_DOCUMENTACAO_COMPLETA_SIGWEB.md](00_DISSERTACAO_DOCUMENTACAO_COMPLETA_SIGWEB.md) e [RELATORIO_TECNICO_PROJETO_SIGWEB.md](RELATORIO_TECNICO_PROJETO_SIGWEB.md) |
| Quem quer entender o HAND e a troca dos valores simulados | [08_HAND_ANADEM_ANTES_E_DEPOIS.md](08_HAND_ANADEM_ANTES_E_DEPOIS.md) e [Relatorio_Implementacao_HAND.pdf](Relatorio_Implementacao_HAND.pdf) |
| Quem vai apresentar | [07_ROTEIRO_DA_BANCA.md](07_ROTEIRO_DA_BANCA.md) |

## Organização dos dados
- `data/raw/`: originais preservados. Parte fica fora do Git (ver `data/raw/README.md`).
- `data/processed/`: camadas tratadas e recortadas para a bacia.
- `data/products/`: produtos finais, com catálogo ISO 19115 e linhagem.
- `frontend/sigweb-dashboard/public/data/`: espelho dos produtos que o site publicado lê.

Os arquivos repetidos entre essas pastas fazem parte do desenho em três áreas e ocupam o espaço de uma cópia só no Git.
O teste `tests/test_dados_espelhados.py` garante que as cópias não divergem.

## Infraestrutura
- `Dockerfile` na raiz: imagem da API (a que o Render usa).
- `infra/futuro-postgis/`: modelo de banco PostgreSQL/PostGIS, ainda não usado.

## Segurança
Política, riscos, controles (ISO/IEC 27001, 27002 e 27005) e privacidade (LGPD): [seguranca/README.md](seguranca/README.md).
