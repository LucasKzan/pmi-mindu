#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
11_verificar_servicos_wms.py
===============================================================================
Consulta documentos GetCapabilities de provedores WMS oficiais (Seção 5.4),
extraindo endereço, versão, camadas disponíveis, estilos, sistemas de
referência (CRS/SRS), créditos e status real de disponibilidade/tempo de resposta.

Diretriz 5.4:
  - O WMS é utilizado exclusivamente para visualização e conferência;
    não substitui acesso a geometrias e atributos (WFS / OGC API - Features)
    para cálculos analíticos.
  - Indisponibilidades ou limitações são registradas explicitamente no inventário.
"""

import json
import os
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PRODUCTS_DIR = os.path.join(BASE_DIR, "data", "products")
PUBLIC_DATA_DIR = os.path.join(BASE_DIR, "frontend", "sigweb-dashboard", "public", "data")

PROVEDORES_WMS = [
    {
        "id": "WMS-IBGE-01",
        "nome": "IBGE — GeoServiços (BC250 / Malhas Territoriais)",
        "orgao": "Instituto Brasileiro de Geografia e Estatística (IBGE)",
        "url_base": "https://geoservicos.ibge.gov.br/geoserver/wms",
        "versao_solicitada": "1.3.0",
        "camada_referencia": "CGEO:AN_BC250_2023_lml_unidade_federacao_a",
        "creditos": "IBGE — GeoServiços WMS (CC-BY / Domínio Público)",
        "finalidade": "Conferência visual de limites territoriais oficiais",
    },
    {
        "id": "WMS-INPE-01",
        "nome": "INPE TerraBrasilis — Desmatamento / Amazônia Legal (PRODES)",
        "orgao": "Instituto Nacional de Pesquisas Espaciais (INPE)",
        "url_base": "https://terrabrasilis.dpi.inpe.br/geoserver/prodes-legal-amz/wms",
        "versao_solicitada": "1.3.0",
        "camada_referencia": "prodes-legal-amz:yearly_deforestation",
        "creditos": "INPE — Programa PRODES / TerraBrasilis",
        "finalidade": "Conferência visual de cobertura florestal e desmatamento na Amazônia Legal",
    },
    {
        "id": "WMS-ANA-01",
        "nome": "ANA — SNIRH / Metadados Hidrográficos (GeoServer)",
        "orgao": "Agência Nacional de Águas e Saneamento Básico (ANA)",
        "url_base": "https://geoservicos.ana.gov.br/geoserver/wms",
        "versao_solicitada": "1.3.0",
        "camada_referencia": "SNIRH:BHO_CursosDagua",
        "creditos": "ANA — Sistema Nacional de Informações sobre Recursos Hídricos (SNIRH)",
        "finalidade": "Conferência visual da Base Hidrográfica Ottocodificada (BHO)",
    },
    {
        "id": "WMS-SGB-01",
        "nome": "SGB/CPRM — GeoSGB (Carta Geológica e Áreas de Risco)",
        "orgao": "Serviço Geológico do Brasil (SGB/CPRM)",
        "url_base": "https://geoportal.sgb.gov.br/server/services/geologia/Carta_Geologica_Brasil_Milionesimo/MapServer/WMSServer",
        "versao_solicitada": "1.3.0",
        "camada_referencia": "0",
        "creditos": "SGB/CPRM — GeoSGB",
        "finalidade": "Conferência visual de contexto geológico/geomorfológico",
    },
]


def _local_name(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def consultar_getcapabilities(prov: dict, timeout_s: float = 8.0) -> dict:
    url_cap = f"{prov['url_base']}?service=WMS&request=GetCapabilities&version={prov['versao_solicitada']}"
    t0 = time.perf_counter()
    resultado = {
        "id": prov["id"],
        "nome": prov["nome"],
        "orgao": prov["orgao"],
        "url_base": prov["url_base"],
        "url_getcapabilities": url_cap,
        "creditos": prov["creditos"],
        "finalidade": prov["finalidade"],
        "uso_metodologico": "Visualização e conferência apenas (OGC WMS retorna imagem; não utilizado para cálculos geométricos — Seção 5.4).",
        "status": "INDISPONIVEL",
        "http_status": None,
        "tempo_resposta_ms": None,
        "versao_detectada": None,
        "titulo_servico": None,
        "srs_crs_suportados": [],
        "camadas_amostra": [],
        "total_camadas_capabilities": 0,
        "camada_referencia": prov["camada_referencia"],
        "camada_referencia_encontrada": False,
        "estilos_camada_referencia": [],
        "restricoes_acesso": None,
        "erro": None,
        "data_teste_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    try:
        req = urllib.request.Request(
            url_cap,
            headers={"User-Agent": "PMI-MINDU-WMS-Auditor/1.0 (Pesquisa Academica)"},
        )
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            resultado["http_status"] = resp.status
            xml_bytes = resp.read()
            resultado["tempo_resposta_ms"] = round((time.perf_counter() - t0) * 1000, 1)

        root = ET.fromstring(xml_bytes)
        resultado["versao_detectada"] = root.attrib.get("version", prov["versao_solicitada"])

        # Extrair título e restrições de acesso do Service
        for elem in root.iter():
            ln = _local_name(elem.tag)
            if ln == "Service":
                for child in elem:
                    cln = _local_name(child.tag)
                    if cln == "Title" and child.text:
                        resultado["titulo_servico"] = child.text.strip()
                    elif cln == "AccessConstraints" and child.text:
                        resultado["restricoes_acesso"] = child.text.strip()
                break

        # Extrair CRS/SRS e Camadas
        crs_set = set()
        camadas = []
        for elem in root.iter():
            ln = _local_name(elem.tag)
            if ln in ("CRS", "SRS") and elem.text:
                crs_set.add(elem.text.strip())
            elif ln == "Layer":
                nome_elem = None
                titulo_elem = None
                estilos = []
                for ch in elem:
                    cln = _local_name(ch.tag)
                    if cln == "Name" and ch.text:
                        nome_elem = ch.text.strip()
                    elif cln == "Title" and ch.text:
                        titulo_elem = ch.text.strip()
                    elif cln == "Style":
                        for st in ch:
                            if _local_name(st.tag) == "Name" and st.text:
                                estilos.append(st.text.strip())
                if nome_elem:
                    camadas.append({"name": nome_elem, "title": titulo_elem or nome_elem, "styles": estilos})
                    if nome_elem == prov["camada_referencia"]:
                        resultado["camada_referencia_encontrada"] = True
                        resultado["estilos_camada_referencia"] = estilos

        resultado["srs_crs_suportados"] = sorted(list(crs_set))[:12]
        resultado["total_camadas_capabilities"] = len(camadas)
        resultado["camadas_amostra"] = camadas[:8]
        # Se a camada de referência não existir exatamente com esse nome, aponta a primeira disponível como alternativa
        if not resultado["camada_referencia_encontrada"] and camadas:
            resultado["camada_alternativa_sugerida"] = camadas[0]["name"]
        resultado["status"] = "ONLINE"
    except Exception as e:
        resultado["tempo_resposta_ms"] = round((time.perf_counter() - t0) * 1000, 1)
        resultado["erro"] = str(e)[:220]
        resultado["status"] = "INDISPONIVEL"

    return resultado


def executar_auditoria_wms():
    relatorio = {
        "data_verificacao_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "nota_metodologica_5_4": (
            "Serviços OGC WMS consultados via GetCapabilities para visualização e conferência "
            "cartográfica. A indisponibilidade de qualquer provedor externo é registrada explicitamente "
            "e não compromete as camadas locais em data/products/. Cálculos analíticos utilizam "
            "exclusivamente dados vetoriais/matriciais com geometria e atributos auditados."
        ),
        "provedores": [consultar_getcapabilities(p) for p in PROVEDORES_WMS],
    }

    for dest_dir in (PRODUCTS_DIR, PUBLIC_DATA_DIR):
        out_path = os.path.join(dest_dir, "servicos_wms_verificados.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(relatorio, f, ensure_ascii=False, indent=2)

    print("Verificação WMS GetCapabilities concluída:")
    for p in relatorio["provedores"]:
        print(
            f"  - {p['id']} ({p['orgao']}): {p['status']} | "
            f"camadas={p['total_camadas_capabilities']} | tempo={p['tempo_resposta_ms']}ms"
            + (f" | erro={p['erro']}" if p["erro"] else "")
        )


if __name__ == "__main__":
    executar_auditoria_wms()
