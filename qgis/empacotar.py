#!/usr/bin/env python3
"""Gera qgis/dist/sigweb_mindu.zip (e a cópia do site) com o plugin e as camadas do Mindu. Uso: python qgis/empacotar.py"""

import json
import shutil
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLUGIN = RAIZ / "qgis" / "sigweb_mindu"
DESTINO = RAIZ / "qgis" / "dist" / "sigweb_mindu.zip"
SITE = RAIZ / "frontend" / "sigweb-dashboard" / "public" / "downloads" / "sigweb_mindu.zip"
PONTOS = RAIZ / "frontend" / "sigweb-dashboard" / "public" / "data" / "pontos_inundacao_cota.json"
CAMADAS = ("areas_risco_cprm", "bacia_mindu_oficial", "bairros_mindu", "cursos_mindu", "rede_drenagem_mindu")
PRODUTOS = RAIZ / "data" / "products"
# Modelo exploratório -> resumo com a natureza, a fonte e a data do cálculo
MODELOS = {
    "agrupamentos_setores": PRODUTOS / "agrupamentos_resumo.json",
    "iva_microbacias": PRODUTOS / "iva_resumo.json",
    "suscetibilidade_deslizamento":
        RAIZ / "frontend" / "sigweb-dashboard" / "public" / "data" / "deslizamento_resumo.json",
}


def domicilios():
    """Os pontos do site vêm como [lat, lon, cota]; o QGIS precisa de GeoJSON."""
    feicoes = [{"type": "Feature", "properties": {"id": i, "cota_m": cota},
                "geometry": {"type": "Point", "coordinates": [lon, lat]}}
               for i, (lat, lon, cota) in enumerate(json.loads(PONTOS.read_text(encoding="utf-8")), 1)]
    return json.dumps({"type": "FeatureCollection", "features": feicoes}, separators=(",", ":"))


def modelo(nome):
    """Como no download do site: toda feição leva a origem, e as sugestões do IVA ficam só na tela."""
    resumo = json.loads(MODELOS[nome].read_text(encoding="utf-8"))
    origem = {"natureza": resumo["natureza"], "fonte": "; ".join(resumo["fontes"]),
              "gerado_em_utc": resumo["gerado_em_utc"]}
    dados = json.loads((PRODUTOS / f"{nome}.geojson").read_text(encoding="utf-8"))
    for feicao in dados["features"]:
        feicao["properties"].pop("sugestoes", None)
        feicao["properties"].update(origem)
    return json.dumps(dados, ensure_ascii=False, separators=(",", ":"))


def main():
    DESTINO.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(DESTINO, "w", zipfile.ZIP_DEFLATED) as z:
        for arquivo in sorted(PLUGIN.iterdir()):
            if arquivo.suffix in (".py", ".txt", ".svg"):
                z.write(arquivo, f"sigweb_mindu/{arquivo.name}")
        for nome in CAMADAS:
            z.write(PRODUTOS / f"{nome}.geojson", f"sigweb_mindu/dados/{nome}.geojson")
        for nome in MODELOS:
            z.writestr(f"sigweb_mindu/dados/{nome}.geojson", modelo(nome))
        z.writestr("sigweb_mindu/dados/domicilios_inundacao.geojson", domicilios())
    SITE.parent.mkdir(exist_ok=True)
    shutil.copyfile(DESTINO, SITE)  # é este que o site oferece na tela Dados
    print(f"{DESTINO.relative_to(RAIZ)}: {DESTINO.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
