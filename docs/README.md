# Documentação do SIGWEB / PMI-Mindu

Cada documento destina-se a um perfil específico de leitor, razão pela qual foram mantidos separados.

| Público-alvo | Documento |
|---|---|
| Operação e implantação do sistema | [01_ARQUITETURA_E_MANUAL_DO_SISTEMA.md](01_ARQUITETURA_E_MANUAL_DO_SISTEMA.md) |
| Uso técnico e auditoria de dados | [02_DICIONARIO_DE_DADOS_E_METODOLOGIA_SIG.md](02_DICIONARIO_DE_DADOS_E_METODOLOGIA_SIG.md) |
| Ministério Público, Defesa Civil e planejamento urbano | [03_DOSSIE_TECNICO_RACISMO_AMBIENTAL.md](03_DOSSIE_TECNICO_RACISMO_AMBIENTAL.md) e sumário executivo [DOSSIE_TECNICO_SUMARIO.md](DOSSIE_TECNICO_SUMARIO.md) |
| Replicabilidade e avaliação de custos | [04_PACOTE_REPLICACAO_CUSTOS_E_CONFORMIDADE.md](04_PACOTE_REPLICACAO_CUSTOS_E_CONFORMIDADE.md) |
| Operação, monitoramento, logs e backup | [06_OPERACAO_E_DEVSECOPS.md](06_OPERACAO_E_DEVSECOPS.md) |
| Atualização de fontes de dados e metadados | [05_CRONOGRAMA_ATUALIZACAO_FONTES_E_METADADOS.md](05_CRONOGRAMA_ATUALIZACAO_FONTES_E_METADADOS.md) |
| Orientação acadêmica e banca examinadora | [00_DISSERTACAO_DOCUMENTACAO_COMPLETA_SIGWEB.md](00_DISSERTACAO_DOCUMENTACAO_COMPLETA_SIGWEB.md) e [RELATORIO_TECNICO_PROJETO_SIGWEB.md](RELATORIO_TECNICO_PROJETO_SIGWEB.md) |
| Metodologia HAND e substituição dos valores simulados | [08_HAND_ANADEM_ANTES_E_DEPOIS.md](08_HAND_ANADEM_ANTES_E_DEPOIS.md) e [Relatorio_Implementacao_HAND.pdf](Relatorio_Implementacao_HAND.pdf) |
| Compatibilidade entre cotas e régua do Rio Negro | [09_COTAS_E_REGUA_DO_RIO_NEGRO.md](09_COTAS_E_REGUA_DO_RIO_NEGRO.md) |
| Modelos exploratórios (exposição, deslizamento e IVA) | [10_MODELOS_EXPLORATORIOS.md](10_MODELOS_EXPLORATORIOS.md) |
| Relevo 3D e análise de fluxo D8 | [12_RELEVO_3D.md](12_RELEVO_3D.md) |
| Estudo de viabilidade HEC-HMS e HEC-RAS | [13_VIABILIDADE_HEC_HMS_RAS.md](13_VIABILIDADE_HEC_HMS_RAS.md) |
| Visão consolidada do projeto em PDF | [Relatorio_Completo_SIGWEB_Mindu.pdf](Relatorio_Completo_SIGWEB_Mindu.pdf) |
| Utilização e verificação do plugin QGIS (`sigweb_mindu`) | [`../qgis/README.md`](../qgis/README.md) |
| Roteiro de apresentação para banca | [07_ROTEIRO_DA_BANCA.md](07_ROTEIRO_DA_BANCA.md) |

## Modelos exploratórios e propostas (IVA)
- **Exposição por setor censitário (Moran global e local):** `analysis/18_agrupamentos.py` → `data/products/agrupamentos_resumo.json` e `agrupamentos_setores.geojson`.
- **Suscetibilidade relativa a deslizamento, em 5 classes:** `analysis/17_suscetibilidade_encostas.py` → `data/products/suscetibilidade_deslizamento.geojson`.
- **Índice de Vulnerabilidade Ambiental (IVA) por microbacia:** `analysis/19_iva_mindu.py` → `data/products/iva_resumo.json` e `iva_microbacias.geojson`.
- Os três são resultados exploratórios, com resumo e mapa em `frontend/sigweb-dashboard/public/data/` e download na tela Dados. Método, conferência e limites: [10_MODELOS_EXPLORATORIOS.md](10_MODELOS_EXPLORATORIOS.md).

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
