"""Medições e avisos de órgãos oficiais: CEMADEN (chuva e régua do Mindu) e INMET (avisos).

Sem resposta, ou com leitura velha, o valor é None: nunca um valor substituto.
Os endereços do CEMADEN são os do mapa público dele, sem documentação: podem mudar sem aviso.
"""
import json
import urllib.request
from cache import com_cache
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from datetime import timedelta
from datetime import timezone
from fontes import FUSO_BRASILIA, iso_manaus

MANAUS_IBGE = 1302603
VALIDADE_CHUVA = timedelta(hours=2)
CEMADEN = "https://resources.cemaden.gov.br/graficos"
ESTACAO_NIVEL_MINDU = 8747
# Pluviômetros dentro da bacia ou em bairros que ela atravessa; os demais de Manaus só aparecem no mapa
ESTACOES_DA_BACIA = {9708: "Flores", 9711: "Jorge Teixeira", 9710: "Cidade de Deus", 9713: "Bairro da União", 8747: "Igarapé do Mindu"}
PERIODOS_H = (1, 3, 6, 12, 24, 48, 72, 96)
LEITURAS_IGUAIS_TRAVADO = 48


def _agora() -> datetime:
    return datetime.now(timezone.utc)


def _baixar_json(url: str, limite_s: float):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (PMI-MINDU/1.0)"})
    with urllib.request.urlopen(req, timeout=limite_s) as resp:
        return json.loads(resp.read().decode("utf-8-sig"))


def _ler_estacao(e: dict) -> dict:
    leitura = datetime.strptime(e["datahoraUltimovalor"], "%d/%m/%y %H:%M").replace(tzinfo=timezone.utc)
    atual = _agora() - leitura <= VALIDADE_CHUVA

    def acumulado(horas):
        if not atual:
            return None
        valor = e.get(f"acc{horas}hr")
        # Estação transmitindo com "-": o CEMADEN não registrou chuva no período
        return 0.0 if valor in ("-", None, "") else round(float(valor), 1)

    return {
        "id": e["idestacao"],
        "nome": ESTACOES_DA_BACIA.get(e["idestacao"], e["nomeestacao"]),
        "na_bacia": e["idestacao"] in ESTACOES_DA_BACIA,
        "ultima_leitura": iso_manaus(leitura),
        "atual": atual,
        "acumulado_mm": {str(h): acumulado(h) for h in PERIODOS_H},
    }


@com_cache(600, lambda r: r["online"])
def buscar_chuva_cemaden():
    """Chuva medida nos pluviômetros de Manaus. O máximo considera só estações da bacia com leitura recente."""
    estacoes = []
    try:
        for e in _baixar_json(f"{CEMADEN}/interativo/getJson2.php?uf=AM", 8.0):
            if e.get("codibge") != MANAUS_IBGE:
                continue
            try:
                estacoes.append(_ler_estacao(e))
            except (KeyError, TypeError, ValueError):
                continue  # uma estação com registro defeituoso não derruba as outras
    except Exception:
        estacoes = []

    validas = [e for e in estacoes if e["na_bacia"] and e["atual"]]
    maior = {h: max(validas, key=lambda e: e["acumulado_mm"][h]) if validas else None for h in ("1", "24")}
    return {
        "online": bool(validas),
        "fonte": "CEMADEN, pluviômetros automáticos",
        "natureza": "Medido",
        "max_1h_mm": maior["1"]["acumulado_mm"]["1"] if validas else None,
        "estacao_1h": maior["1"]["nome"] if validas else None,
        "max_24h_mm": maior["24"]["acumulado_mm"]["24"] if validas else None,
        "estacao_24h": maior["24"]["nome"] if validas else None,
        "ultima_leitura": max((e["ultima_leitura"] for e in validas), default=None),
        "estacoes": estacoes,
    }


@com_cache(600, lambda r: r["situacao"] != "sem_dados")
def buscar_nivel_mindu_cemaden():
    """
    Régua do CEMADEN no Igarapé do Mindu. O valor nunca é publicado como nível da água: a referência e o
    sentido da leitura não estão documentados e, em dezembro de 2026, o sensor repetia sempre o mesmo número.
    """
    serie = []
    try:
        url = f"{CEMADEN}/cemaden/hidro/resources/json/MedidaResource.php?est={ESTACAO_NIVEL_MINDU}&sen=20&pag=96"
        for linha in _baixar_json(url, 8.0):
            if linha.get("valor") not in (None, ""):
                hora = datetime.strptime(linha["datahora"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
                serie.append((hora, float(linha["valor"])))
    except Exception:
        serie = []
    serie.sort()

    iguais = 0
    for _, valor in reversed(serie):
        if valor != serie[-1][1]:
            break
        iguais += 1
    if not serie:
        situacao, texto = "sem_dados", "A régua do CEMADEN no Mindu não respondeu."
    elif iguais >= LEITURAS_IGUAIS_TRAVADO:
        situacao, texto = "travado", f"Régua do CEMADEN sem variação nas últimas {iguais} leituras: sensor possivelmente travado."
    else:
        situacao, texto = "em_validacao", "A régua do CEMADEN está variando, mas a leitura ainda não foi validada."
    return {
        "situacao": situacao,
        "texto": texto,
        "leituras_iguais": iguais,
        "ultima_leitura": iso_manaus(serie[-1][0]) if serie else None,
        "fonte": "CEMADEN, estação Igarapé do Mindu",
    }


@com_cache(600, bool)
def buscar_serie_chuva_cemaden(estacao: int):
    """Chuva medida hora a hora nos últimos 3 dias, em horário de Manaus."""
    try:
        url = f"{CEMADEN}/cemaden/hidro/resources/json/AcumuladoResource.php?est={int(estacao)}&pag=72"
        serie = []
        for linha in _baixar_json(url, 8.0):
            if linha.get("valor") in (None, ""):
                continue
            hora = datetime.strptime(linha["datahora"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
            serie.append({"hora": iso_manaus(hora), "mm": round(float(linha["valor"]), 1)})
        return sorted(serie, key=lambda x: x["hora"])
    except Exception:
        return []


def buscar_series_da_bacia():
    ids = list(ESTACOES_DA_BACIA)
    with ThreadPoolExecutor(len(ids)) as pool:
        series = list(pool.map(buscar_serie_chuva_cemaden, ids))
    return [{"id": i, "nome": ESTACOES_DA_BACIA[i], "serie": s} for i, s in zip(ids, series, strict=True) if s]


def _lista(valor) -> list:
    return [str(v) for v in valor] if isinstance(valor, list) else ([str(valor)] if valor else [])


@com_cache(600, lambda r: r["online"])
def buscar_avisos_inmet():
    """Avisos meteorológicos do INMET que incluem Manaus, vigentes ou futuros."""
    base = {"fonte": "INMET, avisos meteorológicos", "url": "https://avisos.inmet.gov.br"}
    try:
        dados = _baixar_json("https://apiprevmet3.inmet.gov.br/avisos/ativos", 8.0)
        agora = _agora()
        avisos = {}
        for a in dados.get("hoje", []) + dados.get("futuro", []):
            if str(MANAUS_IBGE) not in str(a.get("geocodes") or "").split(",") or a.get("encerrado"):
                continue
            inicio, fim = (datetime.strptime(a[c], "%Y-%m-%d %H:%M").replace(tzinfo=FUSO_BRASILIA) for c in ("inicio", "fim"))
            if fim < agora:
                continue
            avisos[a["id"]] = {
                "id": a["id"],
                "evento": a.get("descricao"),
                "severidade": a.get("severidade"),
                "vigente": inicio <= agora,
                "inicio": iso_manaus(inicio),
                "fim": iso_manaus(fim),
                "riscos": _lista(a.get("riscos")),
                "instrucoes": _lista(a.get("instrucoes")),
                "poligono": json.loads(a["poligono"]) if a.get("poligono") else None,
            }
        return {"online": True, "avisos": sorted(avisos.values(), key=lambda a: a["inicio"]), **base}
    except Exception:
        return {"online": False, "avisos": [], **base}
