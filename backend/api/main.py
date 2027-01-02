from fastapi import FastAPI, HTTPException, Depends, Query, Header, Request
from fastapi.responses import Response, StreamingResponse
from backup import criar_backup
from retencao import aplicar_retencao
from fontes import (  # noqa: F401
    _numero,
    _soma_completa,
    buscar_telemetria_ana_manaus,
    buscar_meteorologia_tempo_real_manaus,
    buscar_historico_online_manaus,
    buscar_infodengue_manaus_online,
    buscar_infraestrutura_osm_mindu,
    buscar_focos_queimadas_nasa,
    buscar_qualidade_ar_queimadas_manaus,
)
from fontes_oficiais import (
    buscar_avisos_inmet,
    buscar_chuva_cemaden,
    buscar_nivel_mindu_cemaden,
    buscar_series_da_bacia,
)
from exportacao import (  # noqa: F401
    kml_placemark_from_geom,
    exportar_geodataframe_multiformato,
    gerar_streaming_csv,
)
from concurrent.futures import ThreadPoolExecutor
from pydantic import BaseModel, Field
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from fastapi.middleware.cors import CORSMiddleware
import urllib.request
import urllib.parse
import geopandas as gpd
import pandas as pd
from shapely.geometry import Point
import json
import os
import time
import threading
import hmac
import secrets
import html
import re

from seguranca import (
    CabecalhosSeguranca, LimitePorChave, NOME_FOTO, REGEX_ORIGEM_LOCAL, RegistroRequisicoes, TAMANHO_MAX_FOTO,
    assinar_foto, assinatura_valida, configurar_logs, escapar_tg, ip_do_cliente, mascarar_ip,
    origens_permitidas, salvar_imagem_limpa,
)

registro = configurar_logs()  # logs em JSON, uma linha por evento

# Carregamento nativo de variáveis de ambiente sem dependência externa
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def _carregar_arquivo_env(caminho):
    if os.path.exists(caminho):
        try:
            with open(caminho, "r", encoding="utf-8") as f:
                for line in f:
                    linha = line.strip()
                    if linha and not linha.startswith("#") and "=" in linha:
                        k, v = linha.split("=", 1)
                        k, v = k.strip(), v.strip().strip("'\"")
                        if k and k not in os.environ:
                            os.environ[k] = v
        except Exception:
            pass

_carregar_arquivo_env(os.path.join(BASE_DIR, "backend", ".env"))
_carregar_arquivo_env(os.path.join(BASE_DIR, ".env"))

# Configurações de ambiente
# Autenticação do ADM: não existe senha padrão
ADMIN_KEY = os.getenv("SIGWEB_ADMIN_KEY", "").strip()
SENHAS_RECUSADAS = {"sua_senha_segura_aqui", "12345678", "password"}
TAMANHO_MIN_SENHA = 8
SESSAO_DURACAO_S = 8 * 3600
LOGIN_MAX_FALHAS = 5
LOGIN_JANELA_S = 300
_SESSOES_ADM = {}     # token -> instante de expiração
_FALHAS_LOGIN = {}    # ip -> instantes das tentativas erradas
_LIMITE_RELATO = LimitePorChave(maximo=10, janela_s=600)  # envios anônimos por IP

def senha_adm_configurada() -> bool:
    return len(ADMIN_KEY) >= TAMANHO_MIN_SENHA and ADMIN_KEY not in SENHAS_RECUSADAS

def sessao_adm_valida(authorization: str | None) -> bool:
    if not isinstance(authorization, str) or not authorization.startswith("Bearer "):
        return False
    return _SESSOES_ADM.get(authorization[7:].strip(), 0) > time.time()

def exigir_adm(authorization: str | None = Header(None)):
    """Dependência das rotas administrativas: exige o token de sessão emitido no login."""
    if not sessao_adm_valida(authorization):
        raise HTTPException(status_code=401, detail="Sessão administrativa ausente ou expirada. Faça login novamente.")

if not senha_adm_configurada():
    print(f"[SIGWEB] ADM desativado: defina SIGWEB_ADMIN_KEY em backend/.env com pelo menos {TAMANHO_MIN_SENHA} caracteres.")

# O token do bot vem somente do ambiente (backend/.env) e nunca é gravado no banco
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
DEFAULT_TG_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "@alertasigweb")

# =========================================================================
# CONFIGURAÇÃO DO BANCO (SQLite local ou PostgreSQL/Supabase via DATABASE_URL)
# =========================================================================
raw_db_url = os.getenv("DATABASE_URL", "sqlite:///./sigweb_teste.db")
# Ajuste de compatibilidade para SQLAlchemy com PostgreSQL moderno (postgres:// -> postgresql://)
if raw_db_url.startswith("postgres://"):
    raw_db_url = raw_db_url.replace("postgres://", "postgresql://", 1)

DATABASE_URL = raw_db_url
connect_args = {"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

TEMPLATE_PADRAO_TELEGRAM = (
    "🚨 <b>ALERTA DE ALAGAMENTO VALIDADO — SIGWEB BACIA DO MINDU</b>\n\n"
    "📍 <b>Bairro:</b> {bairro}\n"
    "🌊 <b>Severidade:</b> {nivel_agua}\n"
    "📝 <b>Ocorrência:</b> {descricao}\n"
    "🧭 <b>Coordenadas GPS:</b> <code>{lat}, {lng}</code>\n"
    "✅ <b>Validação SIG:</b> {score}\n\n"
    "⚠️ <i>Evite transitar na via alagada. Emergência: ligue 199 (Defesa Civil) ou 193 (Bombeiros).</i>"
)

def formatar_template_alerta(db, bairro, nivel_agua, descricao, lat, lng, score):
    """Monta a mensagem de alerta a partir do modelo editável salvo no ADM."""
    try:
        row = db.execute(text("SELECT template_alerta FROM config_telegram WHERE id = 1")).fetchone()
        tpl = (row.template_alerta or "").strip() if row else ""
    except Exception:
        tpl = ""
    if not tpl:
        tpl = TEMPLATE_PADRAO_TELEGRAM
    try:
        coord_lat = f"{float(lat):.5f}"
        coord_lng = f"{float(lng):.5f}"
    except Exception:
        coord_lat, coord_lng = str(lat), str(lng)
    valores = {
        "{bairro}": escapar_tg(bairro or ""),
        "{nivel_agua}": escapar_tg(nivel_agua or ""),
        "{descricao}": escapar_tg(descricao or ""),
        "{lat}": escapar_tg(coord_lat),
        "{lng}": escapar_tg(coord_lng),
        "{score}": escapar_tg(score or ""),
    }
    for chave, valor in valores.items():
        tpl = tpl.replace(chave, valor)
    return tpl

def init_db():
    with engine.connect() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS relatos_comunidade (
                id_relato INTEGER PRIMARY KEY AUTOINCREMENT,
                telefone_anonimizado TEXT,
                bairro_relatado TEXT,
                nivel_agua_estimado TEXT,
                descricao TEXT,
                url_foto TEXT,
                latitude REAL,
                longitude REAL,
                status_validacao TEXT DEFAULT 'APROVADO',
                score_veracidade TEXT DEFAULT 'ALTA (Validado)',
                data_relato DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """))
        # Migração suave caso a tabela antiga já exista sem as colunas de moderação
        cols = [r[1] for r in conn.execute(text("PRAGMA table_info(relatos_comunidade)")).fetchall()]
        if "status_validacao" not in cols:
            conn.execute(text("ALTER TABLE relatos_comunidade ADD COLUMN status_validacao TEXT DEFAULT 'APROVADO'"))
        if "score_veracidade" not in cols:
            conn.execute(text("ALTER TABLE relatos_comunidade ADD COLUMN score_veracidade TEXT DEFAULT 'ALTA (Base Inicial)'"))

        # Tabelas de Broadcast & Bot Oficial no Telegram (Zero Cadastro para o Morador)
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS config_telegram (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                bot_token TEXT,
                chat_id TEXT,
                link_canal TEXT DEFAULT 'https://t.me/alertasigweb',
                auto_disparo INTEGER DEFAULT 1,
                template_alerta TEXT DEFAULT ''
            )
        """))
        cols_tg = [r[1] for r in conn.execute(text("PRAGMA table_info(config_telegram)")).fetchall()]
        if "template_alerta" not in cols_tg:
            conn.execute(text("ALTER TABLE config_telegram ADD COLUMN template_alerta TEXT DEFAULT ''"))

        conn.execute(text("""
            INSERT OR IGNORE INTO config_telegram (id, chat_id, link_canal, auto_disparo, template_alerta)
            VALUES (1, :tg_chat, 'https://t.me/alertasigweb', :auto, :tpl)
        """), {"tg_chat": DEFAULT_TG_CHAT_ID, "tpl": TEMPLATE_PADRAO_TELEGRAM,
               # O banco some a cada reinício no plano gratuito: a escolha precisa vir de fora
               "auto": 0 if os.getenv("TELEGRAM_AUTO_DISPARO") == "0" else 1})
        conn.execute(text("""
            UPDATE config_telegram
            SET chat_id = :tg_chat,
                link_canal = 'https://t.me/alertasigweb'
            WHERE id = 1 AND (chat_id IS NULL OR chat_id = '')
        """), {"tg_chat": DEFAULT_TG_CHAT_ID})
        # Remove tokens gravados no banco por versões anteriores
        conn.execute(text("UPDATE config_telegram SET bot_token = NULL WHERE bot_token IS NOT NULL"))
        conn.execute(text("""
            UPDATE config_telegram
            SET template_alerta = :tpl
            WHERE id = 1 AND (template_alerta IS NULL OR template_alerta = '')
        """), {"tpl": TEMPLATE_PADRAO_TELEGRAM})
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS destinos_telegram (
                chat_id TEXT PRIMARY KEY,
                titulo TEXT,
                tipo TEXT,
                data_cadastro DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS historico_disparos_telegram (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo_alerta TEXT,
                bairro TEXT,
                mensagem TEXT,
                status_envio TEXT,
                data_disparo DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS auditoria_adm (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                acao TEXT,
                detalhe TEXT,
                ip TEXT,
                data DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """))
        conn.commit()

init_db()

def registrar_auditoria(db: Session, acao: str, detalhe: str = "", ip: str = ""):
    """Guarda quem fez o quê no ADM. O commit fica a cargo de quem chama."""
    db.execute(
        text("INSERT INTO auditoria_adm (acao, detalhe, ip) VALUES (:a, :d, :ip)"),
        {"a": acao, "d": detalhe[:300], "ip": ip}
    )

# BASE_DIR já carregado com os .env no topo
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
PRODUCTS_DIR = os.path.join(BASE_DIR, "data", "products")
PUBLIC_DATA_DIR = os.path.join(BASE_DIR, "frontend", "sigweb-dashboard", "public", "data")
DASH_JSON_PATH = os.path.join(PUBLIC_DATA_DIR, "dashboard_analytics.json")

def carregar_produto_json(nome_arquivo: str):
    """Lê um produto analítico final de data/products/ (com fallback para public/data/)."""
    for pasta in (PRODUCTS_DIR, PUBLIC_DATA_DIR):
        caminho = os.path.join(pasta, nome_arquivo)
        if os.path.exists(caminho):
            with open(caminho, "r", encoding="utf-8") as f:
                return json.load(f)
    return None

def carregar_analytics():
    if os.path.exists(DASH_JSON_PATH):
        with open(DASH_JSON_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return None

# =========================================================================
# CONECTORES ONLINE SOB DEMANDA (ANA, OPEN-METEO, INFODENGUE/FIOCRUZ, OSM)
# =========================================================================


# =========================================================================
# MOTOR UNIVERSAL DE CONVERSÃO GEOESPACIAL EM MEMÓRIA (CSV, GEOJSON, SHP.ZIP, GPKG, KML)
# =========================================================================


# =========================================================================
# MODELO HIDROLÓGICO DE DIAGNÓSTICO, PREVISÃO E PROGNÓSTICO
# =========================================================================
def _carregar_modelo_hand() -> dict:
    """Carrega o HAND (o da ANA é o principal) do diretório data/products/."""
    caminho_hand = os.path.join(BASE_DIR, "data", "products", "modelagem_hand_e_prioridades.json")
    if os.path.exists(caminho_hand):
        try:
            with open(caminho_hand, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


# Limiares de alerta e emergência, em um só lugar.
# Rio Negro: cotas de inundação e de inundação severa do SGB para Manaus.
# Chuva: critério exploratório do projeto, ainda sem referência publicada.
LIMIARES = {
    "cota_rio_m": {"alerta": 27.5, "emergencia": 29.0},
    "chuva_1h_mm": {"alerta": 15, "emergencia": 40},
    "chuva_24h_mm": {"alerta": 30, "emergencia": 60},
}


# Único setor de risco da bacia que toca a mancha da cheia de 2021 mapeada pelo SGB (docs/09).
# É registro do que já aconteceu, com o rio em 30,02 m: não ativa setor nem soma pessoas.
CHEIA_2021 = {
    "cod_setor": "AM_MANAUS_SR_173_SGB",
    "local": "Vila Amazonas, Nossa Senhora das Graças",
    "cota_cheia_m": 30.02,
    "fonte_url": "https://rigeo.sgb.gov.br/handle/doc/23747",
}


def _cor_por_limiares(cota_rio_m: float | None, chuva_1h_mm: float | None, chuva_24h_mm: float | None) -> str:
    """Dado ausente nunca dispara gatilho."""
    pares = ((cota_rio_m, "cota_rio_m"), (chuva_1h_mm, "chuva_1h_mm"), (chuva_24h_mm, "chuva_24h_mm"))
    for nivel, cor in (("emergencia", "red"), ("alerta", "amber")):
        if any(v is not None and v >= LIMIARES[nome][nivel] for v, nome in pares):
            return cor
    return "emerald"


def _gatilhos_ativos(cota_rio_m: float | None, chuva_1h_mm: float | None, chuva_24h_mm: float | None) -> list[str]:
    valores = {"cota_rio_m": cota_rio_m, "chuva_1h_mm": chuva_1h_mm, "chuva_24h_mm": chuva_24h_mm}
    return [nome for nome, v in valores.items() if v is not None and v >= LIMIARES[nome]["alerta"]]


def _prognostico(cor_atual: str, cota_rio_m: float | None, previsao_24h_mm: float | None) -> dict:
    """O que pode vir nas próximas 24 h, só com a chuva prevista pelo modelo."""
    if previsao_24h_mm is None:
        return {"tendencia": "INDISPONÍVEL", "cor": "slate", "chuva_prevista_mm": None}
    cor = _cor_por_limiares(cota_rio_m, None, previsao_24h_mm)
    ordem = ("slate", "emerald", "amber", "red")
    piora = cor != "emerald" and ordem.index(cor) > ordem.index(cor_atual)
    return {"tendencia": "PODE AGRAVAR" if piora else "SEM AGRAVAMENTO PREVISTO", "cor": cor, "chuva_prevista_mm": previsao_24h_mm}


def calcular_diagnostico_prognostico(
    cota_rio_m: float | None, chuva_mm_h: float | None, chuva_24h_mm: float | None, previsao_24h_mm: float | None = None
):
    """
    A situação atual usa a chuva medida (ou a do cenário simulado); a prevista só entra no prognóstico.
    None significa fonte indisponível: não ativa gatilhos nem permite declarar normalidade.
    """
    tem_cota, tem_chuva, tem_chuva_24h = cota_rio_m is not None, chuva_mm_h is not None, chuva_24h_mm is not None
    dados_completos = tem_cota and tem_chuva and tem_chuva_24h
    sem_dados = not (tem_cota or tem_chuva or tem_chuva_24h)
    txt_cota = f"{cota_rio_m}m" if tem_cota else "indisponível"
    txt_chuva = f"{chuva_mm_h} mm/h" if tem_chuva else "indisponível"
    txt_chuva_24h = f"{chuva_24h_mm} mm/24h" if tem_chuva_24h else "indisponível"
    txt_previsao = f"{previsao_24h_mm} mm" if previsao_24h_mm is not None else "indisponível"
    # Para os gatilhos, dado ausente nunca dispara
    chuva_g = chuva_mm_h if tem_chuva else 0.0
    chuva24_g = chuva_24h_mm if tem_chuva_24h else 0.0
    analytics = carregar_analytics()
    setores = analytics.get("setores_risco", []) if analytics else []
    hipsometria = analytics.get("hipsometria", {}) if analytics else {}
    modelo_hand = _carregar_modelo_hand()

    cor_gatilho = _cor_por_limiares(cota_rio_m, chuva_mm_h, chuva_24h_mm)

    # Seleção da faixa do Modelo HAND (Height Above Nearest Drainage) conforme condição hidrometeorológica
    if cor_gatilho == "red":
        corte_hand_ativo_m = 6.0
    elif cor_gatilho == "amber":
        corte_hand_ativo_m = 4.0
    else:
        corte_hand_ativo_m = 2.0

    # Terreno suscetível pelo HAND da ANA: área e contagem direta dos domicílios (CNEFE) dentro do corte.
    # Sem o arquivo do modelo não há estimativa: fica None, nunca um valor fixo
    hand_principal = modelo_hand.get("hand_principal", {})
    corte = next((c for c in hand_principal.get("cortes", []) if c["corte_altura_hand_m"] == corte_hand_ativo_m), None)
    area_inundada_km2 = corte["area_suscetivel_ha"] / 100.0 if corte else None
    domicilios_atingidos_agora = corte["domicilios_total"] if corte else None
    config_hand_codigo = f"ANA-{corte_hand_ativo_m:.0f}M" if corte else None

    setores_criticos = []
    pessoas_afetadas_agora = 0
    edificacoes_afetadas_agora = 0

    for s in setores:
        tipo = s["tipologia_principal"].lower()
        ativado = False
        motivo = ""

        # Só a chuva ativa setores. O zero da régua do Porto de Manaus não coincide com a referência
        # da cota do terreno, então o nível do Rio Negro não diz quais setores seriam atingidos.
        if ("enchente" in tipo or "inunda" in tipo or "alagamento" in tipo) and (chuva_g >= 15 or chuva24_g >= 35):
            ativado = True
            motivo = "Condição pluvial elevada em setor SGB com tipologia de inundação/alagamento"
        elif ("deslizamento" in tipo or "eros" in tipo) and (chuva_g >= 25 or chuva24_g >= 45):
            ativado = True
            motivo = "Acumulado pluvial elevado em setor SGB de encosta/erosão (Alto/Médio Curso)"

        if ativado:
            s_copy = dict(s)
            s_copy["motivo_ativacao"] = motivo
            setores_criticos.append(s_copy)
            pessoas_afetadas_agora += s["pessoas"]
            edificacoes_afetadas_agora += s["edificacoes"]

    # Ordem de atenção: grau de risco do SGB e, depois, número de pessoas (critério exploratório do projeto)
    setores_criticos.sort(key=lambda s: (s["grau_risco"].lower() != "muito alto", -s["pessoas"]))

    if cor_gatilho == "red":
        nivel_alerta = "EMERGÊNCIA (VERMELHO)"
        cor_alerta = "red"
        diagnostico_texto = (
            f"Condição crítica hidrometeorológica. Nível do Rio Negro: {txt_cota} (condicionante de jusante "
            f"no Baixo Curso — Estação ANA 14990000) | Precipitação: {txt_chuva} ({txt_chuva_24h}). "
            f"Nota (Seção 5.6.4): não se aplica superfície horizontal uniforme do Rio Negro a toda a bacia."
        )
    elif cor_gatilho == "amber":
        nivel_alerta = "ALERTA (LARANJA)"
        cor_alerta = "amber"
        diagnostico_texto = (
            f"Estado de Atenção/Alerta Hidrometeorológico. Nível do Rio Negro: {txt_cota} (condicionante do Baixo Curso) | "
            f"Chuva: {txt_chuva} ({txt_chuva_24h}). Indicadores baseados em setores SGB de contexto, "
            f"sem equivaler a simulação hidráulica de remanso."
        )
    else:
        nivel_alerta = "MONITORAMENTO (VERDE)"
        cor_alerta = "emerald"
        diagnostico_texto = (
            f"Condição de monitoramento regular (Rio Negro {txt_cota} na régua Porto de Manaus | Chuva {txt_chuva}). "
            f"Sem gatilhos pluviais críticos ativos. Nível de jusante acompanhado apenas como condicionante do Baixo Curso."
        )

    if sem_dados:
        nivel_alerta, cor_alerta = "SEM DADOS (FONTES INDISPONÍVEIS)", "slate"
        diagnostico_texto = "As fontes de cota e chuva não responderam. Não é possível avaliar a situação agora. Consulte a Defesa Civil (199)."
    elif not dados_completos:
        if cor_alerta == "emerald":
            nivel_alerta, cor_alerta = "DADOS INCOMPLETOS", "slate"
            diagnostico_texto = (
                f"Não é possível confirmar normalidade: Rio Negro {txt_cota} | Chuva {txt_chuva} ({txt_chuva_24h}). "
                f"Consulte a Defesa Civil (199)."
            )
        else:
            nivel_alerta += " — DADOS INCOMPLETOS"

    if cor_alerta == "slate":
        domicilios_atingidos_agora = area_inundada_km2 = corte_hand_ativo_m = config_hand_codigo = None
        pessoas_afetadas_agora = edificacoes_afetadas_agora = None

    prognostico_acoes = [
        {
            "compartimento": "Baixo Curso (São Raimundo, Glória, Aparecida)",
            "fenomeno": "Condicionante de jusante (Rio Negro) + Alagamento pluvial",
            "impacto_previsto": (
                f"Nível da régua do Porto de Manaus ({txt_cota}) é condicionante de jusante no Baixo Curso. "
                f"Limitação explícita (Seção 5.6.4): sem modelagem hidráulica de remanso ou conversão geodésica do zero da régua."
            ),
            "acao_defesa_civil": "Acompanhamento institucional da estação ANA 14990000 e alerta preventivo em áreas ribeirinhas."
        },
        {
            "compartimento": "Médio Curso (Parque 10, N.S. das Graças, Flores, Coroado)",
            "fenomeno": "Escoamento superficial rápido em área construída densa",
            "impacto_previsto": (
                f"Chuva prevista em 24h: {txt_previsao} (modelo Open-Meteo). Acumulados altos podem sobrecarregar "
                f"a drenagem urbana. Preserva-se o termo 'área construída' sem equiparação a impermeabilização integral."
            ),
            "acao_defesa_civil": "Monitorar drenagem superficial e pontos críticos de obstrução se chuva > 30 mm/h."
        },
        {
            "compartimento": "Alto Curso (Jorge Teixeira, Cidade Nova, São José, Tancredo Neves)",
            "fenomeno": "Suscetibilidade em setores SGB (encostas e fundos de vale)",
            "impacto_previsto": (
                "Contexto SGB/CPRM: 31 setores de risco mapeados (15.080 pessoas estimadas no inventário oficial; "
                "não representa contagem verificada de afetados no evento — Seção 5.9.1)."
            ),
            "acao_defesa_civil": "Acompanhamento de acumulados pluviais > 45 mm/24h junto à Defesa Civil Municipal."
        }
    ]

    return {
        "nivel_alerta": nivel_alerta,
        "dados_completos": dados_completos,
        "cor_alerta": cor_alerta,
        "cota_rio_negro_m": cota_rio_m,
        "chuva_1h_mm": chuva_mm_h,
        "chuva_24h_mm": chuva_24h_mm,
        "gatilhos_ativos": _gatilhos_ativos(cota_rio_m, chuva_mm_h, chuva_24h_mm),
        "limiares": LIMIARES,
        "referencia_cheia_2021": CHEIA_2021 if tem_cota and cota_rio_m >= LIMIARES["cota_rio_m"]["alerta"] else None,
        "domicilios_afetados_cota": domicilios_atingidos_agora,
        "area_inundada_estimada_km2": None if area_inundada_km2 is None else round(area_inundada_km2, 2),
        "modelo_hand": {
            "natureza_dados": hand_principal.get("natureza_dados"),
            "modelo_utilizado": "HAND da ANA (Height Above Nearest Drainage, derivado do ANADEM 30 m)",
            "config_hand_codigo": config_hand_codigo,
            "corte_hand_ativo_m": corte_hand_ativo_m,
            "hipsometria_terreno_real": {
                "cota_min_m": hipsometria.get("cota_min_m", 5),
                "cota_max_m": hipsometria.get("cota_max_m", 115),
                "cota_media_m": hipsometria.get("cota_media_m", 48.4),
            },
        },
        "setores_sgb_criticos_count": None if cor_alerta == "slate" else len(setores_criticos),
        "pessoas_expostas_momento": pessoas_afetadas_agora,
        "edificacoes_expostas_momento": edificacoes_afetadas_agora,
        "diagnostico_texto": diagnostico_texto,
        "metadados_hidrometeorologicos_5_6_4": {
            "fuso_horario": "America/Manaus (UTC-4)",
            "estacao_fluviometrica": "ANA 14990000 (Porto de Manaus — Rio Negro)",
            "referencial_vertical": "Zero da régua linimétrica (não convertido para datum do MDE)",
            "escopo_condicionante_rio_negro": "Apenas condicionante de jusante no Baixo Curso (vedada superfície horizontal uniforme)",
            "limitacao_remanso": "Sem modelagem hidráulica de remanso implantada",
            "aviso_contagens_5_9_1": "Números exibidos são estimativas contextuais/exploratórias, não contagens verificadas de pessoas ou imóveis afetados."
        },
        "prognostico_24h": {
            **_prognostico(cor_alerta, cota_rio_m, previsao_24h_mm),
            "matriz_prognostica": [] if sem_dados else prognostico_acoes
        },
        "codigos_setores_criticos": [s["cod_setor"] for s in setores_criticos],
        "top_setores_criticos": setores_criticos[:15],
        "todos_setores_criticos": setores_criticos
    }

# =========================================================================
# MODELOS DE DADOS E INICIALIZAÇÃO FASTAPI
# =========================================================================
class RelatoComunidadePayload(BaseModel):
    telefone_anonimizado: str = Field(..., max_length=20, description="Últimos 4 dígitos para controle anônimo")
    bairro_relatado: str = Field(..., min_length=1, max_length=120)
    nivel_agua_estimado: str = Field(..., max_length=120, description="Ex: No tornozelo, Na cintura, No teto")
    descricao: str = Field(..., max_length=1000)
    url_foto: str | None = Field(None, max_length=300, description="Ignorado: fotos entram somente pelo bot")
    latitude: float = Field(..., ge=-3.4, le=-2.7)    # região de Manaus
    longitude: float = Field(..., ge=-60.3, le=-59.7)
    publicar_direto_adm: bool = False

# A documentação interativa fica desligada, salvo com SIGWEB_DOCS=1
_COM_DOCS = os.getenv("SIGWEB_DOCS", "") == "1"
app = FastAPI(
    title="API PMI - MINDU (Hub Multi-Formato de Dados Abertos e Telemetria)",
    description="IDE e Hub de Extração Geoespacial (.CSV, .GeoJSON, .SHP.zip, .GPKG, .KML) + Conectores Online",
    docs_url="/docs" if _COM_DOCS else None,
    redoc_url="/redoc" if _COM_DOCS else None,
    openapi_url="/openapi.json" if _COM_DOCS else None
)

app.add_middleware(CabecalhosSeguranca)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origens_permitidas(os.getenv("ALLOWED_ORIGINS", "")),
    allow_origin_regex=REGEX_ORIGEM_LOCAL,
    allow_credentials=False,  # a sessão vai no cabeçalho Authorization, não em cookie
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
app.add_middleware(RegistroRequisicoes)  # por último = camada mais externa: vê todas as respostas

@app.get("/api/saude")
def saude():
    return {"status": "ok"}

# Endpoint de Login e Autenticação Segura para o ADM
class LoginPayload(BaseModel):
    senha: str = Field(..., max_length=200)

@app.post("/api/adm/auth/login")
def login_adm(payload: LoginPayload, request: Request, db: Session = Depends(get_db)):
    """Valida a senha no backend e devolve um token de sessão temporário."""
    if not senha_adm_configurada():
        raise HTTPException(
            status_code=503,
            detail=f"ADM desativado: defina SIGWEB_ADMIN_KEY no backend/.env (mínimo {TAMANHO_MIN_SENHA} caracteres) e reinicie a API."
        )
    ip = ip_do_cliente(request)
    agora = time.time()
    falhas = [t for t in _FALHAS_LOGIN.get(ip, []) if agora - t < LOGIN_JANELA_S]
    _FALHAS_LOGIN[ip] = falhas
    if len(falhas) >= LOGIN_MAX_FALHAS:
        raise HTTPException(status_code=429, detail="Muitas tentativas erradas. Aguarde alguns minutos.")
    if not hmac.compare_digest(payload.senha.strip().encode("utf-8"), ADMIN_KEY.encode("utf-8")):
        falhas.append(agora)
        registrar_auditoria(db, "LOGIN_RECUSADO", "", ip)
        db.commit()
        raise HTTPException(status_code=401, detail="Senha de administrador incorreta!")
    _FALHAS_LOGIN.pop(ip, None)
    for antigo in [t for t, exp in list(_SESSOES_ADM.items()) if exp <= agora]:
        _SESSOES_ADM.pop(antigo, None)
    token = secrets.token_urlsafe(32)
    _SESSOES_ADM[token] = agora + SESSAO_DURACAO_S
    registrar_auditoria(db, "LOGIN", "", ip)
    db.commit()
    return {"autenticado": True, "mensagem": "Autenticação realizada com sucesso!", "token": token}

@app.post("/api/adm/auth/logout", dependencies=[Depends(exigir_adm)])
def logout_adm(authorization: str | None = Header(None)):
    _SESSOES_ADM.pop(authorization[7:].strip(), None)
    return {"mensagem": "Sessão encerrada."}

# Pasta das fotos recebidas pelo Telegram (entregues por /uploads/..., ver servir_foto)
from fastapi.responses import FileResponse
UPLOADS_DIR = os.path.join(BASE_DIR, "backend", "uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)

@app.get("/uploads/{nome}")
def servir_foto(
    nome: str,
    t: str = Query(""),
    db: Session = Depends(get_db),
    authorization: str | None = Header(None)
):
    """Foto aprovada é pública; as demais exigem sessão ADM ou link assinado."""
    inexistente = HTTPException(status_code=404, detail="Foto não encontrada.")
    if not NOME_FOTO.fullmatch(nome):
        raise inexistente
    publica = db.execute(
        text("SELECT 1 FROM relatos_comunidade WHERE url_foto = :u AND (status_validacao = 'APROVADO' OR status_validacao IS NULL)"),
        {"u": f"/uploads/{nome}"}
    ).fetchone() is not None
    if not publica and not assinatura_valida(nome, t) and not sessao_adm_valida(authorization):
        raise inexistente
    caminho = os.path.join(UPLOADS_DIR, nome)
    if not os.path.isfile(caminho):
        raise inexistente
    return FileResponse(caminho, headers={"Cache-Control": "public, max-age=300" if publica else "no-store"})


# =========================================================================
# ROTAS DO HUB DE EXTRAÇÃO MULTI-FORMATO (DATA HUB)
# =========================================================================

def _exigir_registros(registros: list, fonte: str) -> list:
    if not registros:
        raise HTTPException(status_code=503, detail=f"Fonte {fonte} indisponível no momento. Nenhum dado substituto é gerado.")
    return registros

# Modelos exploratórios: base -> (camada, resumo com a fonte e a data)
MODELOS_HUB = {
    "exposicao_setores": ("agrupamentos_setores.geojson", os.path.join(PRODUCTS_DIR, "agrupamentos_resumo.json")),
    "suscetibilidade_deslizamento": ("suscetibilidade_deslizamento.geojson", os.path.join(PUBLIC_DATA_DIR, "deslizamento_resumo.json")),
    "iva_microbacias": ("iva_microbacias.geojson", os.path.join(PRODUCTS_DIR, "iva_resumo.json")),
}

def _modelo_exploratorio(dataset: str, bairro: str) -> gpd.GeoDataFrame:
    """Base de um modelo publicado; toda linha leva a natureza, a fonte e a data do cálculo."""
    camada, caminho_resumo = MODELOS_HUB[dataset]
    gdf = gpd.read_file(os.path.join(PRODUCTS_DIR, camada))
    if dataset == "exposicao_setores" and bairro != "TODOS":
        gdf = gdf[gdf["NM_BAIRRO"].str.upper() == bairro.upper()]
    if dataset == "iva_microbacias":
        # As sugestões são hipóteses para verificar em campo: ficam só na tela, com a explicação
        gdf = gdf.drop(columns=["sugestoes"]).rename(columns={"id": "microbacia"})
        gdf["classe_estavel"] = gdf["classe_estavel"].map({1: "sim", 0: "não"})  # vazio nas sem nota
    with open(caminho_resumo, encoding="utf-8") as f:
        resumo = json.load(f)
    origem = {"natureza": resumo["natureza"], "fonte": "; ".join(resumo["fontes"]), "gerado_em_utc": resumo["gerado_em_utc"]}
    gdf = gdf.assign(**origem)
    return gdf[[c for c in gdf.columns if c != "geometry"] + ["geometry"]]

def construir_geodataframe_hub(
    dataset: str,
    curso: str = "TODOS",
    bairro: str = "TODOS",
    grau_risco: str = "TODOS",
    tipologia: str = "TODOS",
    cota_max_m: float = 120.0,
    dias_historico: int = 30
) -> gpd.GeoDataFrame:
    """
    Constrói sob demanda o GeoDataFrame para qualquer um dos datasets do Hub,
    seja do acervo oficial local ou das APIs online externas!
    """
    dataset = dataset.lower().strip()

    # 1. Setores de Risco SGB/CPRM (79 áreas)
    if dataset == "areas_risco_sgb":
        gdf = gpd.read_file(os.path.join(PROCESSED_DIR, "areas_risco_cprm.geojson"))
        if curso != "TODOS" and "codigo_curso" in gdf.columns:
            gdf = gdf[gdf["codigo_curso"] == curso]
        if bairro != "TODOS" and "bairro" in gdf.columns:
            gdf = gdf[gdf["bairro"] == bairro]
        if grau_risco != "TODOS" and "GRAU_RISCO" in gdf.columns:
            gdf = gdf[gdf["GRAU_RISCO"].str.lower() == grau_risco.lower()]
        if tipologia != "TODOS" and "TIPOLO_G1" in gdf.columns:
            gdf = gdf[gdf["TIPOLO_G1"].str.lower() == tipologia.lower()]
        if cota_max_m < 115 and "cota_media_m" in gdf.columns:
            gdf = gdf[gdf["cota_media_m"] <= cota_max_m]
        return gdf

    # 2. Domicílios Afetados por Inundação (15.372 pontos filtráveis por Cota Altimétrica!)
    if dataset == "domicilios_inundacao":
        pts_path = os.path.join(PUBLIC_DATA_DIR, "pontos_inundacao_cota.json")
        with open(pts_path, "r") as f:
            pts = json.load(f)
        filtrados = [p for p in pts if p[2] <= cota_max_m]
        df = pd.DataFrame(filtrados, columns=["latitude", "longitude", "cota_altimetrica_m"])
        df["id_domicilio"] = range(1, len(df) + 1)
        df["bacia"] = "Sub-Bacia do Igarapé do Mindu"
        geom = [Point(xy[1], xy[0]) for xy in filtrados]
        return gpd.GeoDataFrame(df, geometry=geom, crs="EPSG:4326")

    # Modelos exploratórios publicados na tela Modelos
    if dataset in MODELOS_HUB:
        return _modelo_exploratorio(dataset, bairro)

    # 3. Bairros do Censo 2022
    if dataset == "bairros_censo_2022":
        gdf = gpd.read_file(os.path.join(PROCESSED_DIR, "bairros_ibge2022_mindu.geojson")).to_crs(epsg=4326)
        if bairro != "TODOS":
            gdf = gdf[gdf["NM_BAIRRO"].str.upper() == bairro.upper()]
        return gdf

    # 4. Bairros da Bacia do Mindu (17 bairros BHM ou 21 bairros Censo 2022)
    if dataset == "bairros_mindu":
        gdf = gpd.read_file(os.path.join(PROCESSED_DIR, "bairros_mindu.geojson"))
        if bairro != "TODOS":
            gdf = gdf[gdf["NOME"] == bairro]
        return gdf

    # 5. Rede de Drenagem Oficial (1.294 canais / 175,27 km)
    if dataset == "rede_drenagem":
        return gpd.read_file(os.path.join(PROCESSED_DIR, "rede_drenagem_mindu.geojson"))

    # 6. Limite e Compartimentos Hidrológicos (Alto, Médio e Baixo Curso)
    if dataset == "compartimentos_bacia":
        gdf = gpd.read_file(os.path.join(PROCESSED_DIR, "cursos_mindu.geojson"))
        if curso != "TODOS":
            gdf = gdf[gdf["codigo"] == curso]
        return gdf

    # 7. CONECTOR ONLINE: Série Histórica Climática e Hidrológica (Open-Meteo + ANA)
    if dataset == "clima_hidrologia_online":
        registros = _exigir_registros(buscar_historico_online_manaus(dias=dias_historico), "Open-Meteo")
        df = pd.DataFrame(registros)
        geom = [Point(r["lng_estacao"], r["lat_estacao"]) for r in registros]
        return gpd.GeoDataFrame(df, geometry=geom, crs="EPSG:4326")

    # 8. CONECTOR ONLINE: Vigilância Epidemiológica (InfoDengue Fiocruz / DATASUS Manaus)
    if dataset == "saude_infodengue_online":
        registros = _exigir_registros(buscar_infodengue_manaus_online(), "InfoDengue")
        df = pd.DataFrame(registros)
        geom = [Point(r["lng"], r["lat"]) for r in registros]
        return gpd.GeoDataFrame(df, geometry=geom, crs="EPSG:4326")

    # 9. CONECTOR ONLINE: Equipamentos Públicos Expostos na Bacia (Escolas, UBSs, Hospitais via OpenStreetMap)
    if dataset == "equipamentos_osm_online":
        registros = _exigir_registros(buscar_infraestrutura_osm_mindu(), "OpenStreetMap Overpass")
        df = pd.DataFrame(registros)
        geom = [Point(r["lng"], r["lat"]) for r in registros]
        return gpd.GeoDataFrame(df, geometry=geom, crs="EPSG:4326")

    raise HTTPException(status_code=400, detail=f"Dataset '{dataset}' não reconhecido no Hub.")

@app.get("/api/hub/preview")
def preview_dataset_hub(
    dataset: str = Query("areas_risco_sgb"),
    curso: str = Query("TODOS"),
    bairro: str = Query("TODOS"),
    grau_risco: str = Query("TODOS"),
    tipologia: str = Query("TODOS"),
    cota_max_m: float = Query(120.0),
    dias_historico: int = Query(30)
):
    """
    Devolve uma pré-visualização rápida (contagem total de feições/registros,
    colunas disponíveis, sistema de coordenadas e as primeiras 8 linhas) para a tela do Data Hub!
    """
    gdf = construir_geodataframe_hub(dataset, curso, bairro, grau_risco, tipologia, cota_max_m, dias_historico)
    df_no_geom = pd.DataFrame(gdf.drop(columns=["geometry"], errors="ignore"))
    df_no_geom = df_no_geom.astype(object).where(df_no_geom.notna(), "")
    colunas = list(df_no_geom.columns)
    amostra = df_no_geom.head(8).to_dict(orient="records")
    tipos_geom = gdf.geom_type.unique().tolist() if "geometry" in gdf.columns and len(gdf) > 0 else ["Tabular"]

    return {
        "dataset": dataset,
        "total_registros": len(gdf),
        "tipo_geometria": ", ".join(tipos_geom),
        "crs": "EPSG:4326 (WGS 84)",
        "colunas": colunas,
        "amostra": amostra
    }

@app.get("/api/hub/download")
def download_dataset_hub(
    dataset: str = Query("areas_risco_sgb"),
    formato: str = Query("csv", description="csv, geojson, shp, gpkg, kml"),
    curso: str = Query("TODOS"),
    bairro: str = Query("TODOS"),
    grau_risco: str = Query("TODOS"),
    tipologia: str = Query("TODOS"),
    cota_max_m: float = Query(120.0),
    dias_historico: int = Query(30)
):
    """
    Faz a extração sob demanda (em memória) do dataset escolhido (local ou API online)
    e entrega no formato selecionado (.CSV, .GeoJSON, .SHP.zip, .GPKG ou .KML)!
    """
    gdf = construir_geodataframe_hub(dataset, curso, bairro, grau_risco, tipologia, cota_max_m, dias_historico)
    agora_str = datetime.now().strftime("%Y%m%d_%H%M")
    base_name = f"pmi_mindu_{dataset}_{agora_str}"
    return exportar_geodataframe_multiformato(gdf, formato=formato, base_filename=base_name)

# =========================================================================
# ROTAS LEGADAS DE TEMPO REAL E EXPORTAÇÃO RÁPIDA
# =========================================================================

def _ha_simulacao(*valores) -> bool:
    return any(v is not None for v in valores)


def _chuva_do_cenario(medida: dict, chuva_mm_h: float | None, chuva_24h_mm: float | None):
    """Chuva em 1 h e em 24 h: a medida ou a do cenário. Só com a de 1 h, o acumulado conta essa hora."""
    if chuva_mm_h is None and chuva_24h_mm is None:
        return medida["max_1h_mm"], medida["max_24h_mm"]
    if chuva_mm_h is None:
        return medida["max_1h_mm"], chuva_24h_mm
    return chuva_mm_h, chuva_mm_h if chuva_24h_mm is None else chuva_24h_mm


def _consultar_juntas(*buscas):
    """A espera é a da fonte mais lenta, e não a soma de todas."""
    with ThreadPoolExecutor(len(buscas)) as pool:
        return [tarefa.result() for tarefa in [pool.submit(b) for b in buscas]]


@app.get("/api/fontes/status")
def obter_status_das_fontes():
    """Situação e última leitura de cada fonte externa."""
    chuva, mindu, avisos, ana, meteo, focos = _consultar_juntas(
        buscar_chuva_cemaden, buscar_nivel_mindu_cemaden, buscar_avisos_inmet,
        buscar_telemetria_ana_manaus, buscar_meteorologia_tempo_real_manaus, buscar_focos_queimadas_nasa,
    )

    def fonte(id_, nome, tipo, no_ar, leitura=None, situacao=None):
        return {"id": id_, "nome": nome, "tipo": tipo, "situacao": situacao or ("no_ar" if no_ar else "fora_do_ar"), "ultima_leitura": leitura}

    # Estações respondendo, mas nenhuma da bacia com leitura recente
    so_leitura_velha = "sem_leitura_atual" if chuva["estacoes"] and not chuva["online"] else None
    situacao_mindu = {"sem_dados": "fora_do_ar", "travado": "com_problema", "em_validacao": "em_validacao"}[mindu["situacao"]]
    return {"fontes": [
        fonte("cemaden_chuva", "CEMADEN, pluviômetros", "medido", chuva["online"], chuva["ultima_leitura"], so_leitura_velha),
        fonte("cemaden_mindu", "CEMADEN, régua do Mindu", "medido", False, mindu["ultima_leitura"], situacao_mindu),
        fonte("ana_rio_negro", "ANA, Rio Negro", "medido", ana["online"], ana.get("data_leitura")),
        fonte("inmet_avisos", "INMET, avisos", "aviso oficial", avisos["online"]),
        fonte("open_meteo", "Open-Meteo, modelo de previsão", "previsto", meteo["online"], f"{meteo['horario_consulta']}-04:00" if meteo["online"] and meteo.get("horario_consulta") else None),
        fonte("nasa_firms", "NASA FIRMS, focos de calor", "medido", focos is not None),
    ]}


@app.get("/api/chuva/serie")
def obter_serie_de_chuva():
    """Chuva medida hora a hora, nos últimos 3 dias, nos pluviômetros da bacia."""
    return {"fonte": "CEMADEN, pluviômetros automáticos", "natureza": "Medido", "estacoes": buscar_series_da_bacia()}


@app.get("/api/hidrologia/tempo-real")
def obter_monitoramento_tempo_real(
    simular_cota_m: float | None = Query(None),
    simular_chuva_mm_h: float | None = Query(None),
    simular_chuva_24h_mm: float | None = Query(None)
):
    ana_data, meteo_data, chuva_medida, nivel_mindu, avisos, qualidade_ar, focos_queimadas = _consultar_juntas(
        buscar_telemetria_ana_manaus, buscar_meteorologia_tempo_real_manaus, buscar_chuva_cemaden,
        buscar_nivel_mindu_cemaden, buscar_avisos_inmet, buscar_qualidade_ar_queimadas_manaus, buscar_focos_queimadas_nasa,
    )

    cota_usada = simular_cota_m if simular_cota_m is not None else ana_data["cota_rio_negro_m"]
    chuva_usada, chuva_24h = _chuva_do_cenario(chuva_medida, simular_chuva_mm_h, simular_chuva_24h_mm)

    analise = calcular_diagnostico_prognostico(
        cota_rio_m=cota_usada,
        chuva_mm_h=chuva_usada,
        chuva_24h_mm=chuva_24h,
        previsao_24h_mm=meteo_data["previsao_24h_mm"]
    )
    analise_json = {k: v for k, v in analise.items() if k != "todos_setores_criticos"}

    return {
        "modo_simulacao": _ha_simulacao(simular_cota_m, simular_chuva_mm_h, simular_chuva_24h_mm),
        "telemetria_tempo_real": {
            "ana_hidrologia": ana_data,
            "estacoes_monitoramento": {
                "rio_negro": {
                    "estacao_codigo": ana_data.get("estacao_codigo", "14990000"),
                    "estacao_nome": ana_data.get("estacao_nome", "Porto de Manaus (Rio Negro)"),
                    "orgao": "ANA / SGB",
                    "nivel_m": cota_usada,
                    "unidade": "m",
                    "natureza": ana_data.get("natureza", "Observação"),
                    "papel_bacia": "Condicionante de jusante (remanso no Baixo Curso)"
                },
                "igarape_mindu": {
                    "estacao_codigo": "130260302H",
                    "estacao_nome": "Calha do Igarapé do Mindu (Recorte Bacia)",
                    "orgao": "CEMADEN",
                    "nivel_m": None,
                    "unidade": "m",
                    "natureza": nivel_mindu["texto"],
                    "papel_bacia": "Drenagem urbana principal (Alto, Médio e Baixo Curso)"
                }
            },
            "meteorologia_manaus": meteo_data,
            "chuva_medida": chuva_medida,
            "nivel_mindu": nivel_mindu,
            "avisos_inmet": avisos,
            "qualidade_ar_queimadas": qualidade_ar,
            "resumo_queimadas_nasa": {
                "disponivel": focos_queimadas is not None,
                "focos_proximos_contagem": None if focos_queimadas is None else len(focos_queimadas),
                "fonte": "NASA FIRMS (VIIRS 375m) & Copernicus CAMS"
            }
        },
        "analise_situacional": analise_json
    }

@app.get("/api/queimadas/focos")
def obter_focos_queimadas_nasa_api():
    """Retorna os focos de calor ativos detectados por satélite pela NASA FIRMS (VIIRS 375m)."""
    focos = buscar_focos_queimadas_nasa()
    ar = buscar_qualidade_ar_queimadas_manaus()
    return {
        "disponivel": focos is not None,
        "total": None if focos is None else len(focos),
        "qualidade_ar": ar,
        "focos": focos or []
    }

@app.get("/api/governanca/catalogo-iso")
def obter_catalogo_iso_e_linhagem():
    """Retorna o Catálogo ISO 19115-1 / 19157-1, Tabela de Linhagem e Relatório de Auditoria (Seções 5.3 e 5.4)."""
    return {
        "catalogo": carregar_produto_json("catalogo_metadados_iso19115.json"),
        "linhagem": carregar_produto_json("tabela_linhagem.json"),
        "auditoria": carregar_produto_json("relatorio_auditoria_camadas.json"),
    }

@app.get("/api/governanca/wms")
def obter_servicos_wms_verificados():
    """Retorna os resultados reais de consulta GetCapabilities aos provedores WMS oficiais (Seção 5.4)."""
    return carregar_produto_json("servicos_wms_verificados.json") or {"provedores": []}

@app.get("/api/modelagem/hand-prioridades")
def obter_modelagem_hand_e_prioridades():
    """Retorna o HAND da ANA (principal), as 9 configurações HAND calculadas, consistência C(x), OLS A(t), 3 cenários e matriz 27 combinações (Seções 5.6 e 5.7.1)."""
    return {
        "modelagem": carregar_produto_json("modelagem_hand_e_prioridades.json"),
        "inventario_eventos": carregar_produto_json("inventario_eventos_inundacao.json"),
    }

@app.get("/api/exportar/csv")
def exportar_dados_csv_on_demand(
    tipo: str = Query("simulacao"),
    simular_cota_m: float | None = Query(None),
    simular_chuva_mm_h: float | None = Query(None),
    simular_chuva_24h_mm: float | None = Query(None),
    curso: str = Query("TODOS"),
    grau_risco: str = Query("TODOS"),
    tipologia: str = Query("TODOS"),
    bairro: str = Query("TODOS"),
    dias_historico: int = Query(30)
):
    agora_str = datetime.now().strftime("%Y%m%d_%H%M")
    analytics = carregar_analytics()

    if tipo == "historico_online":
        registros = _exigir_registros(buscar_historico_online_manaus(dias=dias_historico), "Open-Meteo")
        return gerar_streaming_csv(registros, f"serie_historica_online_mindu_{dias_historico}d_{agora_str}.csv")

    if tipo == "simulacao":
        ana_data = buscar_telemetria_ana_manaus()
        chuva_medida = buscar_chuva_cemaden()
        cota_usada = simular_cota_m if simular_cota_m is not None else ana_data["cota_rio_negro_m"]
        chuva_usada, chuva_24h = _chuva_do_cenario(chuva_medida, simular_chuva_mm_h, simular_chuva_24h_mm)

        if cota_usada is None and chuva_usada is None and chuva_24h is None:
            raise HTTPException(status_code=503, detail="Fontes de cota e chuva indisponíveis: não há cenário para exportar.")
        analise = calcular_diagnostico_prognostico(cota_usada, chuva_usada, chuva_24h)
        criticos = analise.get("todos_setores_criticos", [])

        linhas = []
        if criticos:
            for s in criticos:
                linhas.append({
                    "CENARIO": "SIMULADO PELO USUARIO" if _ha_simulacao(simular_cota_m, simular_chuva_mm_h, simular_chuva_24h_mm) else "TEMPO REAL OFICIAL",
                    "NIVEL_ALERTA_BACIA": analise["nivel_alerta"],
                    "COTA_RIO_NEGRO_M": cota_usada,
                    "CHUVA_MM_H": chuva_usada,
                    "CODIGO_SETOR_SGB": s["cod_setor"],
                    "LOCAL_ENDERECO": s["local"],
                    "BAIRRO": s["bairro"],
                    "COMPARTIMENTO_CURSO": s["curso"],
                    "COTA_TERRENO_SETOR_M": s.get("cota_m", 40),
                    "TIPOLOGIA_RISCO": s["tipologia"],
                    "GRAU_RISCO_SGB": s["grau_risco"],
                    "MORADORES_EXPOSTOS": s["pessoas"],
                    "EDIFICACOES_EXPOSTAS": s["edificacoes"],
                    "MOTIVO_ATIVACAO_NO_CENARIO": s.get("motivo_ativacao", ""),
                    "DIRETRIZ_INTERVENCAO": s.get("intervencao", "")
                })
        else:
            linhas.append({
                "CENARIO": "ESTABILIDADE" if analise["dados_completos"] else "DADOS INCOMPLETOS",
                "NIVEL_ALERTA_BACIA": analise["nivel_alerta"],
                "COTA_RIO_NEGRO_M": cota_usada,
                "CHUVA_MM_H": chuva_usada,
                "OBSERVACAO": "Nenhum setor SGB/CPRM ultrapassou o limiar crítico neste cenário." if analise["dados_completos"] else "Dados incompletos: não é possível descartar setores críticos."
            })
        return gerar_streaming_csv(linhas, f"relatorio_simulacao_prognostico_mindu_{agora_str}.csv")

    if tipo == "setores_sgb":
        setores = analytics.get("setores_risco", []) if analytics else []
        linhas = []
        for s in setores:
            if curso != "TODOS" and s["codigo_curso"] != curso:
                continue
            if grau_risco != "TODOS" and s["grau_risco"].lower() != grau_risco.lower():
                continue
            if tipologia != "TODOS" and s["tipologia_principal"].lower() != tipologia.lower():
                continue
            if bairro != "TODOS" and s["bairro"] != bairro:
                continue
            linhas.append({
                "CODIGO_SGB": s["cod_setor"],
                "ENDERECO_LOCAL": s["local"],
                "BAIRRO": s["bairro"],
                "ZONA_ADMINISTRATIVA": s["zona"],
                "COMPARTIMENTO_HIDROLOGICO": s["curso"],
                "COTA_ALTIMETRICA_MEDIA_M": s.get("cota_m", 40),
                "TIPOLOGIA_PRINCIPAL": s["tipologia_principal"],
                "TIPOLOGIAS_COMPLETAS": s["tipologia"],
                "GRAU_DE_RISCO": s["grau_risco"],
                "GRAU_VULNERABILIDADE": s["grau_vulne"],
                "PESSOAS_EXPOSTAS": s["pessoas"],
                "EDIFICACOES_AFETADAS": s["edificacoes"],
                "LATITUDE": s["lat"],
                "LONGITUDE": s["lng"],
                "LAUDO_DIAGNOSTICO_SGB": s["descricao"],
                "SUGESTAO_INTERVENCAO_OFICIAL": s["intervencao"]
            })
        return gerar_streaming_csv(linhas, f"laudos_areas_risco_sgb_mindu_{agora_str}.csv")

    if tipo == "bairros_hipsometria":
        bairros = analytics.get("graficos", {}).get("bairros_inundacao", []) if analytics else []
        total_domicilios = sum(b["domicilios_inundacao"] for b in bairros) or 1
        linhas = []
        for b in bairros:
            linhas.append({
                "BAIRRO_BACIA_DO_MINDU": b["NOME"],
                "ZONA_ADMINISTRATIVA": b["ZONAS"],
                "AREA_NA_BACIA_KM2": b["area_km2"],
                "DOMICILIOS_AFETADOS_INUNDACAO": b["domicilios_inundacao"],
                "PARTICIPACAO_TOTAL_INUNDACOES_PCT": round((b["domicilios_inundacao"] / total_domicilios) * 100, 2)
            })
        return gerar_streaming_csv(linhas, f"ranking_bairros_inundacao_mindu_{agora_str}.csv")

    raise HTTPException(status_code=400, detail="Tipo de exportação inválido.")

@app.post("/api/webhook/relato", status_code=201)
def rota_relato_publico(
    relato: RelatoComunidadePayload,
    request: Request,
    db: Session = Depends(get_db),
    authorization: str | None = Header(None)
):
    if relato.publicar_direto_adm:
        exigir_adm(authorization)
    elif not _LIMITE_RELATO.permitir(ip_do_cliente(request)):
        raise HTTPException(status_code=429, detail="Muitos relatos em pouco tempo. Aguarde alguns minutos.")
    return receber_relato_cidadao(relato, db)

def receber_relato_cidadao(relato: RelatoComunidadePayload, db: Session, foto: str | None = None):
    """
    Recebe um novo foco informado pela população (entra como PENDENTE para curadoria ADM)
    ou publicado diretamente como APROVADO se autenticado pela Defesa Civil / ADM!
    """
    lat, lng = relato.latitude, relato.longitude
    dentro_bbox = (-3.125 <= lat <= -3.000) and (-60.045 <= lng <= -59.910)

    # Verificar proximidade com os 79 setores de risco SGB ou domicílios inundados
    analytics = carregar_analytics()
    setores = analytics.get("setores_risco", []) if analytics else []
    dist_min_km = 999.0
    setor_prox = None
    cota_est = 35
    for s in setores:
        d = (((lat - s["lat"]) ** 2 + (lng - s["lng"]) ** 2) ** 0.5) * 111.0
        if d < dist_min_km:
            dist_min_km = d
            setor_prox = s["cod_setor"]
            cota_est = s.get("cota_m", 35)

    is_adm_direto = relato.publicar_direto_adm

    if is_adm_direto:
        status_ini = "APROVADO"
        score = f"🛡️ OFICIAL DEFESA CIVIL / ADM (Setor próx: {setor_prox or 'BHM'} | Cota ~{cota_est}m)"
    elif not dentro_bbox:
        status_ini = "PENDENTE"
        score = "⚠️ BAIXA (Coordenada fora do perímetro da Bacia do Mindu — Possível erro/trote)"
    elif dist_min_km <= 0.65:
        status_ini = "PENDENTE"
        score = f"✅ ALTA CONFIABILIDADE (A {int(dist_min_km*1000)}m do setor SGB {setor_prox} | Cota ~{cota_est}m)"
    elif dist_min_km <= 1.8:
        status_ini = "PENDENTE"
        score = f"🟡 MÉDIA CONFIABILIDADE (Dentro da Bacia, a {dist_min_km:.1f}km de área crítica SGB)"
    else:
        status_ini = "PENDENTE"
        score = "🟡 VERIFICAR EM CAMPO (Dentro da Bacia, mas distante de manchas históricas SGB)"

    query = text("""
        INSERT INTO relatos_comunidade (
            telefone_anonimizado, bairro_relatado, nivel_agua_estimado, 
            descricao, url_foto, latitude, longitude, status_validacao, score_veracidade
        ) VALUES (
            :telefone, :bairro, :nivel, :desc, :foto, :lat, :lng, :status_ini, :score
        )
    """)
    try:
        inserido = db.execute(query, {
            "telefone": relato.telefone_anonimizado,
            "bairro": relato.bairro_relatado,
            "nivel": relato.nivel_agua_estimado,
            "desc": relato.descricao,
            "foto": foto,
            "lng": relato.longitude,
            "lat": relato.latitude,
            "status_ini": status_ini,
            "score": score
        })
        id_relato = inserido.lastrowid
        if is_adm_direto:
            registrar_auditoria(db, "PUBLICACAO_DIRETA", f"relato {id_relato}")
        db.commit()
        telegram_res = None
        if is_adm_direto:
            msg_tg = formatar_template_alerta(
                db, relato.bairro_relatado, relato.nivel_agua_estimado,
                relato.descricao, relato.latitude, relato.longitude, score
            )
            telegram_res = disparar_telegram_broadcast(
                db=db,
                tipo_alerta="FOCO OFICIAL ADM",
                bairro=relato.bairro_relatado,
                texto_html=msg_tg,
                lat=relato.latitude,
                lng=relato.longitude
            )
        return {
            "mensagem": "Foco oficial publicado diretamente no mapa e transmitido ao Canal Telegram!" if is_adm_direto else "Relato enviado para análise da Curadoria ADM!",
            "id_relato": id_relato,
            "status": status_ini,
            "score_veracidade": score,
            "telegram": telegram_res
        }
    except Exception:
        db.rollback()
        registro.exception("Falha ao salvar relato")
        raise HTTPException(status_code=500, detail="Não foi possível salvar o relato.")

@app.get("/api/mapa/relatos")
def listar_relatos_geojson(
    incluir_pendentes: bool = Query(False, description="Se True (modo ADM), retorna também os PENDENTES"),
    db: Session = Depends(get_db),
    authorization: str | None = Header(None)
):
    if incluir_pendentes:
        exigir_adm(authorization)
        query = text("SELECT * FROM relatos_comunidade WHERE status_validacao NOT IN ('REJEITADO', 'ENCERRADO', 'ARQUIVADO') ORDER BY id_relato DESC")
    else:
        query = text("SELECT * FROM relatos_comunidade WHERE status_validacao = 'APROVADO' OR status_validacao IS NULL ORDER BY id_relato DESC")
    try:
        rows = db.execute(query).fetchall()
        features = []
        for row in rows:
            st = getattr(row, "status_validacao", None) or "APROVADO"
            sc = getattr(row, "score_veracidade", None) or "Validado"
            dt = getattr(row, "data_relato", None) or ""
            features.append({
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [row.longitude, row.latitude]
                },
                "properties": {
                    "id": row.id_relato,
                    "bairro": row.bairro_relatado,
                    "nivel_agua": row.nivel_agua_estimado,
                    "descricao": row.descricao,
                    "foto": assinar_foto(row.url_foto, SESSAO_DURACAO_S) if incluir_pendentes else row.url_foto,
                    "status": st,
                    "score_veracidade": sc,
                    "data_relato": str(dt)
                }
            })
        return {"type": "FeatureCollection", "features": features}
    except Exception:
        registro.exception("Falha ao listar relatos")
        raise HTTPException(status_code=500, detail="Não foi possível buscar os relatos.")

@app.get("/api/adm/relatos", dependencies=[Depends(exigir_adm)])
def listar_todos_relatos_adm(db: Session = Depends(get_db)):
    """
    Lista completa de relatos (PENDENTES, APROVADOS e REJEITADOS) para a aba de Curadoria ADM.
    """
    query = text("SELECT * FROM relatos_comunidade WHERE COALESCE(status_validacao, '') <> 'ARQUIVADO' ORDER BY id_relato DESC")
    rows = db.execute(query).fetchall()
    itens = []
    for r in rows:
        itens.append({
            "id": r.id_relato,
            "telefone": r.telefone_anonimizado,
            "bairro": r.bairro_relatado,
            "nivel_agua": r.nivel_agua_estimado,
            "descricao": r.descricao,
            "foto": assinar_foto(r.url_foto, SESSAO_DURACAO_S),
            "lat": r.latitude,
            "lng": r.longitude,
            "status": getattr(r, "status_validacao", None) or "APROVADO",
            "score_veracidade": getattr(r, "score_veracidade", None) or "Validado",
            "data": str(getattr(r, "data_relato", "") or "")
        })
    return {"relatos": itens}

class ModerarRelatoPayload(BaseModel):
    acao: str = Field(..., description="'APROVADO', 'REJEITADO', 'ENCERRADO' ou 'EXCLUIR'")

@app.get("/api/adm/backup", dependencies=[Depends(exigir_adm)])
def baixar_backup(request: Request, db: Session = Depends(get_db)):
    """Baixa um .zip com o banco e as fotos (restauração: scripts/backup_sigweb.py restaurar)."""
    if engine.dialect.name != "sqlite":
        raise HTTPException(status_code=501, detail="Backup embutido só existe para SQLite.")
    try:
        conteudo = criar_backup(os.path.abspath(engine.url.database), UPLOADS_DIR)
    except Exception:
        registro.exception("Falha ao gerar backup")
        raise HTTPException(status_code=500, detail="Não foi possível gerar o backup.")
    registrar_auditoria(db, "BACKUP", f"{len(conteudo)} bytes", ip_do_cliente(request))
    db.commit()
    nome = f"sigweb_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
    return Response(conteudo, media_type="application/zip", headers={"Content-Disposition": f'attachment; filename="{nome}"'})

@app.get("/api/adm/auditoria", dependencies=[Depends(exigir_adm)])
def consultar_auditoria(limite: int = Query(100, ge=1, le=500), acao: str = Query("", max_length=60),
                        db: Session = Depends(get_db)):
    """Últimas ações registradas no ADM (login, moderação, exportação, configuração), da mais recente à mais antiga."""
    filtro = "WHERE acao LIKE :a" if acao else ""
    rows = db.execute(
        text(f"SELECT id, acao, detalhe, ip, data FROM auditoria_adm {filtro} ORDER BY id DESC LIMIT :n"),  # nosec B608
        {"n": limite, **({"a": f"{acao.upper()}%"} if acao else {})},
    ).fetchall()
    return {"total": len(rows), "eventos": [
        {"id": r.id, "acao": r.acao, "detalhe": r.detalhe, "ip": mascarar_ip(r.ip or ""), "data": str(r.data)}
        for r in rows
    ]}

@app.get("/api/adm/historico", dependencies=[Depends(exigir_adm)])
def historico_relatos(dias: int = Query(30, ge=1, le=365), db: Session = Depends(get_db)):
    """Série histórica de relatos por dia, bairro e status no período informado."""
    hoje = datetime.now().date()
    inicio = hoje - timedelta(days=dias - 1)
    rows = db.execute(
        text("SELECT date(data_relato) AS dia, status_validacao AS st, bairro_relatado AS bairro FROM relatos_comunidade WHERE date(data_relato) >= :d AND COALESCE(status_validacao, '') <> 'ARQUIVADO'"),
        {"d": inicio.isoformat()}
    ).fetchall()
    por_dia = {(inicio + timedelta(days=i)).isoformat(): 0 for i in range(dias)}
    por_bairro, por_status = {}, {}
    for r in rows:
        if r.dia in por_dia:
            por_dia[r.dia] += 1
        b = (r.bairro or "NÃO INFORMADO").upper()
        por_bairro[b] = por_bairro.get(b, 0) + 1
        st = r.st or "APROVADO"
        por_status[st] = por_status.get(st, 0) + 1
    disparos = db.execute(
        text("SELECT COUNT(*) AS n FROM historico_disparos_telegram WHERE date(data_disparo) >= :d"),
        {"d": inicio.isoformat()}
    ).fetchone()
    return {
        "dias": dias,
        "total": len(rows),
        "por_dia": [{"dia": k, "total": v} for k, v in por_dia.items()],
        "por_bairro": sorted(
            [{"bairro": k, "total": v} for k, v in por_bairro.items()],
            key=lambda x: x["total"], reverse=True
        )[:10],
        "por_status": por_status,
        "disparos_telegram": disparos.n if disparos else 0
    }

# =========================================================================
# MOTOR DE BROADCAST E BOT OFICIAL NO TELEGRAM (ZERO CADASTRO PARA O MORADOR)
# =========================================================================
def sincronizar_assinantes_telegram(db: Session, bot_token: str, updates: list | None = None):
    """
    Consulta getUpdates do @sigweb_mindu_bot e cadastra automaticamente na tabela
    `destinos_telegram` qualquer morador que tenha clicado em 'Começar / Start' no Bot
    OU qualquer Canal/Grupo onde o Bot tenha sido adicionado!
    Se `updates` for informado (vindo do poller), usa essa lista em vez de consultar a API.
    """
    tk = (bot_token or "").strip()
    if not tk:
        return []
    novos = []
    try:
        url = f"https://api.telegram.org/bot{tk}/getUpdates"
        req = urllib.request.Request(url, headers={"User-Agent": "PMI-MINDU/1.0"})
        if updates is not None:
            opener = lambda r, timeout=5.0: _RespFalsa({"result": updates})
        else:
            opener = urllib.request.urlopen
        with opener(req, timeout=5.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            existentes = {
                str(r.chat_id)
                for r in db.execute(text("SELECT chat_id FROM destinos_telegram")).fetchall()
            }
            for upd in data.get("result", []):
                for key in ["message", "channel_post", "my_chat_member", "edited_channel_post"]:
                    obj = upd.get(key, {})
                    ch = obj.get("chat")
                    if ch and ch.get("id"):
                        cid = str(ch.get("id"))
                        title = ch.get("title") or ch.get("username") or ch.get("first_name") or cid
                        ctype = ch.get("type", "private")
                        if cid not in existentes:
                            db.execute(
                                text("""
                                    INSERT OR IGNORE INTO destinos_telegram (chat_id, titulo, tipo)
                                    VALUES (:cid, :tit, :tp)
                                """),
                                {"cid": cid, "tit": str(title), "tp": str(ctype)}
                            )
                            existentes.add(cid)
                            novos.append(cid)
                            # Envia mensagem automática de boas-vindas ao novo inscrito/grupo/canal!
                            try:
                                welcome_html = (
                                    f"✅ <b>CONECTADO AO SIGWEB — BACIA DO MINDU (MANAUS/AM)</b>\n\n"
                                    f"Olá, <b>{escapar_tg(title)}</b>! Você agora faz parte da rede de <b>Broadcast Oficial de Alertas Hidrológicos e Defesa Civil</b> da Sub-Bacia do Igarapé do Mindu.\n\n"
                                    f"📡 Sempre que um novo foco de inundação for validado pela Curadoria ou houver mudança no nível de alerta (ANA / INMET / SGB), você receberá o aviso e o pino de localização GPS automaticamente aqui!"
                                )
                                w_payload = json.dumps({
                                    "chat_id": cid,
                                    "text": welcome_html,
                                    "parse_mode": "HTML"
                                }).encode("utf-8")
                                w_req = urllib.request.Request(
                                    f"https://api.telegram.org/bot{tk}/sendMessage",
                                    data=w_payload,
                                    headers={"Content-Type": "application/json"}
                                )
                                urllib.request.urlopen(w_req, timeout=4.0)
                            except Exception:
                                pass
            if novos:
                # Se chat_id principal ainda estiver vazio, preenche com o primeiro detectado
                db.execute(
                    text("""
                        UPDATE config_telegram
                        SET chat_id = :cid
                        WHERE id = 1 AND (chat_id IS NULL OR chat_id = '')
                    """),
                    {"cid": novos[0]}
                )
                db.commit()
    except Exception:
        pass

    rows = db.execute(text("SELECT chat_id, titulo, tipo, data_cadastro FROM destinos_telegram ORDER BY data_cadastro DESC")).fetchall()
    return [
        {"chat_id": r.chat_id, "titulo": r.titulo, "tipo": r.tipo, "data_cadastro": str(r.data_cadastro)}
        for r in rows
    ]

def disparar_telegram_broadcast(
    db: Session,
    tipo_alerta: str,
    bairro: str,
    texto_html: str,
    lat: float = None,
    lng: float = None,
    forcar: bool = False
):
    """
    Dispara alerta oficial de Broadcast para todos os Canais, Grupos e Moradores
    conectados ao @sigweb_mindu_bot usando a API Oficial do Telegram e grava no
    log de auditoria `historico_disparos_telegram`.
    """
    cfg = db.execute(text("SELECT chat_id, link_canal, auto_disparo FROM config_telegram WHERE id = 1")).fetchone()
    bot_token = TELEGRAM_BOT_TOKEN
    chat_id_principal = (cfg.chat_id or "").strip() if cfg else ""
    auto_disparo = int(cfg.auto_disparo if cfg and cfg.auto_disparo is not None else 1)

    if not forcar and auto_disparo == 0:
        return {"enviado_api": False, "status": "AUTO_DISPARO_DESATIVADO"}

    # Sincroniza automaticamente novos inscritos/grupos/canais via getUpdates antes de disparar!
    assinantes = sincronizar_assinantes_telegram(db, bot_token) if bot_token else []
    link_canal_cfg = (cfg.link_canal or "https://t.me/alertasigweb").strip() if cfg else "https://t.me/alertasigweb"

    alvos = []
    if chat_id_principal:
        alvos.append(chat_id_principal)
    # Se o link público for de um canal (ex: https://t.me/alertasigweb), garante envio direto para @alertasigweb
    if "t.me/" in link_canal_cfg:
        slug = link_canal_cfg.split("t.me/")[-1].split("/")[0].split("?")[0].strip()
        if slug and not slug.lower().endswith("bot"):
            canal_at = f"@{slug.lstrip('@')}"
            if canal_at not in alvos:
                alvos.insert(0, canal_at)
    for a in assinantes:
        if a["chat_id"] not in alvos:
            alvos.append(a["chat_id"])

    status_envio = "REGISTRADO NO FEED PÚBLICO"
    enviado_api = False
    sucessos = 0
    erros_canal = []

    if bot_token and alvos:
        for cid in alvos:
            try:
                url_msg = f"https://api.telegram.org/bot{bot_token}/sendMessage"
                payload_msg = json.dumps({
                    "chat_id": cid,
                    "text": texto_html,
                    "parse_mode": "HTML",
                    "disable_web_page_preview": True
                }).encode("utf-8")
                req = urllib.request.Request(url_msg, data=payload_msg, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=6.0) as resp:
                    res_data = json.loads(resp.read().decode("utf-8"))
                    if res_data.get("ok"):
                        enviado_api = True
                        sucessos += 1

                # Se possuir coordenadas GPS, envia o pino clicável nativo do Telegram logo abaixo!
                if enviado_api and lat is not None and lng is not None:
                    url_loc = f"https://api.telegram.org/bot{bot_token}/sendLocation"
                    payload_loc = json.dumps({
                        "chat_id": cid,
                        "latitude": float(lat),
                        "longitude": float(lng)
                    }).encode("utf-8")
                    req_loc = urllib.request.Request(url_loc, data=payload_loc, headers={"Content-Type": "application/json"})
                    with urllib.request.urlopen(req_loc, timeout=5.0):
                        pass
            except Exception as e:
                erros_canal.append(f"{cid}: {str(e)[:60]}")

        if sucessos > 0 and not erros_canal:
            status_envio = f"ENVIADO AO TELEGRAM ({sucessos} destino(s): {', '.join(alvos[:3])})"
        elif sucessos > 0 and erros_canal:
            status_envio = f"ENVIADO ({sucessos} ok) | AVISO CANAL ({erros_canal[0]} -> Adicione @sigweb_mindu_bot como Administrador do Canal!)"
        elif erros_canal:
            status_envio = f"FALHA NO CANAL ({erros_canal[0]} -> Adicione @sigweb_mindu_bot como Administrador do canal @alertasigweb!)"

    # Limpa tags HTML simples para salvar versão legível no feed público da interface web
    texto_limpo = html.unescape(re.sub(r"<[^>]+>", "", texto_html)).strip()

    db.execute(
        text("""
            INSERT INTO historico_disparos_telegram (tipo_alerta, bairro, mensagem, status_envio)
            VALUES (:tipo, :bairro, :msg, :st)
        """),
        {"tipo": tipo_alerta, "bairro": bairro, "msg": texto_limpo, "st": status_envio}
    )
    db.commit()
    return {"enviado_api": enviado_api, "status": status_envio, "destinos_atingidos": sucessos}

# =========================================================================
# RECEBIMENTO DE RELATOS (FOTO + LOCALIZAÇÃO) PELO BOT DO TELEGRAM
# =========================================================================
class _RespFalsa:
    """Imita a resposta de urlopen para reaproveitar updates já baixados pelo poller."""
    def __init__(self, payload):
        self._b = json.dumps(payload).encode("utf-8")
    def read(self):
        return self._b
    def __enter__(self):
        return self
    def __exit__(self, *a):
        return False

_TG_OFFSET = None
_TG_PENDENTES = {}   # chat_id -> {"foto": url, "desc": texto, "ts": epoch}
_TG_ULTIMO_RELATO = {}   # chat_id -> epoch do último relato criado
_TG_ULTIMA_FOTO = {}     # chat_id -> epoch da última foto baixada
TG_COOLDOWN_RELATO_S = 180   # 1 relato a cada 3 minutos por usuário
TG_COOLDOWN_FOTO_S = 15      # 1 foto a cada 15 segundos por usuário
_BAIRROS_GDF = None

def _tg_api(tk: str, metodo: str, payload: dict | None = None, timeout: float = 8.0):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{tk}/{metodo}",
        data=data,
        headers={"Content-Type": "application/json", "User-Agent": "PMI-MINDU/1.0"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))

def _tg_responder(tk: str, chat_id, texto: str):
    try:
        _tg_api(tk, "sendMessage", {"chat_id": chat_id, "text": texto, "parse_mode": "HTML"})
    except Exception:
        pass

def _tg_baixar_foto(tk: str, file_id: str) -> str:
    info = _tg_api(tk, "getFile", {"file_id": file_id})
    res = info.get("result", {})
    caminho = res.get("file_path", "")
    tamanho = res.get("file_size", 0)
    
    if tamanho > TAMANHO_MAX_FOTO:
        raise ValueError("Foto excede o limite máximo permitido de 5MB")

    with urllib.request.urlopen(f"https://api.telegram.org/file/bot{tk}/{caminho}", timeout=20) as r:
        dados = r.read(TAMANHO_MAX_FOTO + 1)
    return f"/uploads/{salvar_imagem_limpa(dados, UPLOADS_DIR)}"

def _detectar_bairro(lat: float, lng: float) -> str:
    global _BAIRROS_GDF
    try:
        if _BAIRROS_GDF is None:
            _BAIRROS_GDF = gpd.read_file(os.path.join(PROCESSED_DIR, "bairros_mindu.geojson")).to_crs(epsg=4326)
        hit = _BAIRROS_GDF[_BAIRROS_GDF.geometry.contains(Point(lng, lat))]
        if len(hit):
            return str(hit.iloc[0]["NOME"]).upper()
    except Exception:
        pass
    return "NÃO IDENTIFICADO (via Telegram)"

_TG_AJUDA = (
    "👋 <b>SIGWEB — Bacia do Mindu</b>\n\n"
    "Para reportar um alagamento:\n"
    "1️⃣ Envie uma <b>foto</b> (pode escrever uma legenda descrevendo a situação)\n"
    "2️⃣ Em seguida envie sua <b>localização</b> (clipe 📎 → Localização)\n\n"
    "Seu relato será analisado pela Curadoria antes de aparecer no mapa.\n\n"
    "🔒 Envie /privacidade para saber o que guardamos."
)

_TG_PRIVACIDADE = (
    "🔒 <b>Privacidade</b>\n\n"
    "Ao conversar com o bot, guardamos o identificador da conversa e o seu nome ou usuário do Telegram, "
    "para enviar os alertas.\n\n"
    "Ao enviar um relato, guardamos também o local, o bairro, a descrição, a foto e os 4 últimos dígitos "
    "do identificador da conversa. Depois de aprovado, o relato aparece no mapa público (sem esses dígitos). "
    "Após 1 ano, apagamos a descrição, a foto e os dígitos e deixamos só o local aproximado.\n\n"
    "Não envie fotos com rostos ou placas, nem escreva nomes, telefones ou o número de casas."
)

def _tg_processar_mensagem(tk: str, msg: dict):
    chat = msg.get("chat", {})
    if chat.get("type") != "private":
        return
    cid = str(chat.get("id"))
    agora = time.time()

    if msg.get("photo"):
        if agora - _TG_ULTIMA_FOTO.get(cid, 0) < TG_COOLDOWN_FOTO_S:
            _tg_responder(tk, cid, "⏳ Aguarde alguns segundos antes de enviar outra foto.")
            return
        _TG_ULTIMA_FOTO[cid] = agora
        try:
            url = _tg_baixar_foto(tk, msg["photo"][-1]["file_id"])
        except Exception:
            _tg_responder(tk, cid, "⚠️ Não consegui baixar a foto. Tente enviar novamente.")
            return
        _TG_PENDENTES[cid] = {"foto": url, "desc": (msg.get("caption") or "").strip(), "ts": agora}
        _tg_responder(tk, cid, "📸 <b>Foto recebida!</b> Agora envie sua <b>localização</b> (clipe 📎 → Localização) para registrar o alagamento.")
    elif msg.get("location"):
        espera = int(TG_COOLDOWN_RELATO_S - (agora - _TG_ULTIMO_RELATO.get(cid, 0)))
        if espera > 0:
            _TG_PENDENTES.pop(cid, None)
            _tg_responder(tk, cid, f"⏳ Você já enviou um relato há pouco. Aguarde cerca de {max(1, espera // 60 + (1 if espera % 60 else 0))} min para enviar outro.")
            return
        loc = msg["location"]
        pend = _TG_PENDENTES.pop(cid, None)
        if pend and agora - pend["ts"] > 900:
            pend = None
        lat, lng = float(loc["latitude"]), float(loc["longitude"])
        db = SessionLocal()
        try:
            receber_relato_cidadao(
                RelatoComunidadePayload(
                    telefone_anonimizado=f"TG-{cid[-4:]}",
                    bairro_relatado=_detectar_bairro(lat, lng),
                    nivel_agua_estimado="Não informado (via Telegram)",
                    descricao=(pend["desc"][:1000] if pend and pend["desc"] else "Relato enviado pelo Telegram"),
                    latitude=lat,
                    longitude=lng
                ),
                db,
                foto=pend["foto"] if pend else None
            )
            _TG_ULTIMO_RELATO[cid] = agora
            _tg_responder(tk, cid, "✅ <b>Relato recebido!</b> Ele será analisado pela Curadoria do SIGWEB. Obrigado por colaborar!\n\n🔒 /privacidade")
        except Exception:
            _tg_responder(tk, cid, "⚠️ Não foi possível registrar o relato agora. Tente novamente.")
        finally:
            db.close()
    elif msg.get("text"):
        texto = msg["text"].strip()
        pend = _TG_PENDENTES.get(cid)
        if texto.lower().startswith("/privacidade"):
            _tg_responder(tk, cid, _TG_PRIVACIDADE)
        elif texto.startswith("/"):
            _tg_responder(tk, cid, _TG_AJUDA)
        elif pend and not pend["desc"]:
            pend["desc"] = texto
            _tg_responder(tk, cid, "📝 Descrição anotada! Agora envie sua <b>localização</b> (clipe 📎 → Localização).")
        else:
            _tg_responder(tk, cid, _TG_AJUDA)

def _tg_poll_loop():
    global _TG_OFFSET
    while True:
        try:
            db = SessionLocal()
            try:
                tk = TELEGRAM_BOT_TOKEN
                if tk:
                    payload = {"timeout": 0}
                    if _TG_OFFSET is not None:
                        payload["offset"] = _TG_OFFSET
                    updates = _tg_api(tk, "getUpdates", payload).get("result", [])
                    if updates:
                        sincronizar_assinantes_telegram(db, tk, updates=updates)
                        for u in updates:
                            _TG_OFFSET = max(_TG_OFFSET or 0, u["update_id"] + 1)
                            if "message" in u:
                                _tg_processar_mensagem(tk, u["message"])
            finally:
                db.close()
        except Exception:
            pass
        time.sleep(4)

def _executar_retencao():
    """Aplica o prazo de guarda dos dados pessoais (ver retencao.py)."""
    db = SessionLocal()
    try:
        feito = aplicar_retencao(db, UPLOADS_DIR)
        if any(feito.values()):
            registrar_auditoria(db, "RETENCAO", " | ".join(f"{k}={v}" for k, v in feito.items()))
            db.commit()
            registro.info("retencao aplicada", extra={"dados": feito})
    except Exception:
        db.rollback()
        registro.exception("Falha ao aplicar a retenção de dados")
    finally:
        db.close()

def _laco_retencao():
    while True:
        _executar_retencao()
        time.sleep(24 * 3600)

@app.on_event("startup")
def iniciar_retencao():
    threading.Thread(target=_laco_retencao, daemon=True).start()

@app.on_event("startup")
def iniciar_poller_telegram():
    threading.Thread(target=_tg_poll_loop, daemon=True).start()

@app.patch("/api/adm/relatos/{id_relato}", dependencies=[Depends(exigir_adm)])
def moderar_relato_adm(id_relato: int, payload: ModerarRelatoPayload, db: Session = Depends(get_db)):
    acao = payload.acao.upper()
    if acao not in ("APROVADO", "REJEITADO", "ENCERRADO", "PENDENTE", "EXCLUIR"):
        raise HTTPException(status_code=422, detail="Ação de moderação inválida.")
    row = db.execute(text("SELECT * FROM relatos_comunidade WHERE id_relato = :id"), {"id": id_relato}).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Relato não encontrado.")
    novo = "ARQUIVADO" if acao == "EXCLUIR" else acao
    db.execute(
        text("UPDATE relatos_comunidade SET status_validacao = :st WHERE id_relato = :id"),
        {"st": novo, "id": id_relato}
    )
    registrar_auditoria(db, f"RELATO_{novo}", f"relato {id_relato} (antes: {row.status_validacao})")
    db.commit()
    if acao == "EXCLUIR":
        return {"mensagem": f"Relato #{id_relato} arquivado: saiu do mapa e da fila."}
    else:
        tg_info = None
        if acao == "APROVADO" and row:
            msg_tg = formatar_template_alerta(
                db, row.bairro_relatado, row.nivel_agua_estimado, row.descricao,
                row.latitude, row.longitude,
                getattr(row, 'score_veracidade', 'Aprovado pela Curadoria ADM')
            )
            tg_info = disparar_telegram_broadcast(
                db=db,
                tipo_alerta="RELATO COMUNITÁRIO APROVADO",
                bairro=row.bairro_relatado,
                texto_html=msg_tg,
                lat=row.latitude,
                lng=row.longitude
            )
        if acao == "ENCERRADO" and row:
            msg_enc = (
                f"✅ <b>ALAGAMENTO ENCERRADO — SIGWEB BACIA DO MINDU</b>\n\n"
                f"📍 <b>Bairro:</b> {escapar_tg(row.bairro_relatado)}\n"
                f"🌊 A situação reportada em <b>{escapar_tg(row.bairro_relatado)}</b> foi normalizada e o ponto foi removido do mapa público.\n\n"
                f"🙏 Obrigado por colaborar com o monitoramento."
            )
            tg_info = disparar_telegram_broadcast(
                db=db,
                tipo_alerta="ALAGAMENTO ENCERRADO",
                bairro=row.bairro_relatado,
                texto_html=msg_enc
            )
        return {"mensagem": f"Relato #{id_relato} atualizado para {acao}!", "telegram": tg_info}

@app.post("/api/adm/aprovar-lote-alta", dependencies=[Depends(exigir_adm)])
def aprovar_lote_alta_confiabilidade(db: Session = Depends(get_db)):
    pendentes_alta = db.execute(text("""
        SELECT * FROM relatos_comunidade
        WHERE status_validacao = 'PENDENTE' AND score_veracidade LIKE '%ALTA%'
    """)).fetchall()
    db.execute(text("""
        UPDATE relatos_comunidade
        SET status_validacao = 'APROVADO'
        WHERE status_validacao = 'PENDENTE' AND score_veracidade LIKE '%ALTA%'
    """))
    registrar_auditoria(db, "APROVACAO_EM_LOTE", "relatos " + ",".join(str(r.id_relato) for r in pendentes_alta))
    db.commit()
    if pendentes_alta:
        bairros_str = ", ".join(sorted(list({r.bairro_relatado for r in pendentes_alta})))
        msg_lote = (
            f"🚨 <b>LOTE DE {len(pendentes_alta)} ALERTAS VALIDADOS — SIGWEB MINDU</b>\n\n"
            f"📍 <b>Bairros Atingidos:</b> {escapar_tg(bairros_str)}\n"
            f"🛡️ <b>Auditoria Geoespacial:</b> {len(pendentes_alta)} ocorrências com ALTA CONFIABILIDADE (cruzamento SGB/CPRM) acabam de ser homologadas no mapa oficial.\n\n"
            f"🗺️ Consulte os pinos em tempo real no painel público SIGWEB Mindu."
        )
        disparar_telegram_broadcast(
            db=db,
            tipo_alerta=f"LOTE ({len(pendentes_alta)} FOCOS APROVADOS)",
            bairro=bairros_str,
            texto_html=msg_lote,
            lat=pendentes_alta[0].latitude,
            lng=pendentes_alta[0].longitude
        )
    return {"mensagem": f"{len(pendentes_alta)} relatos pendentes de ALTA CONFIABILIDADE foram aprovados e transmitidos ao Canal Telegram!"}

class ConfigTelegramPayload(BaseModel):
    chat_id: str = Field("", description="ID do Canal/Grupo (ex: @alerta_mindu ou -100123456789)")
    link_canal: str = Field("https://t.me/alerta_mindu_sigweb", description="Link público t.me para QR Code")
    auto_disparo: bool = Field(True, description="Disparar automaticamente ao aprovar relatos")
    template_alerta: str = Field("", description="Modelo da mensagem automática de alerta")

class DisparoManualTelegramPayload(BaseModel):
    tipo_boletim: str = Field("HIDROLOGICO", description="'HIDROLOGICO' ou 'PERSONALIZADO'")
    bairro_alvo: str = Field("TODA A BACIA DO MINDU", description="Bairro ou recorte")
    mensagem_customizada: str = Field("", description="Texto opcional caso personalizado")

def _ler_status_telegram(db: Session) -> dict:
    cfg = db.execute(text("SELECT chat_id, link_canal, auto_disparo, template_alerta FROM config_telegram WHERE id = 1")).fetchone()
    rows = db.execute(text("SELECT * FROM historico_disparos_telegram ORDER BY id DESC LIMIT 15")).fetchall()
    return {
        "bot_configurado": bool(TELEGRAM_BOT_TOKEN),
        "bot_username": "@sigweb_mindu_bot",
        "chat_id": (cfg.chat_id or "").strip() if cfg else "",
        "link_canal": (cfg.link_canal or "https://t.me/sigweb_mindu_bot").strip() if cfg else "https://t.me/sigweb_mindu_bot",
        "auto_disparo": bool(cfg.auto_disparo) if cfg and cfg.auto_disparo is not None else True,
        "template_alerta": (cfg.template_alerta or "").strip() if cfg and cfg.template_alerta else TEMPLATE_PADRAO_TELEGRAM,
        "template_padrao": TEMPLATE_PADRAO_TELEGRAM,
        "historico": [
            {
                "id": r.id,
                "tipo_alerta": r.tipo_alerta,
                "bairro": r.bairro,
                "mensagem": r.mensagem,
                "status_envio": r.status_envio,
                "data_disparo": str(r.data_disparo)
            }
            for r in rows
        ]
    }

@app.get("/api/telegram/status")
def obter_status_telegram_publico(db: Session = Depends(get_db)):
    """Dados do canal exibidos à sociedade, sem inscritos, IDs de chat ou detalhes de envio."""
    st = _ler_status_telegram(db)
    return {
        "bot_configurado": st["bot_configurado"],
        "bot_username": st["bot_username"],
        "link_canal": st["link_canal"],
        "historico": [
            {k: h[k] for k in ("id", "tipo_alerta", "bairro", "mensagem", "data_disparo")}
            for h in st["historico"]
        ]
    }

@app.get("/api/adm/telegram/status", dependencies=[Depends(exigir_adm)])
def obter_status_telegram_adm(db: Session = Depends(get_db)):
    assinantes = sincronizar_assinantes_telegram(db, TELEGRAM_BOT_TOKEN) if TELEGRAM_BOT_TOKEN else []
    # Lê depois da sincronização, que pode ter preenchido o chat_id
    return {**_ler_status_telegram(db), "assinantes_ativos": assinantes}

@app.post("/api/adm/telegram/config", dependencies=[Depends(exigir_adm)])
def salvar_config_telegram(payload: ConfigTelegramPayload, db: Session = Depends(get_db)):
    db.execute(
        text("""
            UPDATE config_telegram
            SET chat_id = :cid, link_canal = :lnk, auto_disparo = :auto,
                template_alerta = :tpl
            WHERE id = 1
        """),
        {
            "tpl": payload.template_alerta.strip() or TEMPLATE_PADRAO_TELEGRAM,
            "cid": payload.chat_id.strip(),
            "lnk": payload.link_canal.strip() or "https://t.me/alerta_mindu_sigweb",
            "auto": 1 if payload.auto_disparo else 0
        }
    )
    registrar_auditoria(db, "CONFIG_TELEGRAM", f"canal {payload.link_canal.strip()}")
    db.commit()
    return {"mensagem": "Configuração do Bot e Canal Telegram salva com sucesso!"}

@app.get("/api/adm/telegram/descobrir-chats", dependencies=[Depends(exigir_adm)])
def descobrir_chats_telegram():
    """
    Consulta getUpdates na API Oficial do Telegram para descobrir automaticamente
    o chat_id e o link de qualquer Canal ou Grupo onde o Bot foi adicionado!
    """
    tk = TELEGRAM_BOT_TOKEN
    if not tk:
        raise HTTPException(status_code=400, detail="Defina TELEGRAM_BOT_TOKEN no arquivo backend/.env e reinicie a API.")
    try:
        url = f"https://api.telegram.org/bot{tk}/getUpdates"
        req = urllib.request.Request(url, headers={"User-Agent": "PMI-MINDU/1.0"})
        with urllib.request.urlopen(req, timeout=6.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            chats_encontrados = {}
            for upd in data.get("result", []):
                for key in ["message", "channel_post", "my_chat_member", "edited_channel_post"]:
                    obj = upd.get(key, {})
                    ch = obj.get("chat")
                    if ch and ch.get("id"):
                        cid = str(ch.get("id"))
                        title = ch.get("title") or ch.get("username") or ch.get("first_name") or cid
                        uname = ch.get("username")
                        ctype = ch.get("type", "chat")
                        chats_encontrados[cid] = {
                            "chat_id": f"@{uname}" if uname and ctype == "channel" else cid,
                            "chat_id_numerico": cid,
                            "titulo": title,
                            "tipo": ctype,
                            "link_sugerido": f"https://t.me/{uname}" if uname else "https://t.me/alerta_mindu_sigweb"
                        }
            return {
                "ok": True,
                "chats": list(chats_encontrados.values()),
                "dica": "Se a lista estiver vazia, envie qualquer mensagem de teste ('Oi') dentro do seu Canal ou Grupo do Telegram onde o Bot é Administrador e clique novamente!"
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Não foi possível consultar o Bot no Telegram: {str(e).replace(tk, '***')}")

@app.post("/api/adm/telegram/disparar-boletim", dependencies=[Depends(exigir_adm)])
def disparar_boletim_telegram_adm(payload: DisparoManualTelegramPayload, db: Session = Depends(get_db)):
    ana = buscar_telemetria_ana_manaus()
    meteo = buscar_meteorologia_tempo_real_manaus()
    cota_rn = ana["cota_rio_negro_m"]
    chuva_24h = meteo["previsao_24h_mm"]
    temp_c = meteo["temperatura_c"]
    umid = meteo["umidade_pct"]
    prob = meteo["probabilidade_chuva_24h_pct"]
    txt_cota = f"{cota_rn:.2f}m" if cota_rn is not None else "indisponível"
    txt_chuva = f"{chuva_24h}mm" if chuva_24h is not None else "indisponível"
    registrar_auditoria(db, "DISPARO_BOLETIM", f"{payload.tipo_boletim} | {payload.bairro_alvo}")
    db.commit()

    if payload.tipo_boletim.upper() == "PERSONALIZADO" and payload.mensagem_customizada.strip():
        msg_html = (
            f"📢 <b>COMUNICADO OFICIAL DEFESA CIVIL — SIGWEB BACIA DO MINDU</b>\n\n"
            f"📍 <b>Área de Abrangência:</b> {escapar_tg(payload.bairro_alvo)}\n"
            f"📝 <b>Mensagem:</b> {escapar_tg(payload.mensagem_customizada.strip())}\n\n"
            f"📊 <b>Telemetria Atual:</b> Rio Negro {txt_cota} | Previsão Chuva 24h: {txt_chuva}\n"
            f"☎️ <b>Emergência:</b> 199 (Defesa Civil) | 193 (Corpo de Bombeiros)"
        )
        res = disparar_telegram_broadcast(
            db=db,
            tipo_alerta="COMUNICADO DEFESA CIVIL",
            bairro=payload.bairro_alvo,
            texto_html=msg_html,
            lat=-3.0766,
            lng=-59.9912,
            forcar=True
        )
    else:
        if cota_rn is None or chuva_24h is None:
            raise HTTPException(
                status_code=503,
                detail="Boletim NÃO enviado: ANA ou Open-Meteo indisponível. Tente mais tarde ou envie um comunicado personalizado."
            )
        txt_prob = f" ({prob:.0f}% prob.)" if prob is not None else ""
        linha_tempo = (
            f"🌡️ <b>Condição Meteorológica:</b> {temp_c}°C | Umidade {umid:.0f}%\n"
            if temp_c is not None and umid is not None else ""
        )
        # Mesma regra do site, para o canal não contradizer o painel
        medida = buscar_chuva_cemaden()
        nivel_str = calcular_diagnostico_prognostico(cota_rn, medida["max_1h_mm"], medida["max_24h_mm"], chuva_24h)["nivel_alerta"]
        msg_html = (
            f"📡 <b>BOLETIM HIDROLÓGICO EM TEMPO REAL — BACIA DO MINDU</b>\n\n"
            f"🚦 <b>Estágio Operacional:</b> {nivel_str}\n"
            f"🌊 <b>Cota Rio Negro (ANA 14990000):</b> {cota_rn:.2f} m\n"
            f"🌧️ <b>Previsão de Chuva (Próx. 24h):</b> {chuva_24h} mm {txt_prob}\n"
            f"{linha_tempo}"
            f"📍 <b>Bairros Prioritários (SGB/CPRM):</b> Jorge Teixeira, Parque 10, União, Coroado, São José Operário e Cachoeirinha.\n\n"
            f"🗺️ <i>Acompanhe o mapa interativo e envie relatos georreferenciados pelo portal SIGWEB Mindu.</i>"
        )
        res = disparar_telegram_broadcast(
            db=db,
            tipo_alerta="BOLETIM HIDROLÓGICO OFICIAL",
            bairro="TODA A BACIA DO MINDU",
            texto_html=msg_html,
            lat=-3.0599,
            lng=-59.9678,
            forcar=True
        )

    return {"mensagem": f"Boletim processado com sucesso ({res['status']})!", "resultado": res}

@app.get("/api/adm/exportar-relatos", dependencies=[Depends(exigir_adm)])
def exportar_relatos_adm(
    formato: str = Query("csv", description="csv ou geojson"),
    apenas_aprovados: bool = Query(False),
    db: Session = Depends(get_db)
):
    agora_str = datetime.now().strftime("%Y%m%d_%H%M")
    registrar_auditoria(db, "EXPORTACAO_RELATOS", f"{formato} | apenas_aprovados={apenas_aprovados}")
    db.commit()
    if apenas_aprovados:
        query = text("SELECT * FROM relatos_comunidade WHERE status_validacao = 'APROVADO' ORDER BY id_relato DESC")
    else:
        query = text("SELECT * FROM relatos_comunidade ORDER BY id_relato DESC")
    rows = db.execute(query).fetchall()

    if formato.lower() == "geojson":
        features = []
        for r in rows:
            features.append({
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [r.longitude, r.latitude]},
                "properties": {
                    "id_relato": r.id_relato,
                    "bairro": r.bairro_relatado,
                    "nivel_agua": r.nivel_agua_estimado,
                    "descricao": r.descricao,
                    "status_validacao": getattr(r, "status_validacao", "APROVADO"),
                    "score_veracidade": getattr(r, "score_veracidade", ""),
                    "telefone_final": r.telefone_anonimizado,
                    "data_relato": str(getattr(r, "data_relato", ""))
                }
            })
        fc = {"type": "FeatureCollection", "features": features}
        return StreamingResponse(
            iter([json.dumps(fc, ensure_ascii=False, indent=2)]),
            media_type="application/geo+json; charset=utf-8",
            headers={"Content-Disposition": f"attachment; filename=relatos_ciencia_cidada_mindu_{agora_str}.geojson"}
        )

    linhas = []
    for r in rows:
        linhas.append({
            "ID_RELATO": r.id_relato,
            "STATUS_CURADORIA": getattr(r, "status_validacao", "APROVADO"),
            "SCORE_VERACIDADE_IA_SIG": getattr(r, "score_veracidade", ""),
            "BAIRRO": r.bairro_relatado,
            "NIVEL_AGUA_SEVERIDADE": r.nivel_agua_estimado,
            "DESCRICAO_MORADOR": r.descricao,
            "LATITUDE_WGS84": r.latitude,
            "LONGITUDE_WGS84": r.longitude,
            "TELEFONE_FINAL": r.telefone_anonimizado,
            "DATA_HORA_REGISTRO": str(getattr(r, "data_relato", ""))
        })
    if not linhas:
        linhas = [{"OBSERVACAO": "Nenhum relato encontrado no banco para o filtro selecionado."}]
    return gerar_streaming_csv(linhas, f"relatos_ciencia_cidada_mindu_{agora_str}.csv")

@app.delete("/api/webhook/relatos", dependencies=[Depends(exigir_adm)])
def limpar_todos_relatos(
    apenas_pendentes: bool = Query(False),
    confirmar: str = Query("", description="Envie ARQUIVAR para confirmar"),
    db: Session = Depends(get_db)
):
    """Arquiva em vez de apagar: o registro continua no banco e na exportação."""
    if confirmar != "ARQUIVAR":
        raise HTTPException(status_code=400, detail="Confirmação ausente: nada foi alterado.")
    if apenas_pendentes:
        comando = text("UPDATE relatos_comunidade SET status_validacao = 'ARQUIVADO' WHERE status_validacao = 'PENDENTE'")
    else:
        comando = text("UPDATE relatos_comunidade SET status_validacao = 'ARQUIVADO' WHERE COALESCE(status_validacao, '') <> 'ARQUIVADO'")
    try:
        total = db.execute(comando).rowcount
        registrar_auditoria(db, "ARQUIVAMENTO_EM_MASSA", f"{total} relatos | apenas_pendentes={apenas_pendentes}")
        db.commit()
        return {"mensagem": f"{total} alertas comunitários arquivados.", "arquivados": total}
    except Exception:
        db.rollback()
        registro.exception("Falha ao arquivar relatos")
        raise HTTPException(status_code=500, detail="Não foi possível arquivar os relatos.")

if __name__ == "__main__":
    import uvicorn
    # Uso local: 0.0.0.0 permite abrir o painel pelo celular na mesma rede. Em produção quem sobe é o Docker.
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)  # nosec B104
