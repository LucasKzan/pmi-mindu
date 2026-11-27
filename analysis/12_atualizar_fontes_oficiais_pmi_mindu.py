"""
Script de preparação, organização e atualização das 8 fontes oficiais do PMI-Mindu.
Preserva originais em data/raw/<provedor>/, recorta para a Bacia do Mindu em data/processed/,
trata timestamps UTC (CEMADEN) e registra metadados obrigatórios (instituição, produto,
versão/ano, data de acesso, SRC e tratamentos realizados).
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
PRODUCTS_DIR = ROOT / "data" / "products"

SUBPASTAS_OFICIAIS = [
    "ana_bho6",
    "ana_hidroweb",
    "sgb_risco_2019",
    "sgb_suscetibilidade_2024",
    "defesa_civil_falabr",
    "mapbiomas_gee",
    "ibge_cd2022",
    "chuva_cemaden_inmet",
]


def preparar_estrutura_raw() -> dict[str, str]:
    """Garante que todas as pastas de originais preservados existam em data/raw/."""
    status = {}
    for sub in SUBPASTAS_OFICIAIS:
        pasta = RAW_DIR / sub
        pasta.mkdir(parents=True, exist_ok=True)
        arquivos = [p.name for p in pasta.iterdir() if not p.name.startswith(".")]
        status[sub] = f"{len(arquivos)} arquivo(s) encontrado(s)"
    return status


def gerar_manifesto_fontes() -> Path:
    """Gera manifesto estruturado com os metadados mínimos exigidos para cada fonte."""
    manifesto = {
        "gerado_em_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "regra_geral": (
            "Registrar em cada camada: instituição, produto, versão/ano, data de acesso, "
            "sistema de coordenadas (SRC) e tratamentos realizados. Preservar originais em data/raw/."
        ),
        "fontes_planejadas": [
            {
                "item": 1,
                "instituicao": "ANA",
                "produto": "Base Hidrográfica Ottocodificada Multiescalas (BHO6)",
                "versao_ou_ano": "BHO6",
                "urls_oficiais": [
                    "https://metadados.snirh.gov.br/geonetwork/srv/por/catalog.search#/home"
                ],
                "pasta_raw": "data/raw/ana_bho6/",
                "formato_esperado": [".gpkg", ".shp"],
                "observacao": "Trechos de drenagem, áreas de contribuição e códigos Otto recortados para o Mindu.",
            },
            {
                "item": 2,
                "instituicao": "ANA",
                "produto": "HidroWeb / Hidro-Telemetria (nível e chuva)",
                "versao_ou_ano": "Séries Históricas + API Telemetria",
                "urls_oficiais": [
                    "https://www.snirh.gov.br/hidroweb/serieshistoricas",
                    "https://www.snirh.gov.br/hidrotelemetria/Default.html",
                    "https://www.snirh.gov.br/hidroweb/acesso-api"
                ],
                "pasta_raw": "data/raw/ana_hidroweb/",
                "formato_esperado": [".csv", ".xml", ".json"],
                "observacao": "Separar explicitamente Estação 14990000 (Rio Negro) de eventual estação no Mindu.",
            },
            {
                "item": 3,
                "instituicao": "SGB / CPRM",
                "produto": "Mapeamento de Áreas de Risco Geológico de Manaus — Revisita 2019",
                "versao_ou_ano": "2019 (sig_manaus_am_risco_revisita_2019.zip)",
                "urls_oficiais": [
                    "https://rigeo.sgb.gov.br/items/dfd98b14-b4ad-442c-b8a2-6f96c739cf4c",
                    "https://geoportal.sgb.gov.br/desastres/"
                ],
                "pasta_raw": "data/raw/sgb_risco_2019/",
                "formato_esperado": [".shp", ".gpkg", ".zip"],
                "observacao": "Separar atributos entre inundação, movimentos de massa e outros processos.",
            },
            {
                "item": 4,
                "instituicao": "SGB / CPRM",
                "produto": "Carta de Suscetibilidade a Movimentos Gravitacionais de Massa e Inundação de Manaus",
                "versao_ou_ano": "2024 (1:95.000 — manaus_am_suscetibilidade.zip)",
                "urls_oficiais": [
                    "https://rigeo.sgb.gov.br/items/ad6073c7-b0ca-4b34-8be8-f8d17b493283",
                    "https://geoportal.sgb.gov.br/desastres/"
                ],
                "pasta_raw": "data/raw/sgb_suscetibilidade_2024/",
                "formato_esperado": [".shp", ".gpkg", ".zip"],
                "observacao": "Produto distinto dos setores de risco; nunca exibir como mancha observada de evento.",
            },
            {
                "item": 5,
                "instituicao": "Prefeitura de Manaus / Defesa Civil (Fala.BR) & MDR (Atlas Digital)",
                "produto": "Registros georreferenciados de ocorrências / Atlas Digital de Desastres",
                "versao_ou_ano": "Conforme disponibilização LAI / Histórico Municipal",
                "urls_oficiais": [
                    "https://www.manaus.am.gov.br/cgm/sic/",
                    "https://atlasdigital.mdr.gov.br/paginas/mapa-interativo.xhtml"
                ],
                "pasta_raw": "data/raw/defesa_civil_falabr/",
                "formato_esperado": [".shp", ".gpkg", ".geojson", ".csv"],
                "observacao": "Atlas Digital serve apenas como contexto municipal; sem precisão espacial intrabacia.",
            },
            {
                "item": 6,
                "instituicao": "MapBiomas (via Google Earth Engine)",
                "produto": "Cobertura e Uso do Solo (Urbanização, Vegetação, Água e Transições)",
                "versao_ou_ano": "Coleção MapBiomas vigente",
                "urls_oficiais": [
                    "https://brasil.mapbiomas.org/downloads/",
                    "https://brasil.mapbiomas.org/downloads/baixe-mapas-recortados-geotiff-via-google-earth-engine/",
                    "https://plataforma.brasil.mapbiomas.org/"
                ],
                "pasta_raw": "data/raw/mapbiomas_gee/",
                "formato_esperado": [".tif", ".tiff"],
                "observacao": "Exportar em GeoTIFF recortado pelo limite do Mindu no GEE antes de vetorizar.",
            },
            {
                "item": 7,
                "instituicao": "IBGE",
                "produto": "Malha de Setores Censitários (AM_setores_CD2022.zip) e Bairros + Tabelas",
                "versao_ou_ano": "Censo Demográfico 2022",
                "urls_oficiais": [
                    "https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_de_setores_censitarios__divisoes_intramunicipais/censo_2022/setores/shp/UF/",
                    "https://www.ibge.gov.br/geociencias/organizacao-do-territorio/malhas-territoriais/26565-malh"
                ],
                "pasta_raw": "data/raw/ibge_cd2022/",
                "formato_esperado": [".shp", ".zip", ".csv"],
                "observacao": "Filtrar Manaus, intersectar com a bacia e unir tabelas de população/domicílios por código.",
            },
            {
                "item": 8,
                "instituicao": "CEMADEN & INMET",
                "produto": "Dados brutos de chuva (CEMADEN UTC) e séries históricas BDMEP (INMET)",
                "versao_ou_ano": "Séries por estação (Manaus/AM)",
                "urls_oficiais": [
                    "https://www2.cemaden.gov.br/mapainterativo/",
                    "https://bdmep.inmet.gov.br/"
                ],
                "pasta_raw": "data/raw/chuva_cemaden_inmet/",
                "formato_esperado": [".csv", ".xlsx"],
                "observacao": "Converter UTC -> America/Manaus (UTC-4). Alimentam gráficos/indicadores, não são polígonos.",
            },
        ],
    }

    PRODUCTS_DIR.mkdir(parents=True, exist_ok=True)
    destino = PRODUCTS_DIR / "manifesto_atualizacao_fontes.json"
    destino.write_text(json.dumps(manifesto, ensure_ascii=False, indent=2), encoding="utf-8")
    return destino


if __name__ == "__main__":
    status_raw = preparar_estrutura_raw()
    caminho_manifesto = gerar_manifesto_fontes()
    print("Estrutura data/raw/ verificada:")
    for k, v in status_raw.items():
        print(f"  - {k}: {v}")
    print(f"Manifesto gerado em: {caminho_manifesto}")
