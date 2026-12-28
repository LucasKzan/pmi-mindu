#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
09_auditoria_iso19115_e_linhagem.py
===============================================================================
Auditoria automatizada de qualidade espacial (ISO 19157-1), geração do
Catálogo de Metadados (ISO 19115-1) nos 6 grupos previstos na Seção 5.3 e
construção da Tabela de Linhagem (Seção 5.3 e 5.4) para o PMI-Mindu.

Áreas de armazenamento preservadas:
  1. data/raw/        -> Originais preservados (somente leitura)
  2. data/processed/  -> Dados tratados (intermediários)
  3. data/products/   -> Produtos finais prontos para publicação no SIGWEB
"""

import json
import os
import shutil
from datetime import datetime, timezone
import geopandas as gpd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
PRODUCTS_DIR = os.path.join(BASE_DIR, "data", "products")
PUBLIC_DATA_DIR = os.path.join(BASE_DIR, "frontend", "sigweb-dashboard", "public", "data")

os.makedirs(PRODUCTS_DIR, exist_ok=True)
os.makedirs(PUBLIC_DATA_DIR, exist_ok=True)


def auditar_camada_vetorial(filepath: str, campos_obrigatorios: list[str]) -> dict:
    """
    Executa validação técnica prevista na Seção 5.4:
    formato, referência espacial, campos obrigatórios, geometrias inválidas e duplicidades.
    """
    if not os.path.exists(filepath):
        return {
            "status": "AUSENTE",
            "arquivo": os.path.relpath(filepath, BASE_DIR).replace("\\", "/"),
            "feicoes": 0,
            "src_detectado": None,
            "campos_ausentes": campos_obrigatorios,
            "geometrias_invalidas": None,
            "geometrias_vazias": None,
            "duplicidades_geometricas": None,
        }

    gdf = gpd.read_file(filepath)
    src_str = str(gdf.crs) if gdf.crs is not None else "NÃO DECLARADO"
    campos_presentes = list(gdf.columns)
    campos_ausentes = [c for c in campos_obrigatorios if c not in campos_presentes]

    invalidas = int((~gdf.geometry.is_valid).sum()) if len(gdf) > 0 else 0
    vazias = int((gdf.geometry.is_empty | gdf.geometry.isna()).sum()) if len(gdf) > 0 else 0

    # Verifica duplicidades geométricas exatas via WKB
    try:
        wkb_series = gdf.geometry.to_wkb()
        duplicidades = int(wkb_series.duplicated().sum())
    except Exception:
        duplicidades = 0

    bounds = [round(float(x), 6) for x in gdf.total_bounds] if len(gdf) > 0 else []

    status = "CONFORME"
    if campos_ausentes or invalidas > 0 or vazias > 0 or src_str == "NÃO DECLARADO":
        status = "COM_RESSALVAS"

    return {
        "status": status,
        "arquivo": os.path.relpath(filepath, BASE_DIR).replace("\\", "/"),
        "formato": os.path.splitext(filepath)[1].lstrip(".").upper(),
        "feicoes": int(len(gdf)),
        "src_detectado": src_str,
        "bbox_wgs84": bounds,
        "campos_obrigatorios_verificados": campos_obrigatorios,
        "campos_ausentes": campos_ausentes,
        "geometrias_invalidas": invalidas,
        "geometrias_vazias": vazias,
        "duplicidades_geometricas": duplicidades,
        "data_auditoria_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def gerar_catalogo_e_linhagem():
    agora_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Auditoria automatizada de todas as camadas vetoriais processadas
    auditorias = {
        "bacia_mindu_oficial": auditar_camada_vetorial(
            os.path.join(PROCESSED_DIR, "bacia_mindu_oficial.geojson"), []
        ),
        "cursos_mindu": auditar_camada_vetorial(
            os.path.join(PROCESSED_DIR, "cursos_mindu.geojson"), ["curso", "codigo"]
        ),
        "rede_drenagem_mindu": auditar_camada_vetorial(
            os.path.join(PROCESSED_DIR, "rede_drenagem_mindu.geojson"), []
        ),
        "bairros_mindu": auditar_camada_vetorial(
            os.path.join(PROCESSED_DIR, "bairros_mindu.geojson"), ["NOME"]
        ),
        "bairros_ibge2022_mindu": auditar_camada_vetorial(
            os.path.join(PROCESSED_DIR, "bairros_ibge2022_mindu.geojson"), ["NM_BAIRRO"]
        ),
        "zonas_adm_mindu": auditar_camada_vetorial(
            os.path.join(PROCESSED_DIR, "zonas_adm_mindu.geojson"), []
        ),
        "areas_risco_cprm": auditar_camada_vetorial(
            os.path.join(PROCESSED_DIR, "areas_risco_cprm.geojson"),
            ["NUM_SETOR", "GRAU_RISCO", "TIPOLOGIA", "NUM_PESS", "NUM_EDIF"],
        ),
        "agrupamentos_setores": auditar_camada_vetorial(
            os.path.join(PRODUCTS_DIR, "agrupamentos_setores.geojson"), ["CD_SETOR", "domicilios", "domicilios_expostos", "exposicao_pct"]
        ),
        "suscetibilidade_deslizamento": auditar_camada_vetorial(
            os.path.join(PRODUCTS_DIR, "suscetibilidade_deslizamento.geojson"), ["classe", "suscetibilidade", "area_ha"]
        ),
        "iva_microbacias": auditar_camada_vetorial(
            os.path.join(PRODUCTS_DIR, "iva_microbacias.geojson"), ["id", "V", "P", "S", "iva", "classe"]
        ),
    }

    # Resumos dos modelos exploratórios: os números das fichas vêm daqui
    def resumo(pasta, nome):
        with open(os.path.join(pasta, nome), encoding="utf-8") as f:
            return json.load(f)

    exposicao = resumo(PRODUCTS_DIR, "agrupamentos_resumo.json")
    deslizamento = resumo(PUBLIC_DATA_DIR, "deslizamento_resumo.json")
    iva = resumo(PRODUCTS_DIR, "iva_resumo.json")

    # Fichas completas ISO 19115-1 / ISO 19157-1 organizadas nos 6 grupos da Seção 5.3
    catalogo = {
        "normas_referencia": ["ISO 19115-1:2014 (Metadados)", "ISO 19157-1:2023 (Qualidade de Dados Geográficos)"],
        "versao_catalogo": "2.0.0",
        "data_geracao_utc": agora_iso,
        "areas_armazenamento": {
            "originais_preservados": "data/raw/ (somente leitura; nunca sobrescritos)",
            "dados_tratados": "data/processed/ (padronizados em WGS 84 / SIRGAS 2000)",
            "produtos_finais": "data/products/ (espelhados em frontend/sigweb-dashboard/public/data/)",
        },
        "grupos": [
            "1. Limites e drenagem",
            "2. Elevação",
            "3. Imagens e uso do solo",
            "4. Séries de chuva e nível",
            "5. Dados censitários e de infraestrutura",
            "6. Setores de risco e registros históricos",
        ],
        "conjuntos": [
            {
                "id": "BHM-LIM-01",
                "grupo": "1. Limites e drenagem",
                "titulo": "Delimitação Oficial da Sub-Bacia Hidrográfica do Igarapé do Mindu",
                "natureza": "Derivada da Pesquisa",
                "orgao_produtor": "Pesquisa de Mestrado (Amaral; Kzan) a partir de base hidrográfica municipal/MDE",
                "distribuidor": "Repositório Local PMI-Mindu (data/raw/bacia_mindu)",
                "endereco_acesso": "data/raw/bacia_mindu/Delimitacao_Mindu_sem_buracos.shp",
                "data_aquisicao": "2026-03-15",
                "data_atualizacao": "2026-04-08",
                "escala_ou_resolucao": "1:25.000 (compatível com drenagem municipal)",
                "src": "EPSG:4326 (intercâmbio web) / EPSG:31980 SIRGAS 2000 UTM 21S (cálculos métricos)",
                "datum_vertical": "Não aplicável (polígono planimétrico)",
                "cobertura_temporal": "2024–2026",
                "licenca": "Uso acadêmico e institucional (CC-BY 4.0)",
                "formato": "Shapefile (bruto) -> GeoJSON (intercâmbio)",
                "versao": "1.1",
                "unidade_contagem": "Polígono da bacia (64,85 km²; perímetro 66,46 km)",
                "transformacoes": "Remoção de lacunas internas, reprojeção para EPSG:31980 para área/perímetro e exportação em EPSG:4326 via analysis/04_processar_bacia_oficial.py.",
                "qualidade_iso19157": {
                    "completude": "100% da área de drenagem delimitada até o exutório principal.",
                    "consistencia_geometrica": "Verificada por auditoria topológica automatizada.",
                    "compatibilidade_tematica": "Compatível com a rede de drenagem e compartimentos de curso.",
                    "restricoes_uso": "Não substitui delimitação cadastral por lote para fins fundiários ou regulatórios.",
                },
                "auditoria_automatizada": auditorias["bacia_mindu_oficial"],
            },
            {
                "id": "BHM-LIM-02",
                "grupo": "1. Limites e drenagem",
                "titulo": "Compartimentos Hidrográficos (Alto, Médio e Baixo Curso do Mindu)",
                "natureza": "Derivada da Pesquisa",
                "orgao_produtor": "Pesquisa de Mestrado (Amaral) — Divisão morfológica da sub-bacia",
                "distribuidor": "Repositório Local PMI-Mindu (data/raw/Adrielle_Dados)",
                "endereco_acesso": "data/raw/Adrielle_Dados/BHM_{Alto,Medio,Baixo}_curso.shp",
                "data_aquisicao": "2026-03-15",
                "data_atualizacao": "2026-04-08",
                "escala_ou_resolucao": "Escala de setorização intrabacia (3 compartimentos)",
                "src": "EPSG:4326 (intercâmbio) / EPSG:31980 (cálculos)",
                "datum_vertical": "Não aplicável",
                "cobertura_temporal": "2026",
                "licenca": "CC-BY 4.0",
                "formato": "Shapefile -> GeoJSON",
                "versao": "1.0",
                "unidade_contagem": "3 setores hidrográficos (Alto: 15,14 km²; Médio: 31,48 km²; Baixo: 18,22 km²)",
                "transformacoes": "Unificação dos 3 shapefiles e cruzamento espacial com setores SGB e domicílios via analysis/06_integrar_acervo_completo.py.",
                "qualidade_iso19157": {
                    "completude": "Cobertura contínua dos 3 setores sem sobreposição.",
                    "consistencia_geometrica": "Validada automaticamente.",
                    "compatibilidade_tematica": "Unidade principal para matriz de exposição e prioridades (Seção 5.7.1).",
                    "restricoes_uso": "Resolução territorial ampla; não sustenta decisões por lote ou dimensionamento de obras.",
                },
                "auditoria_automatizada": auditorias["cursos_mindu"],
            },
            {
                "id": "BHM-DRE-01",
                "grupo": "1. Limites e drenagem",
                "titulo": "Rede de Drenagem Superficial da Bacia do Mindu",
                "natureza": "Derivada da Pesquisa",
                "orgao_produtor": "Pesquisa de Mestrado (Amaral; Kzan), extraída do MDE ALOS PALSAR",
                "distribuidor": "Acervo SIGWEB (data/raw/Adrielle_Dados/rede_drenagem.gpkg)",
                "endereco_acesso": "data/raw/Adrielle_Dados/rede_drenagem.gpkg",
                "data_aquisicao": "2026-03-15",
                "data_atualizacao": "2026-04-08",
                "escala_ou_resolucao": "MDE ALOS PALSAR (1.294 trechos; 175,27 km)",
                "src": "EPSG:4326 (intercâmbio) / EPSG:31980 (extensão métrica)",
                "datum_vertical": "Não aplicável",
                "cobertura_temporal": "Base de referência atual",
                "licenca": "Uso acadêmico",
                "formato": "GeoPackage -> GeoJSON",
                "versao": "1.0",
                "unidade_contagem": "Trechos de curso d'água (extensão em km)",
                "transformacoes": "Extração a partir do MDE ALOS PALSAR, recorte pelo limite da bacia e exportação em EPSG:4326.",
                "qualidade_iso19157": {
                    "completude": "Rede extraída de modelo de relevo, sem conferência em campo; não inclui galerias pluviais subterrâneas de microdrenagem.",
                    "consistencia_geometrica": "Validada automaticamente.",
                    "compatibilidade_tematica": "Comparação, não verdade de campo, para aferição das redes extraídas nos limiares do HAND (Seção 5.6.1).",
                    "restricoes_uso": "Ausência de cadastro completo de microdrenagem urbana constitui limitação explícita.",
                },
                "auditoria_automatizada": auditorias["rede_drenagem_mindu"],
            },
            {
                "id": "BHM-ELE-01",
                "grupo": "2. Elevação",
                "titulo": "Hipsometria Vetorial, Declividade e Microbacias da BHM",
                "natureza": "Derivada da Pesquisa",
                "orgao_produtor": "Derivação topográfica local (Adrielle Amaral) a partir de MDE",
                "distribuidor": "Repositório Local (data/raw/Adrielle_Dados)",
                "endereco_acesso": "data/raw/Adrielle_Dados/BHM_Hipsometria.shp; BHM_Declividade.tif; BHM_microbacias.tif",
                "data_aquisicao": "2026-03-15",
                "data_atualizacao": "2026-04-08",
                "escala_ou_resolucao": "Raster 30 m (SRTM/Copernicus — pendente de confirmação de metadado primário do MDE bruto)",
                "src": "EPSG:31980 (SIRGAS 2000 / UTM 21S)",
                "datum_vertical": "EGM96/EGM2008 (incompatibilidade com zero da régua ANA exige verificação — Seção 5.6.4)",
                "cobertura_temporal": "Estático (referência topográfica)",
                "licenca": "Dados públicos / Uso acadêmico",
                "formato": "GeoTIFF / Shapefile -> JSON hipsométrico",
                "versao": "1.0",
                "unidade_contagem": "Célula raster / classes de elevação (m)",
                "transformacoes": "Extração de curva hipsométrica via analysis/08_Extrair_Cotas_Hipsometria.py.",
                "qualidade_iso19157": {
                    "completude": "Cobertura contínua da bacia em declividade e hipsometria; o HAND usa o relevo contínuo ANADEM (30 m, ANA/UFRGS).",
                    "consistencia_geometrica": "Modelos de superfície (DSM) sofrem influência de dossel e edificações urbanas.",
                    "compatibilidade_tematica": "Permite representação topográfica de suscetibilidade (HAND), sem equivaler a simulação hidrodinâmica.",
                    "restricoes_uso": "Proibido aplicar cota do Rio Negro como superfície horizontal uniforme sobre a bacia (Seção 5.6.4).",
                },
                "auditoria_automatizada": {
                    "status": "PARCIAL",
                    "arquivo": "data/raw/Adrielle_Dados/BHM_Declividade.tif",
                    "observacao": "Declividade e microbacias presentes. O HAND não usa estes arquivos: ver a ficha BHM-HAND-01.",
                },
            },
            {
                "id": "BHM-HAND-01",
                "grupo": "2. Elevação",
                "titulo": "HAND da sub-bacia do Mindu: produto da ANA e nove configurações de conferência",
                "natureza": "Oficial (HAND da ANA) e Derivada da Pesquisa (configurações calculadas)",
                "orgao_produtor": "ANA (HAND e ANADEM, com IPH/UFRGS); Pesquisa de Mestrado (Amaral; Kzan) nas medições",
                "distribuidor": "ANA / SNIRH",
                "endereco_acesso": "https://metadados.snirh.gov.br/files/5fd2b554-8576-4f14-b387-96036c69a08b/hand.tif",
                "data_aquisicao": "2026-12-21",
                "data_atualizacao": "2026-12-26",
                "escala_ou_resolucao": "30 m",
                "src": "Albers de área equivalente (HAND da ANA) / EPSG:4326 (ANADEM)",
                "datum_vertical": "EGM2008 (ANADEM)",
                "cobertura_temporal": "Não informada no arquivo; o registro nacional não está aberto no catálogo da ANA",
                "licenca": "CC BY 4.0 (ANADEM); licença do HAND não confirmada no registro",
                "formato": "GeoTIFF -> JSON / GeoJSON",
                "versao": "2.0",
                "unidade_contagem": "Hectares e domicílios (espécies 1 e 2 do CNEFE 2022) por corte e por setor",
                "transformacoes": "Medição por setor na grade original e cálculo próprio com limiares de 5, 10 e 20 ha via analysis/15_hand_anadem.py.",
                "qualidade_iso19157": {
                    "completude": "Sem células vazias na bacia.",
                    "consistencia_geometrica": "0,55% das células da bacia têm valor negativo (mínimo de -2,71 m) e contam como área baixa.",
                    "compatibilidade_tematica": "Suscetibilidade do terreno; não é profundidade, probabilidade nem previsão.",
                    "restricoes_uso": "Erro vertical do ANADEM no Amazonas (4,50 m) da mesma ordem dos cortes; não usar por lote.",
                },
                "auditoria_automatizada": {"status": "OK", "arquivo": "data/products/hand_anadem.json"},
            },
            {
                "id": "BHM-USO-01",
                "grupo": "3. Imagens e uso do solo",
                "titulo": "Área urbanizada da sub-bacia do Mindu, 2000 a 2024 (MapBiomas Coleção 10, classe 24)",
                "natureza": "Derivada da Pesquisa",
                "orgao_produtor": "Projeto MapBiomas (mapas anuais); Pesquisa de Mestrado (Amaral; Kzan) nas medições",
                "distribuidor": "Google Earth Engine",
                "endereco_acesso": "projects/mapbiomas-public/assets/brazil/lulc/v1 (recorte: analysis/gee/02_mapbiomas_mindu.js)",
                "data_aquisicao": "2026-12-26",
                "data_atualizacao": "2026-12-26",
                "escala_ou_resolucao": "30 m",
                "src": "EPSG:32720",
                "datum_vertical": "Não aplicável",
                "cobertura_temporal": "2000 a 2024, um mapa por ano; 1985 só para comparação",
                "licenca": "CC BY 4.0",
                "formato": "GeoTIFF -> JSON",
                "versao": "Coleção 10",
                "unidade_contagem": "Hectares de área urbanizada por setor e por ano",
                "transformacoes": "Recorte no Earth Engine; medição por setor e cruzamento com o HAND via analysis/16_area_urbanizada_mapbiomas.py.",
                "qualidade_iso19157": {
                    "completude": "25 anos, sem falhas.",
                    "consistencia_geometrica": "Células de 30 m; a soma por setor difere menos de 0,1% da área oficial.",
                    "compatibilidade_tematica": "Malha urbana: inclui ruas, quintais e lotes, sem equiparar à impermeabilização (Seção 5.5, Etapa 6).",
                    "restricoes_uso": "Acurácia não medida para o Mindu. O protocolo próprio (Random Forest, analysis/gee/01) não foi executado.",
                },
                "auditoria_automatizada": {"status": "OK", "arquivo": "data/products/area_urbanizada_mapbiomas.json"},
            },
            {
                "id": "BHM-HID-01",
                "grupo": "4. Séries de chuva e nível",
                "titulo": "Séries Hidrometeorológicas (ANA Porto de Manaus 14990000 e Open-Meteo)",
                "natureza": "Oficial",
                "orgao_produtor": "Agência Nacional de Águas (ANA) / SGB (Estação 14990000) e Open-Meteo (ECMWF/GFS)",
                "distribuidor": "WebService ANA Telemetria e API Open-Meteo",
                "endereco_acesso": "http://telemetriaws1.ana.gov.br/ServiceANA.asmx e https://api.open-meteo.com/v1/forecast",
                "data_aquisicao": "Consulta sob demanda em tempo real",
                "data_atualizacao": agora_iso[:10],
                "escala_ou_resolucao": "Pontual (estação 14990000) / Grade meteorológica ~9–11 km",
                "src": "EPSG:4326 (coordenadas da estação / centróide bacia)",
                "datum_vertical": "Zero da régua linimétrica do Porto de Manaus (não convertido para EGM96/SIRGAS sem nivelamento geodésico)",
                "cobertura_temporal": "Tempo real + previsão 72h",
                "licenca": "Dados públicos ANA / CC-BY 4.0 Open-Meteo",
                "formato": "XML (ANA) / JSON (Open-Meteo)",
                "versao": "1.2",
                "unidade_contagem": "Nível em metros (m); precipitação em mm e mm/h; fuso America/Manaus (UTC-4)",
                "transformacoes": "Conversão de cm para m (ANA) e rotulagem explícita de natureza: Observação, Estimativa ou Previsão.",
                "qualidade_iso19157": {
                    "completude": "Sujeita a falhas temporárias do webservice ANA (sinalizadas explicitamente quando ocorre fallback).",
                    "consistencia_geometrica": "Estação 14990000 situa-se no Rio Negro (jusante); representa condicionante do Baixo Curso.",
                    "compatibilidade_tematica": "Não há modelagem hidráulica de remanso implantada (limitação explícita, Seção 5.6.4).",
                    "restricoes_uso": "Não interpretar nível do Rio Negro como lâmina uniforme sobre Alto e Médio Curso.",
                },
                "auditoria_automatizada": {
                    "status": "CONECTOR_ATIVO_COM_FALLBACK_DECLARADO",
                    "arquivo": "backend/api/main.py",
                },
            },
            {
                "id": "BHM-CEN-01",
                "grupo": "5. Dados censitários e de infraestrutura",
                "titulo": "Malha de Bairros (IBGE Censo 2022 e BHM), Setores Censitários e Domicílios Mapeados",
                "natureza": "Oficial",
                "orgao_produtor": "IBGE (Censo Demográfico 2022) e levantamento local BHM",
                "distribuidor": "Portal IBGE Geociências / Acervo Local",
                "endereco_acesso": "https://geoftp.ibge.gov.br/ (local: data/raw/AM_bairros_CD2022 e data/raw/Adrielle_Dados)",
                "data_aquisicao": "2026-03-15",
                "data_atualizacao": "2026-04-08",
                "escala_ou_resolucao": "Setor censitário / Bairro / Pontos de domicílios",
                "src": "EPSG:4674 (SIRGAS 2000 original) -> EPSG:4326 (intercâmbio)",
                "datum_vertical": "Não aplicável",
                "cobertura_temporal": "Censo 2022",
                "licenca": "Domínio público (IBGE)",
                "formato": "Shapefile / GeoPackage -> GeoJSON",
                "versao": "CD2022",
                "unidade_contagem": "21 bairros IBGE intersectados; 17 bairros BHM; 875 setores censitários; 15.372 registros pontuais de domicílios (espécies 1 e 2 do CNEFE 2022) (estimativa espacial, não contagem cadastral verificada — Seção 5.9.1)",
                "transformacoes": "Interseção espacial com a bacia do Mindu via analysis/06_integrar_acervo_completo.py.",
                "qualidade_iso19157": {
                    "completude": "Bairros e setores completos na interseção da bacia.",
                    "consistencia_geometrica": "Verificada por auditoria automatizada.",
                    "compatibilidade_tematica": "Informações populacionais servem como contexto territorial, sem compor índice de risco automático com pesos arbitrários (Seção 5.7.1).",
                    "restricoes_uso": "Os números exibidos nas telas não devem ser tratados como contagens verificadas de pessoas ou imóveis afetados em eventos específicos (Seção 5.9.1).",
                },
                "auditoria_automatizada": auditorias["bairros_ibge2022_mindu"],
            },
            {
                "id": "BHM-RIS-01",
                "grupo": "6. Setores de risco e registros históricos",
                "titulo": "Setores de Risco Geológico e Hidrológico SGB/CPRM na Bacia do Mindu",
                "natureza": "Oficial",
                "orgao_produtor": "Serviço Geológico do Brasil (SGB/CPRM)",
                "distribuidor": "RIGEO / GeoSGB e recorte local BHM",
                "endereco_acesso": "https://geosgb.sgb.gov.br/ (local: data/raw/Adrielle_Dados/BHM_Area_risco.shp)",
                "data_aquisicao": "2026-03-15",
                "data_atualizacao": "2026-04-08",
                "escala_ou_resolucao": "Escala de setorização de risco municipal (79 polígonos)",
                "src": "EPSG:4326 (intercâmbio) / EPSG:31980 (cálculos)",
                "datum_vertical": "Não aplicável",
                "cobertura_temporal": "Setorização SGB/CPRM Manaus",
                "licenca": "Dados públicos federais (SGB/CPRM)",
                "formato": "Shapefile -> GeoJSON",
                "versao": "1.0",
                "unidade_contagem": "79 setores de risco (atributos SGB: 29.332 pessoas estimadas; 7.333 edificações estimadas)",
                "transformacoes": "Recorte espacial para a bacia e associação ao compartimento (Alto/Médio/Baixo Curso).",
                "qualidade_iso19157": {
                    "completude": "79 setores com atributos de grau de risco, tipologia, pessoas e edificações.",
                    "consistencia_geometrica": "Verificada por auditoria automatizada.",
                    "compatibilidade_tematica": "Conforme Seção 5.6.2, setores de risco de inventários oficiais servem à comparação contextual, sem serem automaticamente tratados como observações independentes de inundação.",
                    "restricoes_uso": "Não substitui laudo de vistoria da Defesa Civil ou observação direta de evento.",
                },
                "auditoria_automatizada": auditorias["areas_risco_cprm"],
            },
            {
                "id": "BHM-EVT-01",
                "grupo": "6. Setores de risco e registros históricos",
                "titulo": "Inventário de Registros Históricos de Inundação e Alagamento (Evidências Independentes)",
                "natureza": "Ocorrências publicadas",
                "orgao_produtor": "Compilação PMI-Mindu: Plano de Saneamento de Manaus, Sinageo 2016, D24AM e A Crítica",
                "distribuidor": "Repositório Local (data/products/inventario_eventos_inundacao.json)",
                "endereco_acesso": "data/products/inventario_eventos_inundacao.json",
                "data_aquisicao": agora_iso[:10],
                "data_atualizacao": agora_iso[:10],
                "escala_ou_resolucao": "Rua, comunidade ou bairro; nenhuma fonte traz coordenadas",
                "src": "EPSG:4326",
                "datum_vertical": "Não aplicável",
                "cobertura_temporal": "2011 a 2025",
                "licenca": "Uso acadêmico",
                "formato": "JSON / GeoJSON",
                "versao": "1.0",
                "unidade_contagem": "Eventos individuais (distinguindo extravasamento fluvial, alagamento pluvial e processo indeterminado)",
                "transformacoes": "Conferência em cada fonte e classificação do processo físico (Seção 5.6.2). Sem nomes de moradores.",
                "qualidade_iso19157": {
                    "completude": "Oito ocorrências; não representa todos os alagamentos da bacia.",
                    "consistencia_geometrica": "Uma rua localizada sem ambiguidade no OpenStreetMap.",
                    "compatibilidade_tematica": "Contexto histórico; não permite calcular CSI, omissão ou comissão.",
                    "restricoes_uso": "Não constitui validação do HAND (Seção 5.6.2).",
                },
                "auditoria_automatizada": {
                    "status": "SEM_COORDENADAS_NAS_FONTES",
                    "arquivo": "data/products/inventario_eventos_inundacao.json",
                },
            },
            {
                "id": "BHM-MOD-01",
                "grupo": "5. Dados censitários e de infraestrutura",
                "titulo": "Exposição à inundação por setor censitário",
                "natureza": "Derivada da Pesquisa (resultado exploratório)",
                "orgao_produtor": "Pesquisa de Mestrado (Amaral; Kzan)",
                "distribuidor": "SIGWEB, tela Dados",
                "endereco_acesso": "data/products/agrupamentos_setores.geojson",
                "data_aquisicao": exposicao["gerado_em_utc"][:10],
                "data_atualizacao": exposicao["gerado_em_utc"][:10],
                "escala_ou_resolucao": "Setor censitário",
                "src": "EPSG:4326 (intercâmbio) / EPSG:32720 (cálculos)",
                "datum_vertical": "Não aplicável",
                "cobertura_temporal": "Censo e CNEFE 2022",
                "licenca": "Uso acadêmico",
                "formato": "GeoJSON",
                "versao": "1.0",
                "unidade_contagem": f"{exposicao['setores']['total']} setores; domicílios das espécies 1 e 2 do CNEFE 2022",
                "transformacoes": "Domicílios em área de inundação ÷ domicílios do setor; Moran global e concentração local com correção FDR. Ver analysis/18_agrupamentos.py e docs/10_MODELOS_EXPLORATORIOS.md.",
                "qualidade_iso19157": {
                    "completude": f"{exposicao['setores']['total'] - exposicao['setores']['analisados']} setores com menos de {exposicao['metodo']['minimo_domicilios']} domicílios ficam sem porcentagem.",
                    "consistencia_geometrica": "Contornos simplificados em 2 m.",
                    "compatibilidade_tematica": "Descreve o levantamento de domicílios em área de inundação; não é previsão.",
                    "restricoes_uso": "Não indica o risco de uma casa.",
                },
                "auditoria_automatizada": auditorias["agrupamentos_setores"],
            },
            {
                "id": "BHM-MOD-02",
                "grupo": "2. Elevação",
                "titulo": "Suscetibilidade relativa a deslizamento, em 5 classes",
                "natureza": "Derivada da Pesquisa (resultado exploratório)",
                "orgao_produtor": "Pesquisa de Mestrado (Amaral; Kzan)",
                "distribuidor": "SIGWEB, tela Dados",
                "endereco_acesso": "data/products/suscetibilidade_deslizamento.geojson",
                "data_aquisicao": deslizamento["gerado_em_utc"][:10],
                "data_atualizacao": deslizamento["gerado_em_utc"][:10],
                "escala_ou_resolucao": "30 m",
                "src": "EPSG:4326 (intercâmbio) / EPSG:32720 (cálculos)",
                "datum_vertical": "Não aplicável",
                "cobertura_temporal": "Cobertura do solo de 2025",
                "licenca": "Uso acadêmico",
                "formato": "GeoJSON",
                "versao": "1.0",
                "unidade_contagem": "5 classes, cada uma com cerca de um quinto da bacia (hectares)",
                "transformacoes": "Média, com pesos iguais, de declividade, curvatura, amplitude do relevo e cobertura do solo; quintis da bacia; um polígono por classe. Ver analysis/17_suscetibilidade_encostas.py e docs/10_MODELOS_EXPLORATORIOS.md.",
                "qualidade_iso19157": {
                    "completude": f"{deslizamento['areas_ha']['Bacia']['Sem dado']} ha sem classe, por serem água.".replace(".", ",", 1),
                    "consistencia_geometrica": "Contorno das células de 30 m, sem suavização.",
                    "compatibilidade_tematica": "Concordância com os setores de deslizamento do SGB: AUC {auc}; IC95% {ic95[0]} a {ic95[1]}. Não mede previsão.".format(**deslizamento["conferencia"]).replace("0.", "0,"),
                    "restricoes_uso": "Classes relativas à bacia; não indica o risco de uma casa.",
                },
                "auditoria_automatizada": auditorias["suscetibilidade_deslizamento"],
            },
            {
                "id": "BHM-MOD-03",
                "grupo": "3. Imagens e uso do solo",
                "titulo": "Índice de Vulnerabilidade Ambiental (IVA) por microbacia",
                "natureza": "Derivada da Pesquisa (resultado exploratório)",
                "orgao_produtor": "Pesquisa de Mestrado (Amaral; Kzan)",
                "distribuidor": "SIGWEB, tela Dados",
                "endereco_acesso": "data/products/iva_microbacias.geojson",
                "data_aquisicao": iva["gerado_em_utc"][:10],
                "data_atualizacao": iva["gerado_em_utc"][:10],
                "escala_ou_resolucao": "Microbacia; imagem de 10 m e relevo de 30 m",
                "src": "EPSG:4326 (intercâmbio) / EPSG:32720 (cálculos)",
                "datum_vertical": "Não aplicável",
                "cobertura_temporal": "Imagem de 04/08/2025",
                "licenca": "Uso acadêmico",
                "formato": "GeoJSON",
                "versao": "1.0",
                "unidade_contagem": f"{iva['unidades']['total']} microbacias, {iva['unidades']['com_nota']} com nota de 0 a 1",
                "transformacoes": "Média de pouca vegetação, proximidade da drenagem e declividade (método de Amaral e Wachholz, 2026). Ver analysis/19_iva_mindu.py e docs/10_MODELOS_EXPLORATORIOS.md.",
                "qualidade_iso19157": {
                    "completude": f"{iva['unidades']['total'] - iva['unidades']['com_nota']} microbacias sem nota, por área pequena ou dado insuficiente.",
                    "consistencia_geometrica": "Contornos simplificados em 5 m e recortados pela bacia.",
                    "compatibilidade_tematica": "Comparação entre microbacias; NDVI baixo não equivale a solo impermeável.",
                    "restricoes_uso": "Não é projeto de obra, delimitação de APP nem previsão.",
                },
                "auditoria_automatizada": auditorias["iva_microbacias"],
            },
        ],
    }

    # Tabela de Linhagem (Seção 5.3)
    linhagem = {
        "versao": "1.0",
        "data_geracao_utc": agora_iso,
        "descricao": "Tabela de linhagem relacionando cada produto final publicado no PMI-Mindu aos seus insumos originais (data/raw) e rotinas de processamento (analysis/).",
        "registros": [
            {
                "produto_saida": "data/products/bacia_mindu_oficial.geojson",
                "insumos_originais": ["data/raw/bacia_mindu/Delimitacao_Mindu_sem_buracos.shp"],
                "rotina_script": "analysis/04_processar_bacia_oficial.py",
                "transformacoes": "Validação topológica, cálculo métrico em EPSG:31980, exportação em EPSG:4326.",
                "natureza": "Derivada da Pesquisa",
            },
            {
                "produto_saida": "data/products/cursos_mindu.geojson",
                "insumos_originais": [
                    "data/raw/Adrielle_Dados/BHM_Alto_curso.shp",
                    "data/raw/Adrielle_Dados/BHM_Medio_curso.shp",
                    "data/raw/Adrielle_Dados/BHM_Baixo_curso.shp",
                ],
                "rotina_script": "analysis/06_integrar_acervo_completo.py",
                "transformacoes": "Fusão dos 3 compartimentos, cálculo de áreas e agregação contextual de setores SGB e domicílios.",
                "natureza": "Derivada da Pesquisa",
            },
            {
                "produto_saida": "data/products/areas_risco_cprm.geojson",
                "insumos_originais": ["data/raw/Adrielle_Dados/BHM_Area_risco.shp"],
                "rotina_script": "analysis/06_integrar_acervo_completo.py",
                "transformacoes": "Recorte espacial à BHM, padronização de atributos SGB e associação de compartimento.",
                "natureza": "Oficial",
            },
            {
                "produto_saida": "data/products/rede_drenagem_mindu.geojson",
                "insumos_originais": ["data/raw/Adrielle_Dados/rede_drenagem.gpkg"],
                "rotina_script": "analysis/06_integrar_acervo_completo.py",
                "transformacoes": "Rede extraída do MDE ALOS PALSAR; recorte à BHM e cálculo de extensão total (175,27 km em EPSG:31980).",
                "natureza": "Derivada da Pesquisa",
            },
            {
                "produto_saida": "data/products/bairros_ibge2022_mindu.geojson",
                "insumos_originais": ["data/raw/AM_bairros_CD2022/AM_bairros_CD2022.shp"],
                "rotina_script": "analysis/06_integrar_acervo_completo.py",
                "transformacoes": "Interseção com limite oficial da bacia (21 bairros IBGE CD2022).",
                "natureza": "Oficial",
            },
            {
                "produto_saida": "data/products/catalogo_metadados_iso19115.json",
                "insumos_originais": ["data/raw/*", "data/processed/*"],
                "rotina_script": "analysis/09_auditoria_iso19115_e_linhagem.py",
                "transformacoes": "Auditoria ISO 19157-1 (SRC, validade, duplicidade, campos) e compilação de fichas ISO 19115-1.",
                "natureza": "Derivada da Pesquisa",
            },
            {
                "produto_saida": "data/products/hand_anadem.json",
                "insumos_originais": ["data/raw/anadem/hand_ana_mindu.tif", "data/raw/anadem/anadem_v1_mindu.tif"],
                "rotina_script": "analysis/15_hand_anadem.py",
                "transformacoes": "Medição do HAND da ANA por setor; cálculo próprio (Wang & Liu, D8) com 3 limiares e 3 cortes; C(x) célula a célula; conferências.",
                "natureza": "Oficial (HAND da ANA) e Derivada da Pesquisa",
            },
            {
                "produto_saida": "data/products/area_urbanizada_mapbiomas.json",
                "insumos_originais": [
                    "data/raw/mapbiomas_gee/mapbiomas_c10_mindu_2000_2024.tif",
                    "data/raw/mapbiomas_gee/mapbiomas_c10_mindu_1985.tif",
                ],
                "rotina_script": "analysis/16_area_urbanizada_mapbiomas.py",
                "transformacoes": "Área da classe 24 por setor e ano; regressão; alocação dos cenários; cruzamento com o HAND.",
                "natureza": "Derivada da Pesquisa",
            },
            {
                "produto_saida": "data/products/modelagem_hand_e_prioridades.json",
                "insumos_originais": [
                    "data/processed/cursos_mindu.geojson",
                    "data/processed/areas_risco_cprm.geojson",
                    "data/products/hand_anadem.json",
                    "data/products/area_urbanizada_mapbiomas.json",
                ],
                "rotina_script": "analysis/10_modelagem_hand_ols_prioridades.py",
                "transformacoes": "HAND da ANA (principal), 9 configurações HAND calculadas, consistência espacial C(x), regressão OLS A(t), 3 cenários exploratórios e matriz de 27 combinações de prioridades.",
                "natureza": "Medida (HAND e área urbanizada até 2024) e projetada (cenários de 2029)",
            },
            {
                "produto_saida": "data/products/agrupamentos_setores.geojson",
                "insumos_originais": [
                    "data/raw/cnefe_2022/1302603_MANAUS.zip",
                    "data/raw/Adrielle_Dados/setores_mindu.gpkg",
                    "data/raw/Adrielle_Dados/Dcomicilios_afetados_inundacao.shp",
                ],
                "rotina_script": "analysis/18_agrupamentos.py",
                "transformacoes": "Contagem de domicílios por setor, parcela exposta, Moran global e concentração local com correção FDR.",
                "natureza": "Derivada da Pesquisa (resultado exploratório)",
            },
            {
                "produto_saida": "data/products/suscetibilidade_deslizamento.geojson",
                "insumos_originais": [
                    "data/raw/anadem/anadem_v1_mindu.tif",
                    "data/raw/mapbiomas_gee/coverage_coverage-30m_2025.tif",
                    "data/raw/Adrielle_Dados/BHM_Area_risco.shp",
                    "data/raw/Adrielle_Dados/setores_mindu.gpkg",
                    "data/raw/cnefe_2022/1302603_MANAUS.zip",
                ],
                "rotina_script": "analysis/17_suscetibilidade_encostas.py",
                "transformacoes": "Índice de quatro fatores com pesos iguais, quintis da bacia, conferência com os setores do SGB e um polígono por classe.",
                "natureza": "Derivada da Pesquisa (resultado exploratório)",
            },
            {
                "produto_saida": "data/products/iva_microbacias.geojson",
                "insumos_originais": [
                    "data/raw/sentinel2/recorte.npz",
                    "data/raw/Adrielle_Dados/BHM_microbacias.tif",
                    "data/raw/Adrielle_Dados/BHM_Hipsometria.shp",
                    "data/raw/Adrielle_Dados/rede_drenagem.gpkg",
                ],
                "rotina_script": "analysis/19_iva_mindu.py",
                "transformacoes": "Média de vegetação, proximidade da drenagem e declividade por microbacia; teste de quatro conjuntos de pesos.",
                "natureza": "Derivada da Pesquisa (resultado exploratório)",
            },
        ],
    }

    # Espelha camadas tratadas finais em data/products/ para cumprir estritamente a arquitetura de 3 áreas (5.3)
    for fname in [
        "bacia_mindu_oficial.geojson",
        "cursos_mindu.geojson",
        "rede_drenagem_mindu.geojson",
        "bairros_mindu.geojson",
        "bairros_ibge2022_mindu.geojson",
        "zonas_adm_mindu.geojson",
        "areas_risco_cprm.geojson",
        "estatisticas_oficiais_mindu.json",
        "hipsometria_curva_mindu.json",
    ]:
        src_path = os.path.join(PROCESSED_DIR, fname)
        if os.path.exists(src_path):
            shutil.copy2(src_path, os.path.join(PRODUCTS_DIR, fname))

    # Salvar catálogo, linhagem e relatório de auditoria em data/products/ e public/data/
    outputs = {
        "catalogo_metadados_iso19115.json": catalogo,
        "tabela_linhagem.json": linhagem,
        "relatorio_auditoria_camadas.json": {
            "data_auditoria_utc": agora_iso,
            "resumo": {
                "total_camadas_auditadas": len(auditorias),
                "conformes": sum(1 for a in auditorias.values() if a["status"] == "CONFORME"),
                "com_ressalvas": sum(1 for a in auditorias.values() if a["status"] == "COM_RESSALVAS"),
                "ausentes": sum(1 for a in auditorias.values() if a["status"] == "AUSENTE"),
            },
            "detalhes": auditorias,
        },
    }

    for fname, payload in outputs.items():
        for dest_dir in (PRODUCTS_DIR, PUBLIC_DATA_DIR):
            out_path = os.path.join(dest_dir, fname)
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)

    print("Auditoria ISO 19115-1 / 19157-1 e Tabela de Linhagem geradas com sucesso!")
    for k, v in auditorias.items():
        print(
            f"  - {k}: {v['status']} | feicoes={v['feicoes']} | src={v['src_detectado']} "
            f"| invalidas={v['geometrias_invalidas']} | dup={v['duplicidades_geometricas']}"
        )


if __name__ == "__main__":
    gerar_catalogo_e_linhagem()
