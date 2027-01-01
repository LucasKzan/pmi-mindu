# SIGWEB / PMI-Mindu (v2.0)

Plataforma web de monitoramento hidrológico da sub-bacia do Igarapé do Mindu, em Manaus (AM).

Site: https://pmi-mindu.vercel.app

> **Aviso.** O SIGWEB é uma ferramenta de apoio à informação e à pesquisa. Ele não substitui os alertas oficiais da Defesa Civil (telefone 199) nem do Corpo de Bombeiros (193).

## Finalidade

O Igarapé do Mindu atravessa bairros densamente povoados de Manaus, expondo moradores a eventos de alagamento e inundação associados tanto à precipitação local quanto à elevação do Rio Negro. Na **v2.0**, a interface inicial apresenta diretamente a situação atual com o mapa ao centro, estruturada em três frentes:

1. **Situação atual.** Cota do Rio Negro, precipitação, previsão meteorológica e qualidade do ar provenientes de fontes públicas com atualização automatizada.
2. **Distribuição da exposição.** Setores de risco mapeados pelo SGB/CPRM, índice de densidade de domicílios vulneráveis e assimetrias espaciais entre os bairros e compartimentos (Alto, Médio e Baixo Curso) da sub-bacia.
3. **Ciência cidadã com curadoria.** Registros de alagamento georreferenciados enviados pela população e submetidos à verificação técnica antes de sua publicação no mapa público.

A sub-bacia possui 64,85 km², 175,3 km de drenagem mapeada, 79 setores de risco (estimativa de 29.332 moradores expostos pelo SGB) e 15.372 domicílios georreferenciados em área sujeita a inundação (espécies 1 e 2 do CNEFE/IBGE 2022).

## Funcionalidades

**Interface pública**
- Visualização integrada da situação atual (mapa interativo, setores prioritários em atenção e série horária de precipitação), com acesso lateral ao Simulador, Setores, Modelos, Relevo 3D e Dados.
- Mapa temático da sub-bacia com camadas de setores de risco, rede de drenagem, compartimentos (Alto, Médio e Baixo Curso), limites de bairros e ocorrências aprovadas.
- **Simulação de cenários:** ajuste da cota do Rio Negro e da precipitação para identificar setores em atenção e consultar a estimativa topográfica baseada no modelo HAND.
- Consulta ao diagnóstico hidrológico, prognóstico para as próximas horas e laudos técnicos dos setores de risco.
- Exploração da tela **Modelos** em quatro abas: **Exposição** (domicílios em área de inundação por setor censitário, com teste de Moran global/local e correção FDR), **Deslizamento** (suscetibilidade relativa das encostas em 5 classes, 30 m, conferida com os 61 setores do SGB), **Propostas** (Índice de Vulnerabilidade Ambiental — IVA — por microbacia, com destaque interativo das diretrizes no mapa) e **Vazões (teste)** (simulação experimental HEC-HMS sem calibração).
- Visualização na tela **Relevo 3D** (item próprio na barra lateral) com direção e acumulação de fluxo D8 sobre o modelo ANADEM 30 m.
- Extração de dados — incluindo os três modelos exploratórios (`exposicao_setores`, `suscetibilidade_deslizamento` e `iva_microbacias`) — em CSV (com colunas `latitude` e `longitude` em WGS 84), GeoJSON, Shapefile, GeoPackage ou KML, além do **complemento QGIS (`sigweb_mindu`)** na seção Dados.
- Emissão de boletim situacional em PDF.
- Registro georreferenciado de ocorrências de alagamento diretamente no mapa.
- Recebimento de alertas hidrológicos via canal público do Telegram.

**Área administrativa (`/adm`)**
- Curadoria, aprovação, rejeição e encerramento de ocorrências.
- Emissão de alertas oficiais e disparo de boletins no Telegram.
- Exportação dos registros e consulta ao histórico de auditoria.

## Arquitetura do Sistema

```
 Fontes públicas ──► API (FastAPI) ◄──► Site (Next.js + mapa Leaflet)
 ANA, CEMADEN, Open-Meteo, │   │
 INMET, NASA FIRMS, OSM    │   └──► Bot do Telegram (alertas e recebimento de relatos)
                           │
                           ├──► Banco SQLite (relatos moderados, histórico de alertas)
                           └──► Dados geográficos tratados (GeoJSON, JSON)
```

- **API (`backend/api`).** Desenvolvida em Python com FastAPI em arquitetura modular (`main.py`, `fontes.py`, `fontes_oficiais.py`, `exportacao.py`, `cache.py`, `backup.py`, `retencao.py`, `seguranca.py`). Consulta as fontes externas, executa o diagnóstico operacional, atende às requisições do frontend, persiste ocorrências em SQLite e integra-se à API do Telegram.
- **Site (`frontend/sigweb-dashboard`).** Next.js 16 e React 19, organizado em `componentes/`, `hooks/` e `lib/` dentro de `src/app/`. O mapa (Leaflet) roda numa página própria, embutida no site e controlada por mensagens entre as duas.
- **Dados (`data/`).** Três áreas: `raw` (originais preservados), `processed` (tratados e recortados para a bacia) e `products` (produtos finais, com catálogo de metadados ISO 19115 e tabela de linhagem). O site publicado lê as cópias em `frontend/sigweb-dashboard/public/data`.
- **Análises (`analysis/`).** Scripts que transformam os dados originais nos produtos finais, incluindo auditoria ISO 19115/19157, verificação WMS, modelagem HAND, atualização de fontes oficiais e processamento CEMADEN/INMET.
- **Operação e DevSecOps (`scripts/`, `.github/workflows/`, `.githooks/`, `Dockerfile`).** Imagem de deploy da API (Render), rotinas de backup e verificação de segredos, hooks locais e esteira de CI/CodeQL com Ruff, Bandit e Gitleaks.

### Ideias técnicas centrais

- **Separação entre Rio Negro e Igarapé do Mindu.** O nível do Rio Negro (estação ANA `14990000`, Porto de Manaus) é identificado separadamente do Igarapé do Mindu (sem estação fluviométrica telemétrica ativa na API ANA; resposta pluvial estimada localmente).
- **Modelo HAND.** A altura de cada ponto sobre a drenagem mais próxima (*Height Above Nearest Drainage*, produto da ANA de 30 m, com cortes de 2,0 m, 4,0 m e 6,0 m) é usada como indicador de suscetibilidade no diagnóstico e no simulador. É uma estimativa por altimetria, **não** uma modelagem hidráulica completa.
- **Dado indisponível não é inventado.** Se uma fonte externa falha, o campo aparece como "indisponível". O sistema nunca preenche com valores fixos ou aleatórios.
- **Cenário simulado é sempre identificado.** Telas e boletim avisam quando os números vêm de uma simulação, e não do tempo real.
- **Ciência cidadã com curadoria.** Todo relato entra como pendente. Uma triagem automática compara o ponto com as áreas de risco e atribui um grau de confiança, e uma pessoa decide se ele vai ao mapa.

### Fontes de dados

| Fonte | Uso |
|---|---|
| ANA (estação `14990000`) | cota do Rio Negro (Porto de Manaus — condicionante de jusante) |
| Open-Meteo e INMET | chuva, previsão e condição do tempo |
| CEMADEN | séries pluviométricas de apoio a gráficos e indicadores (timestamps convertidos de UTC para `America/Manaus`) |
| SGB/CPRM | setores de risco (Revisita 2019) e referência à carta de suscetibilidade (2024, 1:95.000) |
| IBGE (Censo 2022) | bairros, setores censitários e malhas territoriais |
| ANA (ANADEM v1, 30 m) | relevo utilizado na análise de sensibilidade do HAND e no modelo exploratório de deslizamento |
| MapBiomas | área urbanizada de 2000 a 2024 (Coleção 10) e cobertura do solo de 2025 (30 m, modelo de deslizamento) |
| Copernicus Sentinel-2 L2A | NDVI para o cálculo exploratório do IVA por microbacia (10 m) |
| MDE ALOS PALSAR | relevo e declividade para o cálculo exploratório do IVA por microbacia |
| INPE TerraBrasilis (PRODES) | camada WMS de visualização e conferência no mapa |
| NASA FIRMS (NOAA-20, VIIRS 375 m) | resumo de focos de calor apenas na API de qualidade do ar (não exibido como camada no mapa público) |
| OpenStreetMap | infraestrutura |

## Privacidade e segurança

- Relatos de moradores só entram no mapa depois de aprovados. O número de telefone nunca é guardado completo.
- Fotos enviadas pelo Telegram são conferidas, gravadas sem metadados e só ficam públicas após a aprovação.
- A área `/adm` exige senha definida no servidor e limita tentativas. Ações de moderação ficam registradas.
- Senhas e o token do bot ficam apenas em variáveis de ambiente, nunca no código.
- Verificações contínuas de código e segredos (Ruff, Bandit, Gitleaks e CodeQL), além de rotinas de backup e retenção de dados.

## Limitações

- Os resultados dependem da qualidade e da disponibilidade das fontes externas.
- Os setores de risco do SGB/CPRM são mapeamentos de suscetibilidade, não manchas observadas de eventos.
- As estimativas por altimetria não substituem estudo hidráulico nem vistoria técnica.

## Instalação e Execução Local

Requisitos: Python 3.12 e Node.js.

```powershell
# Dependências
pip install -r backend/requirements.txt
cd frontend/sigweb-dashboard; npm ci; cd ../..

# Configuração: copie backend/.env.example para backend/.env e preencha
#   SIGWEB_ADMIN_KEY   senha do /adm (mínimo de 8 caracteres)
#   TELEGRAM_BOT_TOKEN token do bot (opcional)

# Execução (ou utilize iniciar.bat)
python backend/api/main.py
npm --prefix frontend/sigweb-dashboard run dev
```

Acesse http://localhost:3000. A área restrita localiza-se em http://localhost:3000/adm.

Testes da API e dos dados (em `tests/`, 145 testes): `python -m unittest discover -s tests`. Testes do site (10 testes): `npm --prefix frontend/sigweb-dashboard test`.

## Estrutura

| Pasta / Arquivo | Conteúdo |
|---|---|
| `backend/` | API FastAPI modular (`main.py`, `fontes.py`, `fontes_oficiais.py`, `exportacao.py`, `cache.py`, `backup.py`, `retencao.py`, `seguranca.py`) |
| `frontend/sigweb-dashboard/` | site (Next.js 16 / React 19, `v2.0.0`) e mapa Leaflet |
| `data/` | dados originais (`raw`), tratados (`processed`) e produtos finais (`products`) |
| `analysis/` | scripts de processamento, auditoria ISO, WMS, HAND e chuva CEMADEN/INMET |
| `qgis/` | plugin para o QGIS: HAND em qualquer bacia, exposição e camadas do Mindu (veja `qgis/README.md`) |
| `scripts/` | backup (`backup_sigweb.py`), geração de dados do mapa, hooks e verificação de segredos |
| `tests/` | testes automatizados da API e dos dados |
| `docs/` | documentação técnica, dissertação, operação e segurança (veja `docs/README.md`) |
| `infra/` | modelo futuro de banco PostgreSQL/PostGIS (não usado hoje) |
| `.github/workflows/` | automação de CI (`ci.yml`) e análise de segurança (`codeql.yml`) |
| `.githooks/` | hooks locais de verificação antes de commit/push |
| `Dockerfile` | imagem da API utilizada no deploy (Render) |

## Documentação

O [índice da documentação](docs/README.md) indica qual documento serve a cada leitor:
- Manual de arquitetura e operação: [`01_ARQUITETURA_E_MANUAL_DO_SISTEMA.md`](docs/01_ARQUITETURA_E_MANUAL_DO_SISTEMA.md)
- Dicionário de dados e metodologia SIG: [`02_DICIONARIO_DE_DADOS_E_METODOLOGIA_SIG.md`](docs/02_DICIONARIO_DE_DADOS_E_METODOLOGIA_SIG.md)
- Dossiê técnico e pacote de replicação: [`03_DOSSIE_TECNICO_RACISMO_AMBIENTAL.md`](docs/03_DOSSIE_TECNICO_RACISMO_AMBIENTAL.md) e [`04_PACOTE_REPLICACAO_CUSTOS_E_CONFORMIDADE.md`](docs/04_PACOTE_REPLICACAO_CUSTOS_E_CONFORMIDADE.md)
- Cronograma de atualização de fontes e metadados: [`05_CRONOGRAMA_ATUALIZACAO_FONTES_E_METADADOS.md`](docs/05_CRONOGRAMA_ATUALIZACAO_FONTES_E_METADADOS.md)
- Operação e DevSecOps: [`06_OPERACAO_E_DEVSECOPS.md`](docs/06_OPERACAO_E_DEVSECOPS.md)
- Roteiro da banca e relatório técnico: [`07_ROTEIRO_DA_BANCA.md`](docs/07_ROTEIRO_DA_BANCA.md) e [`RELATORIO_TECNICO_PROJETO_SIGWEB.md`](docs/RELATORIO_TECNICO_PROJETO_SIGWEB.md)
- Modelos exploratórios (exposição, deslizamento e IVA): [`10_MODELOS_EXPLORATORIOS.md`](docs/10_MODELOS_EXPLORATORIOS.md)
- Segurança e privacidade (ISO/IEC 27001, 27002, 27005 e LGPD): [`docs/seguranca/`](docs/seguranca/README.md)

## Autoria

Adrielly Amaral e Lucas Kzan.

