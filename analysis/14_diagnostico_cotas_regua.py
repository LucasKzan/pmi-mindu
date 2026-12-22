"""Conta domicílios e setores do Baixo Curso com e sem correção de referência vertical.

Só lê e imprime; não altera dado nenhum. Fontes: docs/09_COTAS_E_REGUA_DO_RIO_NEGRO.md
"""
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLICO = os.path.join(RAIZ, "frontend", "sigweb-dashboard", "public", "data")
ZERO_REGUA_M = -6.83  # altitude do zero da régua de Manaus (SGB, 2021, Tabela 2)
ONDULACAO_M = -11.88  # EGM96 em 3,06° S 59,97° O (GeographicLib)
FOLGA_M = 4.5  # erro médio quadrático do ANADEM no Amazonas (IBGE/ANA, 2025), usado como ordem de grandeza


def ler(nome):
    with open(os.path.join(PUBLICO, nome), encoding="utf-8") as f:
        return json.load(f)


cotas = [p[2] for p in ler("pontos_inundacao_cota.json")]
setores = [s for s in ler("dashboard_analytics.json")["setores_risco"] if "baixo" in (s.get("curso") or "").lower()]

for regua in (27.5, 29.0, 30.02):
    altitude = regua + ZERO_REGUA_M
    corte = altitude + ONDULACAO_M  # o mesmo nível, na referência suposta da hipsometria
    print(f"\nRégua {regua:.2f} m = altitude {altitude:.2f} m = corte de {corte:.2f} m na hipsometria")
    for nome, limite in (("sem correção", regua), ("corrigido -folga", corte - FOLGA_M), ("corrigido", corte), ("corrigido +folga", corte + FOLGA_M)):
        dentro = [s for s in setores if s["cota_m"] <= limite]
        print(f"  {nome:17} {sum(c <= limite for c in cotas):6} domicílios | "
              f"{len(dentro)} de {len(setores)} setores, {sum(s['pessoas'] for s in dentro)} pessoas")
