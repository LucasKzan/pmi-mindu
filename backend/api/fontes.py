"""Consultas às fontes externas (ANA, Open-Meteo, InfoDengue, OpenStreetMap, NASA).

Sem resposta, cada função devolve vazio ou None: nunca um valor substituto.
"""
import csv
import io
import json
import urllib.request
from cache import com_cache
from datetime import datetime
from datetime import timedelta
from datetime import timezone
from defusedxml import ElementTree as ET


FUSO_MANAUS = timezone(timedelta(hours=-4))
FUSO_BRASILIA = timezone(timedelta(hours=-3))


def iso_manaus(data: datetime) -> str:
    return data.astimezone(FUSO_MANAUS).isoformat(timespec="minutes")


def _numero(valor, casas: int = 1):
    """Converte para número; ausência de dado continua sendo None."""
    try:
        return None if valor is None or valor == "" else round(float(valor), casas)
    except (TypeError, ValueError):
        return None


def _soma_completa(valores: list, esperado: int):
    """Soma somente séries completas, para não subestimar a chuva."""
    if len(valores) < esperado or any(v is None for v in valores):
        return None
    return round(sum(valores), 1)


@com_cache(600, lambda r: r["online"])
def buscar_telemetria_ana_manaus():
    """Cota do Rio Negro na ANA. Sem leitura real, devolve a cota como None (nunca um valor substituto)."""
    agora = datetime.now(FUSO_BRASILIA)  # a ANA consulta e responde em hora de Brasília
    hoje = agora.strftime("%d/%m/%Y")
    ontem = (agora - timedelta(days=2)).strftime("%d/%m/%Y")
    url_ana = (
        f"https://telemetriaws1.ana.gov.br/ServiceANA.asmx/DadosHidrometeorologicos"
        f"?codEstacao=14990000&dataInicio={ontem}&dataFim={hoje}"
    )
    estacao = {
        "fuso": "America/Manaus (UTC-4)",
        "unidade": "m",
        "estacao_codigo": "14990000",
        "estacao_nome": "Porto de Manaus (Rio Negro)",
        "referencial_vertical": "Zero da régua linimétrica (Porto de Manaus)"
    }
    try:
        req = urllib.request.Request(url_ana, headers={"User-Agent": "PMI-MINDU/1.0"})
        # A ANA costuma levar de 4 a 8 segundos para responder
        with urllib.request.urlopen(req, timeout=12.0) as resp:
            root = ET.fromstring(resp.read())
        leituras = []
        for item in root.iter("DadosHidrometereologicos"):
            nivel = _numero(item.findtext("Nivel"), 2)
            if nivel is not None:
                hora = datetime.strptime(item.findtext("DataHora").strip(), "%Y-%m-%d %H:%M:%S").replace(tzinfo=FUSO_BRASILIA)
                leituras.append((hora, round(nivel / 100.0, 2)))
        if leituras:
            leituras.sort()
            hora, cota = leituras[-1]
            # A comparação usa a leitura mais próxima de 24 h antes, com até 1 h de diferença
            antes = min(leituras, key=lambda x: abs(hora - timedelta(hours=24) - x[0]))
            comparavel = abs(hora - timedelta(hours=24) - antes[0]) <= timedelta(hours=1)
            return {
                "online": True,
                "cota_rio_negro_m": cota,
                "data_leitura": iso_manaus(hora),
                "variacao_24h_m": round(cota - antes[1], 2) if comparavel else None,
                "serie": [
                    {"hora": iso_manaus(h), "nivel_m": n}
                    for h, n in leituras if h.minute == 0 or h == hora
                ],
                "fonte_cota": "ANA Hidrotelemetria (Estação 14990000 - Porto de Manaus) [ONLINE]",
                "natureza": "Observação",
                **estacao
            }
    except Exception:
        pass

    return {
        "online": False,
        "cota_rio_negro_m": None,
        "data_leitura": None,
        "variacao_24h_m": None,
        "serie": [],
        "fonte_cota": "ANA indisponível: sem leitura da estação 14990000",
        "natureza": "Sem dados",
        **estacao
    }


@com_cache(600, lambda r: r["online"])
def buscar_meteorologia_tempo_real_manaus():
    url_meteo = (
        "https://api.open-meteo.com/v1/forecast"
        "?latitude=-3.0599&longitude=-59.9678"
        "&current=temperature_2m,relative_humidity_2m,precipitation,rain,weather_code"
        "&hourly=precipitation_probability,precipitation"
        "&daily=precipitation_sum,precipitation_probability_max"
        "&timezone=America%2FManaus&forecast_days=3"
    )
    try:
        req = urllib.request.Request(url_meteo, headers={"User-Agent": "PMI-MINDU/1.0"})
        with urllib.request.urlopen(req, timeout=4.5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            curr = data.get("current", {})
            daily = data.get("daily", {})
            hourly = data.get("hourly", {})

            chuva_atual_mm = _numero(curr.get("precipitation"))
            temp_c = _numero(curr.get("temperature_2m"))
            umidade = _numero(curr.get("relative_humidity_2m"))

            # A série horária começa à meia-noite: a janela parte da primeira hora posterior ao horário atual
            agora_local = curr.get("time")
            inicio = next(
                (i for i, hora in enumerate(hourly.get("time", [])) if agora_local and hora > agora_local),
                None
            )
            janela = slice(0, 0) if inicio is None else slice(inicio, inicio + 24)
            precip_hourly = hourly.get("precipitation", [])[janela]
            horas = hourly.get("time", [])[janela]
            prob_hourly = hourly.get("precipitation_probability", [])[janela]
            chuva_prox_6h = _soma_completa(precip_hourly[:6], 6)
            chuva_prox_24h = _soma_completa(precip_hourly, 24)
            prob_validas = [v for v in prob_hourly if v is not None]
            prob_max_24h = max(prob_validas) if prob_validas else None

            daily_sums = daily.get("precipitation_sum", [])
            daily_dates = daily.get("time", [])

            return {
                "online": True,
                "fonte_meteo": "Open-Meteo (modelo de previsão, sem medição local)",
                "horario_consulta": curr.get("time", datetime.now().strftime("%Y-%m-%dT%H:%M")),
                "temperatura_c": temp_c,
                "umidade_pct": umidade,
                "chuva_momento_mm_h": chuva_atual_mm,
                "previsao_6h_mm": chuva_prox_6h,
                "previsao_24h_mm": chuva_prox_24h,
                "probabilidade_chuva_24h_pct": prob_max_24h,
                "previsao_horaria": [
                    {"hora": f"{hora}-04:00", "mm": mm} for hora, mm in zip(horas, precip_hourly, strict=False)
                ],
                "previsao_3_dias": [
                    {"data": daily_dates[i], "chuva_prevista_mm": daily_sums[i]}
                    for i in range(min(len(daily_dates), len(daily_sums)))
                ]
            }
    except Exception:
        return {
            "online": False,
            "fonte_meteo": "Open-Meteo indisponível: sem dados meteorológicos",
            "horario_consulta": datetime.now().strftime("%Y-%m-%dT%H:%M"),
            "temperatura_c": None,
            "umidade_pct": None,
            "chuva_momento_mm_h": None,
            "previsao_6h_mm": None,
            "previsao_24h_mm": None,
            "probabilidade_chuva_24h_pct": None,
            "previsao_horaria": [],
            "previsao_3_dias": []
        }


@com_cache(1800, bool)
def buscar_historico_online_manaus(dias: int = 30):
    """
    Série diária de chuva e temperatura do Open-Meteo. Não inclui cota do rio nem domicílios,
    pois não há série observada dessas grandezas. Sem resposta da fonte, devolve lista vazia.
    """
    dias = max(7, min(dias, 90))
    url_hist = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude=-3.0599&longitude=-59.9678"
        f"&past_days={dias}&forecast_days=3"
        f"&daily=precipitation_sum,rain_sum,temperature_2m_max,precipitation_hours"
        f"&timezone=America%2FManaus"
    )
    registros = []
    try:
        req = urllib.request.Request(url_hist, headers={"User-Agent": "PMI-MINDU/1.0"})
        with urllib.request.urlopen(req, timeout=5.0) as resp:
            daily = json.loads(resp.read().decode("utf-8")).get("daily", {})
            datas = daily.get("time", [])
            precip = daily.get("precipitation_sum", [])
            horas_chuva = daily.get("precipitation_hours", [])
            temp_max = daily.get("temperature_2m_max", [])

            for i in range(len(datas)):
                p_mm = _numero(precip[i])
                if p_mm is None:
                    status_dia = "SEM DADOS"
                else:
                    status_dia = "EMERGÊNCIA (CHUVA)" if p_mm >= 40 else ("ALERTA (CHUVA)" if p_mm >= 15 else "SEM GATILHO PLUVIAL")
                registros.append({
                    "data": datas[i],
                    "tipo_registro": "PREVISÃO (Open-Meteo)" if i >= len(datas) - 3 else "HISTÓRICO (modelo Open-Meteo)",
                    "chuva_acumulada_mm": p_mm,
                    "horas_de_chuva": _numero(horas_chuva[i]),
                    "temp_max_c": _numero(temp_max[i]),
                    "classificacao_evento": status_dia,
                    "lat_estacao": -3.0599,
                    "lng_estacao": -59.9678
                })
    except Exception:
        return []
    return registros


@com_cache(6 * 3600, bool)
def buscar_infodengue_manaus_online():
    """
    Consulta AO VIVO a API oficial InfoDengue (Fiocruz / Ministério da Saúde) para
    Manaus (geocodigo=1302603), trazendo a série epidemiológica semanal do município.
    """
    ano = datetime.now().year
    url = f"https://info.dengue.mat.br/api/alertcity?geocode=1302603&disease=dengue&format=json&ew_start=1&ew_end=53&ey_start={ano - 1}&ey_end={ano}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "PMI-MINDU/1.0"})
        with urllib.request.urlopen(req, timeout=5.0) as resp:
            dados = json.loads(resp.read().decode("utf-8"))
            if isinstance(dados, list) and len(dados) > 0:
                linhas = []
                for d in sorted(dados, key=lambda x: x.get("SE") or 0, reverse=True)[:30]:
                    dt_str = datetime.fromtimestamp(d.get("data_iniSE", 0) / 1000.0).strftime("%Y-%m-%d") if d.get("data_iniSE") else str(d.get("SE"))
                    nivel = int(d.get("nivel") or 0)
                    mapa_nivel = {1: "VERDE (Baixo)", 2: "AMARELO (Atenção)", 3: "LARANJA (Transmissão)", 4: "VERMELHO (Epidemia)"}
                    linhas.append({
                        "semana_epidemiologica": d.get("SE"),
                        "data_inicio_semana": dt_str,
                        "municipio": "Manaus (município inteiro)",
                        "geocodigo_ibge": 1302603,
                        "casos_notificados_manaus": _numero(d.get("casos"), 0),
                        "casos_estimados_nowcast": _numero(d.get("casos_est")),
                        "nivel_alerta_fiocruz": mapa_nivel.get(nivel, "NÃO INFORMADO"),
                        "indice_transmissao_rt": _numero(d.get("Rt"), 2),
                        "temperatura_media_c": _numero(d.get("tempmed")),
                        "umidade_media_pct": _numero(d.get("umidmed")),
                        "fonte_api": "InfoDengue Fiocruz / DATASUS [ONLINE]",
                        "lat": -3.0599,
                        "lng": -59.9678
                    })
                return linhas
    except Exception:
        pass

    return []


@com_cache(24 * 3600, bool)
def buscar_infraestrutura_osm_mindu():
    """
    Consulta AO VIVO a API Overpass (OpenStreetMap) dentro do Bounding Box oficial da
    Bacia do Mindu (-3.1147, -60.0283, -3.0044, -59.9147) para extrair Escolas,
    Hospitais/UBSs e Pontes expostas na bacia!
    """
    query_overpass = """
    [out:json][timeout:6];
    (
      node["amenity"~"school|hospital|clinic|doctors|social_facility"](-3.1147,-60.0283,-3.0044,-59.9147);
      way["amenity"~"school|hospital|clinic"](-3.1147,-60.0283,-3.0044,-59.9147);
    );
    out center 120;
    """
    url = "https://overpass-api.de/api/interpreter"
    try:
        data_bytes = urllib.parse.urlencode({"data": query_overpass}).encode("utf-8")
        req = urllib.request.Request(url, data=data_bytes, headers={"User-Agent": "PMI-MINDU/1.0"})
        with urllib.request.urlopen(req, timeout=6.5) as resp:
            res_json = json.loads(resp.read().decode("utf-8"))
            elements = res_json.get("elements", [])
            if elements:
                itens = []
                for el in elements:
                    tags = el.get("tags", {})
                    lat = el.get("lat") or (el.get("center", {}).get("lat"))
                    lon = el.get("lon") or (el.get("center", {}).get("lon"))
                    if lat and lon:
                        tipo_am = tags.get("amenity", "equipamento")
                        mapa_tipo = {
                            "school": "Escola / Unidade de Ensino",
                            "hospital": "Hospital / Pronto-Socorro",
                            "clinic": "UBS / Clínica de Saúde",
                            "doctors": "Posto Médico",
                            "social_facility": "Equipamento de Assistência Social"
                        }
                        itens.append({
                            "id_osm": el.get("id"),
                            "nome_equipamento": tags.get("name", f"Equipamento Público ({mapa_tipo.get(tipo_am, tipo_am)})"),
                            "categoria": mapa_tipo.get(tipo_am, tipo_am),
                            "bairro": tags.get("addr:suburb", "Bacia do Mindu"),
                            "logradouro": tags.get("addr:street", "N/I"),
                            "lat": round(float(lat), 6),
                            "lng": round(float(lon), 6),
                            "fonte": "OpenStreetMap Overpass API [ONLINE]"
                        })
                if itens:
                    return itens
    except Exception:
        pass

    return []


# Cache em memória para focos de calor da NASA FIRMS (evita bater na NASA toda hora)


@com_cache(900, lambda r: r is not None)
def buscar_focos_queimadas_nasa():
    """
    Conecta ao Open Data da NASA FIRMS (Satélite NOAA-20 / Sensor VIIRS 375m; o Suomi NPP deixou de entregar dados)
    para extrair focos de queimada/anomalias térmicas em tempo real.
    Filtra para o Estado do Amazonas e para o raio metropolitano de Manaus.
    """
    url_nasa = "https://firms.modaps.eosdis.nasa.gov/data/active_fire/noaa-20-viirs-c2/csv/J1_VIIRS_C2_South_America_7d.csv"
    itens = []
    linhas_lidas = 0
    try:
        req = urllib.request.Request(url_nasa, headers={"User-Agent": "PMI-MINDU/1.0"})
        with urllib.request.urlopen(req, timeout=9.0) as resp:
            content = resp.read().decode("utf-8")
            reader = csv.DictReader(io.StringIO(content))
            for row in reader:
                linhas_lidas += 1
                try:
                    lat = float(row.get("latitude", 0))
                    lng = float(row.get("longitude", 0))
                    # Filtro geográfico: Manaus e entorno imediato (raio ~150km)
                    # Lat [-4.2, -2.0] e Lng [-61.2, -59.0]
                    if -4.2 <= lat <= -2.0 and -61.2 <= lng <= -59.0:
                        itens.append({
                            "satelite": row.get("satellite", "VIIRS"),
                            "sensor": "NOAA-20 / VIIRS (375m)",
                            "data_deteccao": row.get("acq_date", "Hoje"),
                            "hora_utc": row.get("acq_time", ""),
                            "confianca": row.get("confidence", "nominal"),
                            "potencia_frp_mw": float(row.get("frp", 0.0)),
                            "periodo": "Noite" if row.get("daynight") == "N" else "Dia",
                            "municipio_proximo": "Região Metropolitana de Manaus",
                            "lat": round(lat, 5),
                            "lng": round(lng, 5),
                            "fonte": "NASA FIRMS (Fire Information for Resource Management System) [ONLINE]"
                        })
                except Exception:
                    continue
    except Exception:
        return None

    # Arquivo sem nenhuma detecção em toda a América do Sul indica falha da fonte, não ausência de focos
    if linhas_lidas == 0:
        return None
    return itens


@com_cache(600, lambda r: r["online"])
def buscar_qualidade_ar_queimadas_manaus():
    """
    Monitora a pluma de fumaça de queimadas e qualidade do ar em Manaus via Open-Meteo Air Quality:
    Material Particulado fino (PM2.5), PM10, Monóxido de Carbono (CO) e Profundidade Óptica de Aerossóis.
    """
    url = (
        "https://air-quality-api.open-meteo.com/v1/air-quality"
        "?latitude=-3.0599&longitude=-59.9678"
        "&current=pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,ozone,aerosol_optical_depth"
        "&timezone=America%2FManaus"
    )
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "PMI-MINDU/1.0"})
        with urllib.request.urlopen(req, timeout=5.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            curr = data.get("current", {})
            pm25 = float(curr["pm2_5"])   # ausente ou nulo -> tratado como indisponível
            pm10 = float(curr["pm10"])
            co = _numero(curr.get("carbon_monoxide"))

            # Classificação oficial da qualidade do ar (OMS / CONAMA)
            if pm25 > 50 or pm10 > 100:
                qualidade = "PÉSSIMA (Fumaça Intensa de Queimadas)"
                cor = "red"
            elif pm25 > 25 or pm10 > 50:
                qualidade = "RUIM (Presença de Névoa Seca/Fumaça)"
                cor = "amber"
            else:
                qualidade = "BOA / MODERADA"
                cor = "green"

            return {
                "online": True,
                "qualidade_ar": qualidade,
                "cor": cor,
                "pm2_5": pm25,
                "pm10": pm10,
                "monoxido_carbono_co": co,
                "aerossol_aod": curr.get("aerosol_optical_depth"),
                "horario": curr.get("time", datetime.now().strftime("%Y-%m-%d %H:%M")),
                "fonte": "CAMS / Copernicus Atmosphere & Open-Meteo Air Quality"
            }
    except Exception:
        return {
            "online": False,
            "qualidade_ar": "INDISPONÍVEL",
            "cor": "slate",
            "pm2_5": None,
            "pm10": None,
            "monoxido_carbono_co": None,
            "aerossol_aod": None,
            "horario": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "fonte": "Open-Meteo Air Quality indisponível"
        }
