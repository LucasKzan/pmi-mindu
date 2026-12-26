# 🎓 Dossiê Técnico e Metodológico do SIGWEB / PMI-Mindu para a Dissertação de Mestrado

**Projeto:** Sistema de Informações Geográficas e Monitoramento Hidrológico em Tempo Real da Sub-Bacia do Igarapé do Mindu (`SIGWEB / PMI - MINDU`)  
**Município / UF:** Manaus — Amazonas, Brasil  
**Autores da Pesquisa:** Adrielly Amaral & Lucas Kzan  
**Instituição / Programa:** Programa de Pós-Graduação (Mestrado)  
**Data de Consolidação:** Novembro de 2026  
**Finalidade Deste Documento:** Registro técnico unificado, arquitetural e metodológico para suporte integral à redação da dissertação de mestrado, cobrindo as Seções 5.3 a 5.10 das diretrizes científicas.

---

## Sumário
1. [Concepção e Objetivos do SIGWEB / PMI-Mindu](#1-concepção-e-objetivos-do-sigweb--pmi-mindu)
2. [Arquitetura de Software e Engenharia de Sistemas](#2-arquitetura-de-software-e-engenharia-de-sistemas)
3. [Linguagens de Programação, Frameworks e Bibliotecas](#3-linguagens-de-programação-frameworks-e-bibliotecas)
4. [Especificações Cartográficas e Dicionário de Dados Geoespaciais](#4-especificações-cartográficas-e-dicionário-de-dados-geoespaciais)
5. [Diretrizes Metodológicas da Dissertação (Conformidade com Seções 5.3 a 5.10)](#5-diretrizes-metodológicas-da-dissertação-conformidade-com-seções-53-a-510)
   - [5.3 Fontes, Organização dos Dados e Três Áreas de Armazenamento](#53-fontes-organização-dos-dados-e-três-áreas-de-armazenamento)
   - [5.4 Integração WMS e Serviços Remotos](#54-integração-wms-e-serviços-remotos)
   - [5.5 Diagnóstico de Uso do Solo (Random Forest no Google Earth Engine)](#55-diagnóstico-de-uso-do-solo-random-forest-no-google-earth-engine)
   - [5.6 Modelagem da Bacia e Modelo HAND](#56-modelagem-da-bacia-e-modelo-hand)
   - [5.7 Protocolo de Avaliação e Registro do Uso de IA](#57-protocolo-de-avaliação-e-registro-do-uso-de-ia)
   - [5.8 Pacote de Replicação e Quadro Discriminado de Custos](#58-pacote-de-replicação-e-quadro-discriminado-de-custos)
   - [5.9 e 5.10 Análise Crítica, Gestão de Incertezas e Riscos](#59-e-510-análise-crítica-gestão-de-incertezas-e-riscos)
6. [Dossiê Científico: Racismo Ambiental, Saneamento e Supressão Vegetal](#6-dossiê-científico-racismo-ambiental-saneamento-e-supressão-vegetal)
7. [Resultados das Auditorias Automatizadas e Suíte de Testes Técnicos](#7-resultados-das-auditorias-automatizadas-e-suíte-de-testes-técnicos)
8. [Estrutura de Arquivos e Roteiro de Reprodução Local](#8-estrutura-de-arquivos-e-roteiro-de-reprodução-local)
9. [Referências dos Modelos Exploratórios](#9-referências-dos-modelos-exploratórios)

---

## 1. Concepção e Objetivos do SIGWEB / PMI-Mindu

O **SIGWEB / PMI - MINDU** é uma infraestrutura computacional híbrida que integra **Geoprocessamento (GIS)**, **Telemetria Hidrometeorológica em Tempo Real**, **Ciência Cidadã Geoespacial** e **Comunicação Comunitária Instantânea via Telegram**.

### 1.1. Objeto de Estudo
A plataforma tem como recorte territorial a **Sub-Bacia Hidrográfica do Igarapé do Mindu (64,85 km²)**, localizada na malha urbana de Manaus-AM. A bacia abrange desde áreas de cabeceira com forte pressão de expansão urbana até o exutório no Rio Negro, concentrando pontos críticos de alagamentos pluviais (enxurradas rápidas decorrentes de impermeabilização) e inundações graduais (influenciadas pelo efeito de remanso do Rio Negro durante o período da cheia amazônica).

### 1.2. Paradigma de Dupla Visão (*Two-Tier Architecture*)
Para separar os requisitos de usabilidade do cidadão comum das demandas analíticas de auditoria da Defesa Civil e pesquisadores, o sistema foi desenhado com duas interfaces operacionais independentes:
1. **Visão Pública da Sociedade (`/`):**
   - Interface com foco exclusivo no mapa (*Map-First*), rápida e sem poluição visual.
   - Barra executiva superior unificada com indicadores de telemetria ao vivo (cota atual do Rio Negro, temperatura, chuva instantânea, previsão 24h, domicílios vulneráveis e status do sistema).
   - Exibição estrita de focos de alagamento com status **`APROVADO`** (homologados pela curadoria).
   - Canal público de alertas no Telegram com ingresso imediato via **QR Code** (zero cadastro de número telefônico, atendendo à LGPD).
   - Geração *client-side* de Boletim Situacional Oficial em PDF.
2. **Sala de Curadoria e Comando Administrativo (`/adm`):**
   - Acesso restrito protegido por autenticação.
   - Mapa de auditoria espacial cruzando relatos **`PENDENTES`** (amarelos) e **`APROVADOS`** (vermelhos) com as manchas de risco oficial do SGB/CPRM e altimetria.
   - Fila de moderação assistida por *Score de Veracidade Geoespacial (IA/SIG)*, aprovação individual ou em lote de relatos com alta confiabilidade.
   - Lançamento prioritário direto da Defesa Civil (sem passar por fila).
   - Módulo de encerramento de ocorrências (remove o pino do mapa e transmite aviso de normalização no canal).
   - Editor de templates de mensagens com prévia em tempo real e exportação do banco em `.CSV` (Excel PT-BR) e `.GeoJSON` (QGIS/ArcGIS).

---

## 2. Arquitetura de Software e Engenharia de Sistemas

O sistema adota o padrão de **arquitetura desacoplada** entre cliente e servidor, viabilizando escalabilidade, facilidade de manutenção e interoperabilidade OGC:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   CLIENTE / NAVEGADOR (FRONTEND)                       │
│  ┌────────────────────────┐         ┌───────────────────────────────┐  │
│  │ Dashboard Next.js 16   │ ◄──────►│ Motor Cartográfico Leaflet.js │  │
│  │ (React 19 + Tailwind)  │ postMsg │ (mapa_oficial.html - iframe)  │  │
│  └───────────┬────────────┘         └───────────────┬───────────────┘  │
└──────────────┼──────────────────────────────────────┼──────────────────┘
               │ HTTP REST (JSON)                     │ GeoJSON / WMS
               ▼                                      ▼
┌────────────────────────────────────────────────────────────────────────┐
│                   SERVIDOR DE APLICAÇÃO (BACKEND)                      │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │ FastAPI (Python 3.12) + Servidor ASGI Uvicorn                     │  │
│  ├──────────────────────────────────────────────────────────────────┤  │
│  │ • Roteamento e Endpoints REST (/api/hidrologia, /api/hub, etc.) │  │
│  │ • Motor Geoespacial: GeoPandas, Shapely, PyProj, PyOGRIO         │  │
│  │ • Poller Assíncrono Telegram Bot API (Recebimento de Fotos/GPS)  │  │
│  │ • Data Hub On-the-Fly (.CSV, .GeoJSON, .GPKG, .SHP, .KML)       │  │
│  │ • ORM SQLAlchemy com SQLite local (pronto para PostgreSQL)       │  │
│  └──────────────────────────────────┬───────────────────────────────┘  │
└─────────────────────────────────────┼──────────────────────────────────┘
                                      │
               ┌──────────────────────┼──────────────────────┐
               ▼                      ▼                      ▼
┌──────────────────────────┐ ┌──────────────────┐ ┌──────────────────────┐
│ WEBSERVICES EM TEMPO REAL│ │ REPOSITÓRIO DADOS│ │ CANAL TELEGRAM BOT   │
│ • ANA (Estação 14990000) │ │ • data/raw/      │ │ • @sigweb_mindu_bot  │
│ • Open-Meteo / INMET     │ │ • data/processed/│ │ • Canal:             │
│ • InfoDengue Fiocruz     │ │ • data/products/ │ │   @alertasigweb      │
│ • OpenStreetMap Overpass │ │ • sigweb_teste.db│ │ • Broadcast com GPS  │
└──────────────────────────┘ └──────────────────┘ └──────────────────────┘
```

### 2.1. Comunicação Assíncrona e Isolamento no Frontend
O mapa cartográfico (`public/mapa_oficial.html`) é encapsulado via `<iframe>` e controlado pelo dashboard React através da API nativa `window.postMessage`. Esse isolamento impede que o ciclo de renderização do React cause re-renderizações desnecessárias na árvore DOM do Leaflet, mantendo animações e transições a 60 fps estáveis mesmo sob manipulação de centenas de feições e mapas de calor (`Leaflet.heat`).

### 2.2. Motor Universal de Exportação Multi-Formato (*On-the-Fly*)
A rota `/api/hub/download` converte em memória RAM, sem salvar arquivos temporários em disco, qualquer dataset geoespacial do acervo para 5 formatos padronizados:
- **`.CSV`:** Com codificação `UTF-8-BOM` e separador ponto-e-vírgula (`;`), garantindo abertura direta no Microsoft Excel em língua portuguesa.
- **`.GeoJSON`:** Projeção `WGS 84 (EPSG:4326)` para web e bibliotecas JavaScript.
- **`.Shapefile (.ZIP)`:** Conjunto completo (`.shp`, `.shx`, `.dbf`, `.prj`, `.cpg`) pronto para uso institucional em softwares GIS proprietários.
- **`.GeoPackage (.GPKG)`:** Padrão aberto preconizado pelo Open Geospatial Consortium (OGC).
- **`.KML`:** Para visualização tridimensional no Google Earth.

---

## 3. Linguagens de Programação, Frameworks e Bibliotecas

| Camada | Tecnologia / Biblioteca | Versão | Função Específica no Sistema |
| :--- | :--- | :--- | :--- |
| **Frontend** | **JavaScript / TypeScript (ES2024)** | Node.js 20+ | Linguagem base do cliente e montagem de componentes. |
| **Frontend** | **Next.js (App Router)** | `16.4.6` | Framework full-stack reativo, SSR, roteamento e otimização de assets. |
| **Frontend** | **React** | `19.0.0` | Biblioteca reativa base para gerenciamento de estado e interface. |
| **Frontend** | **Tailwind CSS** | `v4.0` | Framework CSS utilitário para design responsivo e layouts flexíveis. |
| **GIS Web** | **Leaflet.js** | `1.9.4` | Renderização do mapa interativo, tiles de satélite/ruas e overlays vetoriais. |
| **GIS Web** | **Leaflet.heat** | `0.2.0` | Renderização dinâmica do mapa de calor de domicílios e relatos. |
| **Backend** | **Python** | `3.12.x` | Linguagem central da API científica e automações analíticas. |
| **Backend** | **FastAPI** | `0.115+` | Framework web assíncrono moderno para endpoints REST e documentação OpenAPI. |
| **Backend** | **Uvicorn** | `0.30+` | Servidor ASGI de alta performance para execução do FastAPI. |
| **Geoprocessamento** | **GeoPandas** | `1.0+` | Leitura, manipulação espacial, reprojeção e joins geográficos. |
| **Geoprocessamento** | **Shapely** | `2.0+` | Operações geométricas (interseções, buffers, cálculos de distância euclidiana). |
| **Geoprocessamento** | **PyProj** | `3.6+` | Transformações geodésicas de coordenadas entre SIRGAS 2000 e WGS 84. |
| **Geoprocessamento** | **PyOGRIO / Fiona** | `0.9+` | Drivers de E/S vetorial em formato binário rápido. |
| **Estatística / ML** | **NumPy & Pandas** | `2.0+` | Álgebra matricial e agregação de séries hidrológicas. |
| **Estatística / ML** | **Statsmodels** | `0.14+` | Ajuste do modelo de regressão linear multivariada OLS ($A(t)$). |
| **Nuvem / Sensoriamento**| **Google Earth Engine (GEE)** | API v1 | Treinamento e classificação Random Forest (`smileRandomForest`). |
| **Banco de Dados** | **SQLite / SQLAlchemy** | `3.45+ / 2.0+`| Persistência relacional leve com suporte a migração para PostgreSQL/PostGIS. |
| **Mensageria** | **Telegram Bot API** | HTTP REST | Transmissão de alertas públicos com mensagem HTML e pino geodésico GPS. |

---

## 4. Especificações Cartográficas e Dicionário de Dados Geoespaciais

### 4.1. Sistemas de Referência de Coordenadas (CRS)
- **CRS Métrico de Processamento:** `SIRGAS 2000 / UTM Zona 20S (EPSG:31980)` e `Zona 21S (EPSG:32720)`. Todos os cálculos analíticos de área em quilômetros quadrados ($\text{km}^2$), perímetros e comprimentos de drenagem foram processados nesta projeção métrica para garantir acurácia geodésica.
- **CRS Geográfico de Intercâmbio Web:** `WGS 84 (EPSG:4326)`. Padrão para entrega de dados no frontend, mapas base Leaflet e interoperabilidade GeoJSON.

### 4.2. Dicionário das Camadas Oficiais Auditadas

| Camada | Fonte Oficial | Feições | Extensão / Dimensão | Descrição Temática |
| :--- | :--- | :--- | :--- | :--- |
| **Sub-Bacia do Mindu** | SEMMAS / CPRM | 1 polígono | $64,85\text{ km}^2$ (Perímetro: $66,46\text{ km}$) | Limite topográfico oficial da bacia hidrográfica, íntegro e sem anéis internos. |
| **Compartimentos** | Metodologia Hidrológica | 3 polígonos | Alto ($15,14\text{ km}^2$), Médio ($31,48\text{ km}^2$), Baixo ($18,22\text{ km}^2$) | Setorização hidrológica baseada em declividade, uso do solo e cota altimétrica. |
| **Rede de Drenagem** | SEMMAS / ANA | 1.294 trechos | $175,27\text{ km}$ mapeados | Calha principal do Igarapé do Mindu e afluentes (igarapés tributários). |
| **Áreas de Risco** | SGB / CPRM (2024) | 79 polígonos | 29.332 pessoas expostas (7.333 edificações) | Polígonos de Risco Alto (R3) e Muito Alto (R4) a deslizamentos e inundações. |
| **Domicílios Inundáveis** | Cruzamento Hipsométrico | 15.372 pontos | Cotas de $5\text{ m}$ a $115\text{ m}$ | Domicílios particulares e coletivos (espécies 1 e 2 do CNEFE 2022) espacializados conforme suscetibilidade topográfica. |
| **Setores Censitários** | IBGE (Censo 2022) | 875 setores | 21 bairros de Manaus | Base socioeconômica censitária agregada por compartimento da bacia. |

---

## 5. Diretrizes Metodológicas da Dissertação (Conformidade com Seções 5.3 a 5.10)

### 5.3 Fontes, Organização dos Dados e Três Áreas de Armazenamento
Conforme normatizado pela Seção 5.3, a integridade da pesquisa exige a preservação das bases originais e o rastreamento estrito de qualquer transformação:
1. **`data/raw/` (Originais Preservados):** Armazena arquivos brutos (Shapefiles, GeoPackages, GeoTIFFs e tabelas brutas) exatamente como recebidos dos provedores (IBGE, CPRM/SGB, SEMMAS, ANA). Nenhum produto derivado sobrescreve essa área.
2. **`data/processed/` (Dados Tratados):** Armazena as camadas padronizadas em `EPSG:4326` para intercâmbio, tratadas geometricamente (remoção de vértices nulos e feições duplicadas).
3. **`data/products/` (Produtos Finais):** Cubos analíticos e artefatos de governança gerados por rotinas formais:
   - `catalogo_metadados_iso19115.json`: Ficha completa de metadados padrão ISO 19115-1.
   - `tabela_linhagem.json`: Rastreabilidade de cada saída aos seus insumos originais.
   - `relatorio_auditoria_camadas.json`: Avaliação quantitativa de consistência e completude conforme ISO 19157-1.
   - `modelagem_hand_e_prioridades.json`: HAND da ANA (principal), 9 configurações HAND calculadas, modelo OLS e 27 combinações de cenários.

### 5.4 Integração WMS e Serviços Remotos
O sistema implementou e executou rotina de auditoria (`analysis/11_verificar_servicos_wms.py`) consultando os documentos `GetCapabilities` dos provedores institucionais selecionados:
- **INPE TerraBrasilis (PRODES Amazônia Legal):** Respondeu com sucesso (`ONLINE`), retornando 11 camadas e tempo de resposta de 2,2 segundos.
- **Provedores com Lacunas Identificadas:** Provedores de IBGE, ANA e SGB apresentaram indisponibilidades pontuais no momento da verificação, registradas formalmente como limitações de disponibilidade institucional (conforme exigido pela Seção 5.4).
- **Distinção WMS vs. WFS:** O sistema documenta expressamente que serviços WMS servem para visualização cartográfica, sendo que todos os cálculos de área, cruzamentos e estatísticas foram executados sobre arquivos vetoriais de feições com geometrias e atributos explícitos.

### 5.5 Diagnóstico de Uso do Solo (Random Forest no Google Earth Engine)
A rotina desenvolvida em `analysis/gee/01_classificacao_rf_mindu.js` detalha o protocolo para mapeamento multitemporal:
- **Classificador:** `ee.Classifier.smileRandomForest`.
- **Hiperparâmetros Fixados:** 200 árvores (`numberOfTrees: 200`), semente aleatória `seed: 42`, variáveis por divisão calculadas por raiz quadrada e tamanho mínimo foliar unitário.
- **Isolamento Amostral:** Amostras de treinamento e de validação espacialmente separadas (em blocos poligonais disjuntos) para evitar contaminação por autocorrelação espacial entre pixels vizinhos.
- **Classes Mapeadas:** Áreas Construídas, Vegetação Arbórea, Solo Exposto e Corpos d'Água.

### 5.6 Modelagem da Bacia e Modelo HAND
A Seção 5.6.1 determina que o HAND (*Height Above the Nearest Drainage*) deve ser interpretado como representação topográfica de suscetibilidade relativa, sem atribuição arbitrária de probabilidade de inundação:
- **HAND principal:** produto da ANA derivado do ANADEM (30 m). Até 4 m acima da drenagem estão $1.540\text{ ha}$ ($23,8\%$ da bacia) e $8.367$ domicílios do levantamento. A escolha é dos autores e aguarda o orientador (`docs/08_HAND_ANADEM_ANTES_E_DEPOIS.md`).
- **Matriz de Incerteza (9 Configurações HAND):** cálculo próprio sobre o ANADEM, cruzando 3 limiares de contribuição de drenagem ($5$, $10$ e $20\text{ ha}$, ou $56$, $111$ e $222$ células de $30\text{ m}$) com 3 cortes de altura relativa ($2,0\text{ m}$, $4,0\text{ m}$ e $6,0\text{ m}$).
- **Condicionante de Jusante (Seção 5.6.4):** A cota fluviométrica do Rio Negro (Estação ANA 14990000 - Porto de Manaus) é tratada exclusivamente como condicionante de remanso para o Baixo Curso da bacia. Não se aplica uma superfície horizontal uniforme sobre toda a bacia e nem se confundem cortes HAND com cotas do Rio Negro.

### 5.7 Protocolo de Avaliação e Registro do Uso de IA
A Seção 5.7.2 normatiza o registro transparente das ferramentas de auxílio ao desenvolvimento:
> O uso de inteligência artificial (IA) será documentado como assistência à programação, com registro das alterações aceitas e das verificações do código, sem atribuir à IA a realização automática das análises científicas.

**Declaração de Conformidade Metodológica:**
1. Foram utilizadas ferramentas de **inteligência artificial (IA)** unicamente como **assistência à programação e engenharia de software**, auxiliando na estruturação de rotinas Python, na codificação dos endpoints da API FastAPI, na montagem dos componentes visuais do frontend e na criação de scripts automatizados de auditoria e testes.
2. **Nenhuma análise científica, definição de parâmetros físicos, formulação teórica ou interpretação dos dados empíricos foi gerada automaticamente pela ferramenta.**
3. Todas as decisões metodológicas, seleção de limiares e interpretações empíricas pertencem aos autores da pesquisa (**Adrielly Amaral & Lucas Kzan**).
4. Todas as rotinas de código geradas foram inspecionadas e validadas por suítes de testes unitários automatizados (`tests/test_validacao_tecnica_pmi_mindu.py`).

### 5.8 Pacote de Replicação e Quadro Discriminado de Custos
Conforme preconizado na Seção 5.8, não se pode declarar "custo zero" para uma solução tecnológica apenas por utilizar ferramentas livres e bases públicas. A sustentabilidade institucional exige discriminar os custos reais:

| Dimensão | Protótipo da Pesquisa / Acadêmico | Operação e Manutenção Institucional |
| :--- | :--- | :--- |
| **Softwares SIG e Bibliotecas** | QGIS, Python, Leaflet, Next.js (licenças livres/código aberto). | Hora técnica de equipe especializada para atualização de dependências e segurança. |
| **Infraestrutura Computacional** | Estação de trabalho local do pesquisador (execução em segundos). | Servidor dedicado ou instâncias de nuvem corporativa com redundância e alta disponibilidade. |
| **Hospedagem e Banco de Dados** | Servidores locais e instâncias em nuvem sob demanda (Vercel / Render / SQLite). | Banco relacional gerenciado (PostgreSQL/PostGIS) com rotina de backup diário e domínio institucional (`.gov.br`). |
| **Conectividade e WebServices** | Internet convencional e cotas acadêmicas gratuitas (Open-Meteo, GEE, Telegram). | Link corporativo redundante e contratação de cotas institucionais de APIs em tempo real. |
| **Assistência de Programação (IA)** | Ferramentas de IA utilizadas como suporte à codificação. | Opcional em contratos de engenharia de software e manutenção continuada. |

**Tolerâncias Numéricas Formalizadas:**
- Cálculo de área de bacias e compartimentos: $\pm 0,05\text{ km}^2$ (arredondamento a 2 casas).
- Contagem de feições oficiais: tolerância zero (exatas: 79 setores SGB, 1 bacia, 3 compartimentos, 21 bairros).
- Métricas de concordância ($CSI$, omissão, comissão): $\pm 0,001$; divisões por zero tratadas como `"N/A"`.

### 5.9 e 5.10 Análise Crítica, Gestão de Incertezas e Riscos
- **Incerteza Topográfica:** Reconhecimento das limitações altimétricas dos modelos de elevação disponíveis gratuitamente e ausência de cadastro das galerias de microdrenagem subterrânea.
- **Risco de Descontinuidade:** Definição de planos de contingência caso APIs externas (ANA, Open-Meteo, Telegram) fiquem indisponíveis, mantendo o sistema funcional com o último estado conhecido em cache.

---

## 6. Dossiê Científico: Racismo Ambiental, Saneamento e Supressão Vegetal

### 6.1. A Prova Empírica da Desigualdade Socioespacial e Racismo Ambiental
O cruzamento georreferenciado dos **15.372 domicílios suscetíveis a inundações** na Bacia do Mindu evidencia uma severa segregação socioespacial:
- **Concentração Periférica nas Zonas Norte e Leste:** Apenas 5 bairros periféricos — **Cidade Nova (5.518)**, **São José Operário (3.027)**, **Jorge Teixeira (2.481)**, **Coroado (1.711)** e **Tancredo Neves (1.412)** — concentram **14.149 residências atingidas**, o que equivale a **92,04% de todo o risco habitacional da bacia**.
- **Baixa Exposição em Bairros Nobres:** Em contrapartida, bairros de alta renda localizados no Médio Curso — como **Parque 10 de Novembro (314)**, **Aleixo (302)** e **Flores (214)** — somam em conjunto apenas **5,40%** dos domicílios vulneráveis.
- **Interpretação Teórica:** Esses números comprovam que a vulnerabilidade a desastres hidrológicos em Manaus não é um evento puramente natural, mas um processo histórico de produção desigual do espaço urbano (Santos, 1977), em que a população de menor renda é empurrada para as cabeceiras e margens desprovidas de infraestrutura de drenagem.

### 6.2. Supressão Vegetal e Déficit de Saneamento Básico
- **Redução de cerca de metade da vegetação densa (1990–2022):** Os gráficos do estudo do Projeto Viva Mindu (2024, p. 53-55; fonte SEMMAS, 2019; elaboração de Vilhena, 2023) mostram a participação de cada ano na soma dos quatro anos analisados, e não a porcentagem da bacia. Na vegetação densa, 1990 responde por 37%, 2000 por 26%, 2010 por 18% e 2022 por 19%; de 37 para 19, a queda é de cerca de metade. O solo exposto tem a maior participação em 2010 (38%). O estudo afirma que 81% da vegetação densa foi desmatada, mas esses gráficos não sustentam o valor.
- **Saneamento e Poluição dos Cursos d'Água:** Segundo dados auditados (IBGE, 2021; Águas de Manaus/PROAMA, 2022), apenas **20% das residências da bacia possuem coleta formal de esgoto**; a Estação de Tratamento de Esgoto (ETE Timbiras) trata apenas 50% do efluente coletado; e a rede distribuidora apresenta até **50% de perda física de água tratada**, resultando em constante aporte de carga orgânica na calha do igarapé.

---

## 7. Resultados das Auditorias Automatizadas e Suíte de Testes Técnicos

O projeto possui duas rotinas automatizadas de validação técnica que garantem que nenhuma alteração de código viole as premissas científicas da pesquisa:

### 7.1. Suíte de Testes Unitários (`tests/test_validacao_tecnica_pmi_mindu.py`)
- **Total de Testes:** 6 suítes formais executadas e aprovadas com sucesso ($100\%$ de êxito):
  1. `test_contagem_exata_feicoes`: Valida a contagem exata dos 79 setores SGB, 1 bacia, 3 compartimentos e 21 bairros.
  2. `test_tolerancia_area_bacia`: Valida que a área calculada da bacia encontra-se dentro da tolerância de $64,85 \pm 0,05\text{ km}^2$.
  3. `test_matriz_hand_9_configs`: Valida a existência e integridade matemática das 9 configurações HAND.
  4. `test_cenarios_prioridades_27_combinacoes`: Valida o cálculo consistente da matriz $3 \times 9 = 27$ cenários de prioridade.
  5. `test_catalogo_iso19115_completo`: Valida que todas as 7 camadas possuem fichas de metadados completas.
  6. `test_metricas_concordancia_tolerancia`: Valida que métricas de concordância ($CSI$) respeitam a tolerância de $\pm 0,001$ e tratam denominadores nulos.

### 7.2. Auditoria ISO 19157-1 e Linhagem (`analysis/09_auditoria_iso19115_e_linhagem.py`)
- Todas as 7 camadas passaram pelo crivo dos testes de consistência conceitual, consistência de domínio, omissão e comissão.
- O relatório identificou 325 trechos duplicados na rede de drenagem bruta original, corrigidos para 968 geometrias válidas na pasta tratada (`data/processed/`), mantendo a fonte original em `data/raw/` intacta para fins de auditoria.

---

## 8. Estrutura de Arquivos e Roteiro de Reprodução Local

### 8.1. Organização do Repositório
```
SIGWEB/
├── analysis/                 # Scripts científicos (ISO, WMS, HAND, OLS, GEE)
├── backend/                  # API FastAPI (main.py, rotas, banco, telegram)
├── data/
│   ├── raw/                  # Insumos originais preservados (Seção 5.3)
│   ├── processed/            # Dados geoespaciais tratados (EPSG:4326 / EPSG:31980)
│   └── products/             # Produtos analíticos e metadados ISO 19115-1
├── docs/                     # DOCUMENTAÇÃO TÉCNICA E CIENTÍFICA DA DISSERTAÇÃO
│   ├── 00_DISSERTACAO_DOCUMENTACAO_COMPLETA_SIGWEB.md (Este Documento Mestre)
│   ├── 01_ARQUITETURA_E_MANUAL_DO_SISTEMA.md
│   ├── 02_DICIONARIO_DE_DADOS_E_METODOLOGIA_SIG.md
│   ├── 03_DOSSIE_TECNICO_RACISMO_AMBIENTAL.md
│   ├── 04_PACOTE_REPLICACAO_CUSTOS_E_CONFORMIDADE.md
│   └── RELATORIO_TECNICO_PROJETO_SIGWEB.md
├── frontend/sigweb-dashboard/# Interface Next.js (Dashboard público e /adm)
├── tests/                    # Suíte de validação técnica automatizada
├── iniciar.bat               # Inicialização dos servidores locais em 1 clique
└── parar.bat                 # Encerramento dos servidores locais
```

### 8.2. Comandos para Reprodução dos Resultados da Pesquisa
Para reproduzir integralmente os cálculos, tabelas e testes da dissertação em qualquer computador:
```powershell
# 1. Executar a auditoria ISO 19157-1 e gerar o catálogo de linhagem
python analysis\09_auditoria_iso19115_e_linhagem.py

# 2. Executar a modelagem HAND, regressão OLS e matriz de 27 combinações
python analysis\10_modelagem_hand_ols_prioridades.py

# 3. Rodar a suíte formal de testes técnicos automatizados
python tests\test_validacao_tecnica_pmi_mindu.py

# 4. Compilar e validar a integridade do frontend Next.js
npm --prefix frontend\sigweb-dashboard run build
```

---

## 9. Referências dos Modelos Exploratórios

- **BARBOSA, Ana Julia Soares da Silva.** *Modelagem numérica-experimental da produção de sedimentos de pequenas bacias hidrográficas da Amazônia*. Tese (Doutorado em Engenharia de Recursos Naturais da Amazônia) — Universidade Federal do Pará (UFPA), Belém, 2021. Disponível em: https://repositorio.ufpa.br/bitstream/2011/13235/1/Tese_ModelagemNumerica-Experimental.pdf. Acesso em: 26 dez. 2026.
  - *Uso no projeto:* a Tabela 7 (p. 44) é a fonte dos valores do fator C por classe de cobertura (floresta e área urbana: 0,001) no índice relativo de erosão (`analysis/17_suscetibilidade_encostas.py`).
  - *Situação:* esse índice **não passou** na conferência com os setores do SGB (AUC 0,454; IC95% 0,382 a 0,622) e não é exibido no site. A tese entra como fonte do método testado, não de um mapa publicado.
- **WISCHMEIER, W. H.; SMITH, D. D.** *Predicting rainfall erosion losses: a guide to conservation planning*. Washington, D.C.: USDA, 1978. (Agriculture Handbook, n. 537).
  - *Uso no projeto:* valor 1 do fator C para solo exposto, classe que a tese não traz.

---

*Documento consolidado para uso exclusivo na redação da Dissertação de Mestrado. Autoria: Adrielly Amaral & Lucas Kzan (2026).*
