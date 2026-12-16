#!/usr/bin/env python3
"""Gera as cópias leves das camadas que o mapa exibe (public/data/mapa/).

Só arredonda as coordenadas para 6 casas (cerca de 11 cm) e tira espaços: nenhuma linha é
simplificada e nenhum atributo muda. Os originais em public/data continuam intactos (downloads e
análises). Rode sempre que um dos originais mudar; o teste tests/test_dados_mapa.py cobra isso.
"""
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGEM = os.path.join(BASE_DIR, "frontend", "sigweb-dashboard", "public", "data")
DESTINO = os.path.join(ORIGEM, "mapa")
CAMADAS = (
    "bacia_mindu_oficial.geojson",
    "cursos_mindu.geojson",
    "bairros_mindu.geojson",
    "bairros_ibge2022_mindu.geojson",
    "rede_drenagem_mindu.geojson",
    "areas_risco_cprm.geojson",
)
CASAS = 6


def _arredondar(valor):
    if isinstance(valor, list):
        return [_arredondar(v) for v in valor]
    return round(valor, CASAS) if isinstance(valor, float) else valor


def _leve(objeto):
    """Arredonda só o que está dentro de 'coordinates' e 'bbox'."""
    if isinstance(objeto, dict):
        return {k: _arredondar(v) if k in ("coordinates", "bbox") else _leve(v) for k, v in objeto.items()}
    if isinstance(objeto, list):
        return [_leve(v) for v in objeto]
    return objeto


def conteudo_leve(nome: str) -> str:
    with open(os.path.join(ORIGEM, nome), encoding="utf-8-sig") as f:
        return json.dumps(_leve(json.load(f)), ensure_ascii=False, separators=(",", ":"))


def main():
    os.makedirs(DESTINO, exist_ok=True)
    for nome in CAMADAS:
        texto = conteudo_leve(nome)
        with open(os.path.join(DESTINO, nome), "w", encoding="utf-8", newline="\n") as f:
            f.write(texto)
        antes = os.path.getsize(os.path.join(ORIGEM, nome))
        print(f"{nome}: {antes // 1024} KB -> {len(texto.encode()) // 1024} KB")


if __name__ == "__main__":
    main()
