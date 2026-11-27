"""
Processador de séries pluviométricas CEMADEN (UTC -> America/Manaus UTC-4) e INMET (BDMEP).
Preserva originais em data/raw/chuva_cemaden_inmet/ e gera série padronizada em
data/products/series_chuva_cemaden_inmet.json para gráficos e indicadores.
Nota: Dados de chuva alimentam gráficos e indicadores; NÃO constituem polígonos de inundação.
"""

from __future__ import annotations

import csv
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_CHUVA_DIR = ROOT / "data" / "raw" / "chuva_cemaden_inmet"
PRODUCTS_DIR = ROOT / "data" / "products"


def _utc_para_manaus(ts_str: str) -> str:
    """Converte timestamp UTC (ISO ou YYYY-MM-DD HH:MM:SS) para America/Manaus (UTC-4)."""
    limpo = ts_str.strip().replace("Z", "")
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M"):
        try:
            dt_utc = datetime.strptime(limpo, fmt).replace(tzinfo=timezone.utc)
            dt_manaus = dt_utc - timedelta(hours=4)
            return dt_manaus.strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue
    return ts_str.strip()


def processar_arquivos_chuva() -> dict:
    RAW_CHUVA_DIR.mkdir(parents=True, exist_ok=True)
    arquivos = sorted(RAW_CHUVA_DIR.glob("*.csv"))

    registros_cemaden = []
    registros_inmet = []
    inconsistencias = []

    for arq in arquivos:
        nome_lower = arq.name.lower()
        with arq.open("r", encoding="utf-8-sig", errors="replace") as f:
            amostra = f.read(1024)
            f.seek(0)
            delim = ";" if amostra.count(";") >= amostra.count(",") else ","
            reader = csv.DictReader(f, delimiter=delim)
            for idx, row in enumerate(reader, start=1):
                if "cemaden" in nome_lower:
                    data_utc = row.get("datahora") or row.get("data_hora") or row.get("DataHora") or ""
                    valor_str = (row.get("valorMedida") or row.get("chuva") or row.get("valor") or "0").replace(",", ".")
                    try:
                        chuva_mm = float(valor_str)
                        if chuva_mm < 0 or chuva_mm > 300:
                            inconsistencias.append({"arquivo": arq.name, "linha": idx, "motivo": f"Valor fora da faixa: {chuva_mm}"})
                            continue
                    except ValueError:
                        inconsistencias.append({"arquivo": arq.name, "linha": idx, "motivo": f"Valor não numérico: {valor_str}"})
                        continue
                    registros_cemaden.append({
                        "estacao": row.get("nomeEstacao") or row.get("codEstacao") or "CEMADEN-Manaus",
                        "data_hora_manaus": _utc_para_manaus(data_utc),
                        "fuso": "America/Manaus (UTC-4)",
                        "chuva_mm": round(chuva_mm, 2),
                    })
                else:
                    data_str = row.get("Data") or row.get("DATA") or row.get("data") or ""
                    valor_str = (row.get("PRECIPITAÇÃO TOTAL, HORÁRIO (mm)") or row.get("chuva") or row.get("precipitacao") or "0").replace(",", ".")
                    try:
                        chuva_mm = float(valor_str) if valor_str else 0.0
                    except ValueError:
                        chuva_mm = 0.0
                    registros_inmet.append({
                        "estacao": row.get("Estacao") or "INMET-BDMEP-Manaus",
                        "data": data_str.strip(),
                        "chuva_mm": round(chuva_mm, 2),
                    })

    saida = {
        "gerado_em_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "aviso_metodologico": "Dados pluviométricos (CEMADEN/INMET) alimentam gráficos e indicadores; NÃO constituem polígonos de inundação.",
        "tratamento_cemaden": "Timestamps brutos convertidos de UTC para America/Manaus (UTC-4) com triagem de inconsistências.",
        "arquivos_lidos": [a.name for a in arquivos],
        "total_cemaden": len(registros_cemaden),
        "total_inmet": len(registros_inmet),
        "inconsistencias_detectadas": len(inconsistencias),
        "amostra_cemaden": registros_cemaden[:100],
        "amostra_inmet": registros_inmet[:100],
        "metadados_iso19115": {
            "instituicoes": ["CEMADEN", "INMET"],
            "produtos": ["Mapa Interativo CEMADEN (dados brutos UTC)", "BDMEP — Dados Históricos INMET"],
            "urls_oficiais": [
                "https://www2.cemaden.gov.br/mapainterativo/",
                "https://bdmep.inmet.gov.br/",
            ],
            "src": "EPSG:4326 (coordenadas das estações)",
        },
    }

    PRODUCTS_DIR.mkdir(parents=True, exist_ok=True)
    destino = PRODUCTS_DIR / "series_chuva_cemaden_inmet.json"
    destino.write_text(json.dumps(saida, ensure_ascii=False, indent=2), encoding="utf-8")
    return saida


if __name__ == "__main__":
    res = processar_arquivos_chuva()
    print(f"Arquivos processados: {len(res['arquivos_lidos'])} | CEMADEN: {res['total_cemaden']} | INMET: {res['total_inmet']}")
