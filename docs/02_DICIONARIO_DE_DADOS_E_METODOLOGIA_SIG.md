# 🗺️ Memorial Descritivo Cartográfico, Dicionário de Dados e Metodologia SIG

**Sistema:** PMI - MINDU (Plataforma de Monitoramento Inteligente da Sub-Bacia do Mindu)  
**Autores e Direitos Autorais:** © Adrielly Amaral & Lucas Kzan  

---

## 1. Padronização Geodésica e Cartográfica

O acervo geoespacial original foi recebido em três sistemas de referência distintos (`EPSG:32720`, `EPSG:4674` e `EPSG:4618`). Para garantir **precisão métrica nos cálculos de área/extensão** e **compatibilidade universal na renderização Web**, o pipeline Python (`analysis/04` a `08`) aplica a seguinte regra:

* **Cálculos Planimétricos (Área em $\text{km}^2$, Perímetro e Extensão de Canais em $\text{km}$):** Executados rigorosamente na projeção métrica **UTM Zona 20 Sul (`EPSG:32720` — WGS 84)**.
* **Publicação Web e Interoperabilidade OGC (`GeoJSON`, `KML`, `Shapefile` exportado):** Reprojetados para coordenadas geográficas **WGS 84 (`EPSG:4326`)**.

---

## 2. Dicionário de Camadas Oficiais Integradas

### 2.1. Limite Oficial da Sub-Bacia do Igarapé do Mindu
* **Arquivo Original:** `data/raw/bacia_mindu/Delimitacao_Mindu_sem_buracos.shp`
* **CRS de Origem:** `EPSG:32720` (*WGS 84 / UTM Zone 20S*)
* **Tratamento Topológico:** Remoção de 15 micro-anéis internos espúrios ($\sum = 800,57\text{ m}^2$), preservando 100% do contorno externo do divisor de águas.
* **Área Oficial Calculada:** **$64,85\text{ km}^2$** ($64.845976\text{ km}^2$)
* **Perímetro Oficial Calculado:** **$66,46\text{ km}$**
* **Centroide Geográfico (`EPSG:4326`):** `Lat -3.059891°, Lng -59.967774°`
* **Bounding Box (`EPSG:4326`):** `[-60.028397, -3.114769]` a `[-59.914736, -3.004456]`

### 2.2. Subdivisão Hidrográfica (Alto, Médio e Baixo Curso)
* **Arquivos Originais:** `BHM_Alto_curso.shp`, `BHM_Medio_curso.shp`, `BHM_Baixo_curso.shp` (`EPSG:4674`)
* **Síntese do Cruzamento Espacial (`Spatial Join`):**

| Compartimento Hidrológico | Área Oficial ($\text{km}^2$) | % da Bacia | Setores de Risco SGB/CPRM | Pessoas Expostas (SGB) | Edificações em Risco | Domicílios Afetados por Inundação |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Alto Curso** | $15,14\text{ km}^2$ | $23,3\%$ | $31$ setores | $15.080$ hab. ($51,4\%$) | $3.770$ edif. | $6.831$ dom. ($44,4\%$) |
| **Médio Curso** | $31,48\text{ km}^2$ | $48,6\%$ | $38$ setores | $11.100$ hab. ($37,8\%$) | $2.775$ edif. | $6.833$ dom. ($44,5\%$) |
| **Baixo Curso** | $18,22\text{ km}^2$ | $28,1\%$ | $10$ setores | $3.152$ hab. ($10,8\%$) | $788$ edif. | $1.708$ dom. ($11,1\%$) |
| **TOTAL BACIA** | **$64,85\text{ km}^2$** | **$100\%$** | **$79$ setores** | **$29.332$ hab.** | **$7.333$ edif.** | **$15.372$ dom.** |

### 2.3. Cartografia de Áreas de Risco Geológico e Hidrológico (SGB / CPRM)
* **Arquivo Original:** `BHM_Area_risco.shp` (`79 polígonos`, atualização `2024-06-04`)
* **Atributos Principais:** `NUM_SETOR` (Código SGB), `LOCAL` (Logradouro e Bairro), `TIPOLOGIA` / `TIPOLO_G1` (Processo físico), `GRAU_RISCO` (`Alto` ou `Muito alto`), `GRAU_VULNE`, `NUM_PESS` (Moradores expostos), `NUM_EDIF` (Imóveis), `DESCRICAO` (Laudo técnico de campo) e `SUG_INTERV` (Obras estruturais e não-estruturais recomendadas).
* **Distribuição por Tipologia Principal:**
  * **Enchente:** `8` setores | **$16.204$ pessoas expostas** ($4.051$ edificações)
  * **Deslizamento:** `59` setores | **$9.412$ pessoas expostas** ($2.353$ edificações)
  * **Inundação:** `3` setores | **$2.012$ pessoas expostas** ($503$ edificações)
  * **Alagamento:** `5` setores | **$900$ pessoas expostas** ($225$ edificações)
  * **Erosão / Ravina:** `4` setores | **$804$ pessoas expostas** ($201$ edificações)

### 2.4. Cadastro de Domicílios Afetados por Inundação e Hipsometria
* **Arquivos Originais:** `Dcomicilios_afetados_inundacao.shp` (`17.964 endereços`, dos quais `15.372` são domicílios) + `BHM_Hipsometria.shp` (`119.471 polígonos altimétricos`).
* **Metodologia de Cruzamento Hipsométrico (`analysis/08_Extrair_Cotas_Hipsometria.py`):**
  * **Critério (CNEFE/IBGE 2022):** entram só as espécies `1` (domicílio particular) e `2` (domicílio coletivo). Os outros `2.592` endereços são estabelecimentos, templos e edificações em construção ou reforma. [Dicionário do IBGE](https://ftp.ibge.gov.br/Cadastro_Nacional_de_Enderecos_para_Fins_Estatisticos/Censo_Demografico_2022/Arquivos_CNEFE/CSV/Dicionario_CNEFE_Censo_2022.xls).
  * Cada um dos `15.372` domicílios e dos `79` setores de risco foi cruzado espacialmente (`gpd.sjoin` com predicado `within`) contra os `119.471` polígonos de altitude (` atributo DN`, variando de $5\text{ m}$ na foz a $115\text{ m}$ nos divisores do Alto Curso).
  * **Estatísticas Altimétricas dos Domicílios Inundados:**
    * Cota Mínima: **$9,0\text{ m}$** | 1º Quartil (25%): **$29,0\text{ m}$** | Mediana (50%): **$37,0\text{ m}$** | Média: **$41,83\text{ m}$** | 3º Quartil (75%): **$54,0\text{ m}$**.

### 2.5. Hidrografia, Bairros e Malha Censitária
* **Rede de Drenagem (`rede_drenagem.gpkg`):** `1.294` segmentos de canais fluviais totalizando **$175,27\text{ km}$** de extensão linear dentro da sub-bacia. Extraída do MDE ALOS PALSAR pela pesquisa; não é levantamento de campo.
* **Malha de Bairros (`bairros_bhm.gpkg` e `AM_bairros_CD2022.shp`):** `17` bairros no recorte hidrográfico direto e `21` bairros na malha oficial do Censo IBGE 2022 que interceptam a sub-bacia.
* **Setores Censitários (`setores_mindu.gpkg`):** `875` polígonos de setores censitários urbanos do IBGE.

---

## 3. Modelo Matemático de Diagnóstico e Prognóstico Altimétrico

O diagnóstico (`calcular_diagnostico_prognostico` em `backend/api/main.py`) compara chuva e nível do Rio Negro com limiares e ativa setores de risco do SGB. Só a chuva ativa setores. O nível do Rio Negro define alerta ou emergência pelas cotas do SGB, mas não aponta setores: o zero da régua do Porto de Manaus fica a -6,83 m de altitude (SGB) e não coincide com a referência da cota do terreno.

| Gatilho | Alerta | Emergência | Origem |
|---|---|---|---|
| Nível do Rio Negro | 27,50 m | 29,00 m | Cotas de inundação e de inundação severa do SGB em Manaus |
| Chuva em 1 h | 15 mm | 40 mm | Critério exploratório do projeto |
| Chuva em 24 h | 30 mm | 60 mm | Critério exploratório do projeto |

**Cheia de 2021 como referência.** Com o Rio Negro a partir de 27,50 m, a tela informa que a cheia de 2021 (30,02 m) alcançou parte do setor `AM_MANAUS_SR_173_SGB`, único da bacia que toca a mancha mapeada pelo SGB. É registro do passado: não ativa o setor nem soma pessoas. Ver `docs/09_COTAS_E_REGUA_DO_RIO_NEGRO.md`.

**Medido e previsto não se misturam.** A situação atual usa a chuva medida: o maior valor entre os pluviômetros do CEMADEN de Flores, Jorge Teixeira, Cidade de Deus, Bairro da União e Igarapé do Mindu. Leitura com mais de 2 horas não entra. A chuva prevista (modelo Open-Meteo) só aparece no prognóstico de 24 h. Fonte fora do ar aparece como "indisponível", sem valor substituto.

**Régua do Mindu.** O CEMADEN tem uma estação no igarapé (130260302H). Entre 18 e 22/12/2026, as 97 leituras consultadas repetiram 35,001, por isso o sistema informa "A régua transmite, mas repete o mesmo valor" e não mostra nível.

**Horários.** O CEMADEN informa em UTC; a ANA e o INMET, em hora de Brasília. O sistema converte tudo para a hora de Manaus.

A sobrelevação do igarapé (0,065 × chuva por hora + 0,018 × chuva em 24 h), as projeções de 24 h, a fração municipal da dengue e o risco de leptospirose foram retirados em dezembro de 2026, por não terem referência que os sustente. 

**HAND.** Desde 26 dez. 2026 o painel usa o HAND da ANA (30 m), com cortes de 2, 4 e 6 m conforme o nível de alerta. O número de domicílios é a contagem direta dos 15.372 do levantamento que ficam dentro do corte: 6.621, 8.367 e 9.316. Significa terreno baixo perto da drenagem, não casa atingida. Ver `docs/08_HAND_ANADEM_ANTES_E_DEPOIS.md`.

**Área urbanizada.** MapBiomas Coleção 10, classe 24, 30 m, de 2000 a 2024 (CC BY 4.0). Na bacia, passou de 5.373 ha para 5.703 ha (+6,1%). Inclui ruas, quintais e lotes; não equivale a área impermeável. Os cenários de 2029 são projeções.
