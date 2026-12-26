# 📦 Pacote de Replicação, Custos e Conformidade Metodológica — PMI-Mindu

> **Autores:** Adrielly Amaral & Lucas Kzan  
> **Referência Metodológica:** Diretrizes 5.3 a 5.10 do Documento de Dissertação / Qualificação  
> **Data de consolidação:** 2026-11-23

---

## 1. Arquitetura das Três Áreas de Armazenamento (Seção 5.3)

A organização do repositório impede a sobrescrita de insumos originais e assegura rastreabilidade ponta a ponta:

1. **`data/raw/` (Originais Preservados):** Arquivos brutos (Shapefiles, GeoPackages, GeoTIFFs de declividade/microbacias e malhas IBGE CD2022) mantidos intactos.
2. **`data/processed/` (Dados Tratados):** Camadas padronizadas em `EPSG:4326` (intercâmbio web) com cálculos métricos em `EPSG:31980` (SIRGAS 2000 / UTM 21S).
3. **`data/products/` (Produtos Finais):** Saídas analíticas, catálogo ISO 19115-1 / 19157-1 (`catalogo_metadados_iso19115.json`), tabela de linhagem (`tabela_linhagem.json`), auditoria WMS (`servicos_wms_verificados.json`) e matriz HAND/Prioridades (`modelagem_hand_e_prioridades.json`), espelhadas em `frontend/sigweb-dashboard/public/data/`.

---

## 2. Roteiro de Execução para Replicação Completa (Seção 5.8)

### Pré-requisitos
- Python 3.12+ (dependências em `analysis/requirements.txt` e `backend/requirements.txt`)
- Node.js 20+ (dependências em `frontend/sigweb-dashboard/package.json`)
- Conta Google Earth Engine (para execução de `analysis/gee/01_classificacao_rf_mindu.js`)

### Passo a passo de reprodução local
```powershell
# 1. Auditoria ISO 19157-1, Catálogo ISO 19115-1 e Tabela de Linhagem
python analysis\09_auditoria_iso19115_e_linhagem.py

# 2. Verificação real de provedores WMS via GetCapabilities (requer internet)
python analysis\11_verificar_servicos_wms.py

# 3. HAND da ANA por setor e 9 configurações calculadas (na 1ª vez, use --baixar --baixar-hand-ana)
python analysis\15_hand_anadem.py

# 4. Área urbanizada (antes, rodar analysis/gee/02_mapbiomas_mindu.js e guardar o .tif em data/raw/mapbiomas_gee/)
python analysis\16_area_urbanizada_mapbiomas.py

# 5. Pipeline analítico: 9 configs HAND, C(x), OLS A(t), 3 cenários e matriz 27 combinações
python analysis\10_modelagem_hand_ols_prioridades.py

# 4. Suíte automatizada de validação técnica (comparação base analítica × SIGWEB)
python tests\test_validacao_tecnica_pmi_mindu.py

# 5. Compilação de verificação do frontend Next.js
npm --prefix frontend\sigweb-dashboard run build
```

### Tolerâncias Numéricas Documentadas (Seção 5.7.2)
- **Área da bacia e compartimentos:** ±0,05 km² (arredondamento a 2 casas decimais)
- **Contagem de feições oficiais:** tolerância zero (exata: 79 setores SGB, 1 bacia, 3 compartimentos, 21 bairros IBGE CD2022)
- **Métricas de concordância ($CSI$, Omissão, Indicação Excedente):** ±0,001; denominador nulo reportado como `"N/A"`

---

## 3. Quadro de Custos: Protótipo vs. Manutenção Institucional (Seção 5.8)

Não se atribui "custo zero" à solução apenas pelo uso de software livre e bases públicas. Os custos são discriminados separadamente:

| Item | Protótipo Local / Pesquisa | Operação e Manutenção Institucional |
|---|---|---|
| **Software SIG e Bibliotecas** | QGIS, Python, FastAPI, Leaflet, Next.js (licenças livres) | Hora técnica especializada para atualização de segurança e dependências |
| **Infraestrutura Computacional** | Estação local (Windows, processamento em segundos/minutos) | Servidor dedicado ou nuvem pública/privada com backup automatizado |
| **Hospedagem e Domínio** | Camadas gratuitas de demonstração (Vercel/Render, sujeitas a hibernação) | Plano contínuo sem hibernação + domínio institucional (`.gov.br` / `.org.br`) + banco gerenciado (PostgreSQL/PostGIS) |
| **Conectividade e Serviços Externos** | Internet local; Google Earth Engine (uso não comercial/acadêmico); APIs ANA/Open-Meteo/Telegram | Link corporativo dedicado e eventual contratação de APIs/cotas comerciais |
| **Assistência de Programação (IA)** | Ferramentas de IA utilizadas como apoio à codificação | Opcional na manutenção contínua |

---

## 4. Registro do Uso de IA (Seção 5.7.2)

Conforme a diretriz 5.7.2, o uso de **inteligência artificial (IA)** é registrado exclusivamente como **assistência à programação**, apoiando a estruturação de rotinas Python, integração WMS, componentes de interface, catálogo ISO e testes técnicos. Todas as alterações passam por revisão humana e verificação automatizada (`tests/test_validacao_tecnica_pmi_mindu.py`), sem atribuir à ferramenta a realização automática das análises científicas ou a validação empírica da pesquisa.

---

## 5. Lacunas Institucionais Verificadas (Seções 5.4 e 5.9.3)

Durante a auditoria automatizada (`analysis/09` e `analysis/11`), registraram-se lacunas objetivas para discussão institucional:
1. **Duplicidade geométrica na rede de drenagem:** 325 trechos duplicados detectados na auditoria ISO 19157-1 (`relatorio_auditoria_camadas.json`).
2. **Disponibilidade de serviços OGC WMS:** Nos testes `GetCapabilities`, o serviço **INPE TerraBrasilis (PRODES)** respondeu `ONLINE` (11 camadas, ~2,2s), enquanto provedores de IBGE (timeout), ANA (falha DNS) e SGB (HTTP 499) apresentaram indisponibilidade no momento da verificação.
3. **Insumos pendentes para consolidação científica final:** Depósito do MDE raster contínuo (elevação) em `data/raw/`, execução das amostras validadas no GEE (`analysis/gee/01_classificacao_rf_mindu.js`) e incorporação de polígonos observados independentes de inundação.
