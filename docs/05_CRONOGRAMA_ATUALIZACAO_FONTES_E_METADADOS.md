# 🗓️ Cronograma de Atualização das Fontes de Dados e Funções — PMI-Mindu

> **Autores:** Adrielly Amaral & Lucas Kzan  
> **Objetivo:** Alinhar integralmente as fontes de dados, ingestões, nomenclaturas da plataforma e registros de metadados do **SIGWEB / PMI-Mindu** às diretrizes oficiais das 8 instituições provedoras.

---

## 1. Regra Geral de Organização e Metadados da Base (Obrigatório para Todas as Camadas)

Cada camada incorporada ao projeto deve preservar o **arquivo original intacto** em `data/raw/<subpasta_provedor>/` e gerar **cópia recortada para a Bacia do Mindu** em `data/processed/`, registrando obrigatoriamente no catálogo (`data/products/catalogo_metadados_iso19115.json`):

1. **Instituição** (ex.: ANA, SGB/CPRM, IBGE, MapBiomas, CEMADEN, INMET, Defesa Civil)
2. **Produto** (nome oficial completo do conjunto de dados)
3. **Versão ou Ano** (ex.: BHO6, Revisita 2019, Carta 2024, Censo 2022, Coleção MapBiomas)
4. **Data de Acesso** (`AAAA-MM-DD`)
5. **Sistema de Referência de Coordenadas (SRC)** (ex.: SIRGAS 2000 `EPSG:4674` / UTM 20S `EPSG:31980` / WGS 84 `EPSG:4326`)
6. **Tratamentos Realizados** (reprojeção, recorte pelo limite da bacia, limpeza topológica, conversão UTC → `America/Manaus UTC-4`, separação por processo, etc.)

---

## 2. Cronograma de Execução em 4 Fases

### Fase 1 — Ajustes Imediatos na Plataforma e Identificação de Estações *(Concluído)*
* **Item 2 (ANA — Nível dos Rios):** Separação explícita na API (`/api/hidrologia/tempo-real`) e no painel web (`Instrument Cluster` e Diagnóstico) entre:
  * **Nível medido no Rio Negro:** `Estação ANA 14990000 — Porto de Manaus` (condicionante de jusante / remanso no Baixo Curso).
  * **Igarapé do Mindu:** Identificado separadamente (`SEM_ESTACAO_ANA_ATIVA — Calha do Igarapé do Mindu`), sinalizando que não há régua fluviométrica telemétrica contínua publicada pela API ANA e que a sobreelevação exibida decorre de estimativa pluviométrica local.
* **Itens 4 e 8 (Distinções Metodológicas no Data Hub):** Inclusão de avisos explícitos no painel diferenciando:
  * **Setores de Risco SGB (2019)** vs. **Carta de Suscetibilidade SGB (2024, 1:95.000)** — nenhum deles representa mancha de inundação observada.
  * **Séries de Chuva (CEMADEN/INMET/Open-Meteo)** — alimentam gráficos e indicadores; não são polígonos de inundação (com alerta sobre dados brutos CEMADEN em UTC).
* **Estrutura de Ingestão:** Criação do script base `analysis/12_atualizar_fontes_oficiais_pmi_mindu.py` e das subpastas padronizadas em `data/raw/`.

---

### Fase 2 — Aquisição Manual e Incorporação Vetorial Oficial *(Semana 1)*
> *Nota:* Como alguns portais bloqueiam download automatizado ou exigem seleção interativa, os pacotes abaixo devem ser baixados manualmente e depositados nas respectivas pastas em `data/raw/`.

| Ordem | Fonte / Item | Ação de Download Manual & Link Oficial | Destino em `data/raw/` | Tratamento no QGIS / Python |
| :--- | :--- | :--- | :--- | :--- |
| **2.1** | **ANA — BHO6 (Item 1)** | Portal de Metadados Geoespaciais da ANA: https://metadados.snirh.gov.br/geonetwork/srv/por/catalog.search#/home → buscar *"Base Hidrográfica Ottocodificada Multiescalas"* (`BHO6`). Baixar `.gpkg` ou `.shp` (trechos de drenagem, áreas de contribuição e cursos d'água com códigos Otto). | `data/raw/ana_bho6/` | Selecionar/recortar pela região da Bacia do Mindu; preservar códigos Otto e conexões topológicas; exportar para `data/processed/`. |
| **2.2** | **SGB — Setores de Risco (Item 3)** | RIGEO SGB (Revisita 2019): https://rigeo.sgb.gov.br/items/dfd98b14-b4ad-442c-b8a2-6f96c739cf4c → pacote vetorial `sig_manaus_am_risco_revisita_2019.zip` (~1,65 MB). Complementar: Geoportal de Prevenção de Desastres (https://geoportal.sgb.gov.br/desastres/). | `data/raw/sgb_risco_2019/` | Conferir atributos para separar **inundação**, **movimentos de massa** e **outros processos**; recortar para o Mindu. |
| **2.3** | **SGB — Carta de Suscetibilidade (Item 4)** | RIGEO SGB (2024): https://rigeo.sgb.gov.br/items/ad6073c7-b0ca-4b34-8be8-f8d17b493283 → pacote vetorial `manaus_am_suscetibilidade.zip` (~1,27 GB, escala 1:95.000). | `data/raw/sgb_suscetibilidade_2024/` | Recortar para o Mindu mantendo distinção rígida em relação aos setores de risco (nunca rotular como mancha observada de evento). |
| **2.4** | **IBGE — Setores e Bairros (Item 7)** | Diretório oficial Censo 2022 UF: https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_de_setores_censitarios__divisoes_intramunicipais/censo_2022/setores/shp/UF/ (`AM_setores_CD2022.zip`) e Portal de Malhas/Bairros: https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais/26565-malh | `data/raw/ibge_cd2022/` | Filtrar Manaus, intersectar com a bacia do Mindu e associar tabelas de população/domicílios pelos códigos geográficos (`CD_SETOR` / `CD_BAIRRO`). |

---

### Fase 3 — Dados Ambientais, Pluviométricos e Histórico de Desastres *(Semana 2)*

| Ordem | Fonte / Item | Procedimento de Obtenção & Link Oficial | Destino em `data/raw/` | Tratamento e Regra na Plataforma |
| :--- | :--- | :--- | :--- | :--- |
| **3.1** | **MapBiomas via GEE (Item 6)** | Downloads: https://brasil.mapbiomas.org/downloads/ • Exportação recortada via GEE (GeoTIFF): https://brasil.mapbiomas.org/downloads/baixe-mapas-recortados-geotiff-via-google-earth-engine/ • Plataforma de mapas: https://plataforma.brasil.mapbiomas.org/ | `data/raw/mapbiomas_gee/` | Recortar raster pelo limite do Mindu no GEE antes de qualquer vetorização; calcular áreas urbanizadas, vegetação, corpos d'água e transições. |
| **3.2** | **CEMADEN & INMET (Item 8)** | **CEMADEN:** Mapa interativo e dados de chuva: https://www2.cemaden.gov.br/mapainterativo/<br>**INMET:** BDMEP — dados meteorológicos históricos: https://bdmep.inmet.gov.br/ | `data/raw/chuva_cemaden_inmet/` | Converter timestamps brutos do CEMADEN de **UTC para `America/Manaus (UTC-4)`**; conferir inconsistências antes de alimentar gráficos e indicadores. |
| **3.3** | **ANA — HidroWeb / API (Item 2)** | Séries históricas: https://www.snirh.gov.br/hidroweb/serieshistoricas • Monitoramento telemétrico: https://www.snirh.gov.br/hidrotelemetria/Default.html • Acesso à API: https://www.snirh.gov.br/hidroweb/acesso-api | `data/raw/ana_hidroweb/` | Se nova estação no Mindu for obtida, cadastrá-la em `estacoes_monitoramento.igarape_mindu` mantendo seu código e nome distintos da estação `14990000` (Rio Negro). |

---

### Fase 4 — Solicitação Institucional (LAI) e Integração Final *(Semana 3–4)*

1. **Defesa Civil Municipal & Atlas Digital (Item 5):**
   * Protocolar solicitação via **SIC Prefeitura de Manaus / Fala.BR** (https://www.manaus.am.gov.br/cgm/sic/) com o texto padrão oficial solicitando registros georreferenciados (`.shp`, `.gpkg`, `.geojson` ou `.csv` com coordenadas) de inundações, alagamentos e enxurradas na bacia do Mindu, com metadados e sem dados pessoais.
   * Consultar o **Atlas Digital de Desastres** (https://atlasdigital.mdr.gov.br/paginas/mapa-interativo.xhtml) apenas para **contextualização histórica municipal**, mantendo aviso metodológico de que seus registros não possuem precisão espacial intrabacia.
2. **Atualização do Mapa e Boletins:**
   * Rodar `python analysis/12_atualizar_fontes_oficiais_pmi_mindu.py` e `python analysis/09_auditoria_iso19115_e_linhagem.py`.
   * Garantir que cada camada no mapa e cada boletim em PDF exiba a fonte, ano/versão e código da estação correspondente.
   * Executar a suíte `python tests/test_validacao_tecnica_pmi_mindu.py` para validar integridade antes do deploy.
