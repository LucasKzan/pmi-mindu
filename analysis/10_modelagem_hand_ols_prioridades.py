#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
10_modelagem_hand_ols_prioridades.py
===============================================================================
Pipeline analítico reprodutível aderente às Seções 5.6 e 5.7.1 do documento:
  - 5.6.1: Até 9 configurações do HAND (3 limiares de drenagem x 3 cortes de altura)
  - 5.6.2: Inventário de evidências independentes e métricas (CSI, Omissão,
           Indicação Excedente e proporção de pontos em área indicada)
  - 5.6.3: Consistência espacial C(x) = soma(I_k(x))/K e matriz IoU par-a-par
  - 5.6.4: Regressão OLS A(t) = b0 + b1*t + erro (statsmodels quando disponível,
           com avaliação temporal nos anos finais) e 3 cenários exploratórios
           (Referência, Tendência 5 anos, Contenção exploratória)
  - 5.7.1: Matriz de até 27 combinações (HAND x Cenários) com ordenações
           SEPARADAS de Magnitude Absoluta (ha) e Exposição Relativa (%),
           preservando empates e definindo "Prioridade Persistente".

IMPORTANTE (Transparência Científica — Seções 5.4, 5.6 e 5.9.1):
  - O HAND vem de analysis/15_hand_anadem.py e a área urbanizada, de
    analysis/16_area_urbanizada_mapbiomas.py (MapBiomas Coleção 10). Os dois são
    dados medidos. Os cenários de 2029 são projeções e assim são rotulados.
"""

import json
import os
from datetime import datetime, timezone
import numpy as np

try:
    import statsmodels.api as sm
    from statsmodels.stats.stattools import durbin_watson
    HAS_STATSMODELS = True
except ImportError:
    HAS_STATSMODELS = False

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
PRODUCTS_DIR = os.path.join(BASE_DIR, "data", "products")
PUBLIC_DATA_DIR = os.path.join(BASE_DIR, "frontend", "sigweb-dashboard", "public", "data")

os.makedirs(PRODUCTS_DIR, exist_ok=True)
os.makedirs(PUBLIC_DATA_DIR, exist_ok=True)


# -----------------------------------------------------------------------------
# 1. MÉTRICAS DE AVALIAÇÃO COM EVIDÊNCIAS INDEPENDENTES (SEÇÃO 5.6.2)
# -----------------------------------------------------------------------------
def calcular_metricas_evidencia_poligonal(vp_ha: float, fp_ha: float, fn_ha: float) -> dict:
    """
    Calcula CSI, proporção de omissão e proporção de indicação excedente,
    reportando denominadores e tratando denominador nulo como 'N/A'.
    """
    den_csi = vp_ha + fp_ha + fn_ha
    den_omissao = vp_ha + fn_ha
    den_excedente = vp_ha + fp_ha

    return {
        "vp_ha": round(vp_ha, 3),
        "fp_ha": round(fp_ha, 3),
        "fn_ha": round(fn_ha, 3),
        "denominadores": {
            "csi_vp_fp_fn_ha": round(den_csi, 3),
            "omissao_vp_fn_ha": round(den_omissao, 3),
            "excedente_vp_fp_ha": round(den_excedente, 3),
        },
        "csi": round(vp_ha / den_csi, 4) if den_csi > 0 else "N/A",
        "proporcao_omissao": round(fn_ha / den_omissao, 4) if den_omissao > 0 else "N/A",
        "proporcao_indicacao_excedente": round(fp_ha / den_excedente, 4) if den_excedente > 0 else "N/A",
    }


PMSB = "https://planodesaneamento.manaus.am.gov.br/wp-content/uploads/2025/12/Diagnostico-e-Prognostico-Drenagem-Urbana.pdf"
SINAGEO = "https://www.sinageo.org.br/2016/trabalhos/8/8-46-1418.html"
D24AM = "https://d24am.com/amazonas/temporal-deixa-manaus-debaixo-dagua-e-ruas-se-transformam-em-rios-veja/"
A_CRITICA = ("https://www.acritica.com/manaus/a-agua-acabou-com-tudo-alagamentos-deixam-familias-desabrigadas-"
             "em-manaus-1.367179")

# (data, local, bairro, processo, fonte, endereço, observação). Sem nomes de moradores.
OCORRENCIAS = [
    ("2011-02-09", "Comunidade Riacho Doce", "Cidade Nova", "indeterminado", "Sinageo 2016, citando A Crítica", SINAGEO,
     "Citada como um dos pontos mais atingidos; não é uma rua."),
    ("2012-04-07", "Rua Capiúba", "Jorge Teixeira", "extravasamento_fluvial", "Sinageo 2016, citando DM24AM", SINAGEO,
     "Transbordo do igarapé do Mindu. Rua não encontrada no OpenStreetMap."),
    ("2024-12-13", "Bairro da União", "União", "alagamento_pluvial", "Plano de Saneamento de Manaus, p. 91", PMSB,
     "Só o bairro é informado; acumulado de 51,84 mm."),
    ("2025-01-24", "Avenida Alphaville", "Novo Aleixo", "indeterminado", "Plano de Saneamento de Manaus, p. 92", PMSB,
     "Via não encontrada no OpenStreetMap."),
    ("2025-01-24", "Gustavo Nascimento", "Cidade de Deus", "indeterminado", "Plano de Saneamento de Manaus, p. 92", PMSB,
     "Via não encontrada no OpenStreetMap."),
    ("2025-01-24", "Rua 7", "Cidade Nova", "indeterminado", "Plano de Saneamento de Manaus, p. 92", PMSB,
     "Há várias ruas com esse nome no bairro."),
    ("2025-01-24", "Rua Leônidas", "Jorge Teixeira", "indeterminado", "D24AM, 24 jan. 2025", D24AM,
     "Localizada no OpenStreetMap (via 50074597)."),
    (None, "Rua I", "Jorge Teixeira", "extravasamento_fluvial", "A Crítica, 15 mar. 2025", A_CRITICA,
     "Transbordo recorrente do igarapé do Mindu; data do evento não informada. Rua não encontrada nesse bairro no "
     "OpenStreetMap."),
]


def montar_inventario_eventos(rua_leonidas: dict) -> dict:
    """Ocorrências publicadas de alagamento ou inundação ligadas à bacia (Seção 5.6.2)."""
    return {
        "natureza": "Ocorrências publicadas",
        "aviso_metodologico": (
            "Ocorrências reais reunidas em plano oficial, artigo e jornais. Nenhuma fonte informa coordenadas, e só uma "
            "rua pôde ser localizada sem ambiguidade. Por isso não se calcula taxa de acerto do HAND, e a lista não "
            "representa todos os alagamentos da bacia."
        ),
        "consulta_em": "2026-12-26",
        "eventos": [{
            "id_evento": f"OC-{i:02d}", "data": data, "local": local, "bairro": bairro, "processo_fisico": processo,
            "fonte": fonte, "endereco_fonte": url, "observacao": obs, "localizada": local == "Rua Leônidas",
            **({"hand_ana_no_trajeto": rua_leonidas} if local == "Rua Leônidas" else {}),
        } for i, (data, local, bairro, processo, fonte, url, obs) in enumerate(OCORRENCIAS, 1)],
    }


# -----------------------------------------------------------------------------
# 2. REGRESSÃO LINEAR OLS A(t) = b0 + b1*t + erro (SEÇÃO 5.6.4, ETAPA 10)
# -----------------------------------------------------------------------------
def ajustar_ols_area_construida(anos: list[int], areas_ha: list[float], anos_validacao: int = 5) -> dict:
    """
    Ajusta A(t) = b0 + b1 * t + erro separando os anos finais para avaliação temporal.
    Depois da avaliação, a inclinação usada na projeção é reajustada com a série inteira. O acréscimo de 5 anos é
    5 x inclinação, somado à última área observada, para a projeção não cair abaixo do que já existe.
    Usa statsmodels.api.OLS quando instalado; caso contrário usa solução analítica equivalente.
    """
    t_all = np.array(anos, dtype=float)
    y_all = np.array(areas_ha, dtype=float)

    t_train, y_train = t_all[:-anos_validacao], y_all[:-anos_validacao]
    t_val, y_val = t_all[-anos_validacao:], y_all[-anos_validacao:]

    if HAS_STATSMODELS:
        X_train = sm.add_constant(t_train)
        modelo = sm.OLS(y_train, X_train).fit()
        b0, b1 = float(modelo.params[0]), float(modelo.params[1])
        r2 = float(modelo.rsquared)
        rmse_treino = float(np.sqrt(np.mean(modelo.resid ** 2)))
        dw = float(durbin_watson(modelo.resid))
        engine = "statsmodels.api.OLS"
    else:
        n = len(t_train)
        t_mean, y_mean = float(np.mean(t_train)), float(np.mean(y_train))
        sxx = float(np.sum((t_train - t_mean) ** 2))
        sxy = float(np.sum((t_train - t_mean) * (y_train - y_mean)))
        b1 = sxy / sxx if sxx > 0 else 0.0
        b0 = y_mean - b1 * t_mean
        y_hat_tr = b0 + b1 * t_train
        resid = y_train - y_hat_tr
        ss_res = float(np.sum(resid ** 2))
        ss_tot = float(np.sum((y_train - y_mean) ** 2))
        r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
        rmse_treino = float(np.sqrt(ss_res / max(n, 1)))
        dw = float(np.sum(np.diff(resid) ** 2) / ss_res) if ss_res > 0 else 2.0
        engine = "numpy_ols_equivalente (instale statsmodels via analysis/requirements.txt)"

    # Avaliação temporal nos anos finais reservados (Seção 5.6.4)
    y_pred_val = b0 + b1 * t_val
    rmse_validacao = float(np.sqrt(np.mean((y_val - y_pred_val) ** 2)))
    mae_validacao = float(np.mean(np.abs(y_val - y_pred_val)))

    # Referência simples: repetir a última área do treino
    rmse_persistencia = float(np.sqrt(np.mean((y_val - y_train[-1]) ** 2)))

    # Projeção horizonte curto de 5 anos a partir do último ano observado
    ultimo_ano = int(t_all[-1])
    ano_proj = ultimo_ano + 5
    b1_total = float(np.polyfit(t_all, y_all, 1)[0])
    acrescimo_5a = max(0.0, 5 * b1_total)
    proj_5a = float(y_all[-1]) + acrescimo_5a

    return {
        "motor_estatistico": engine,
        "periodo_treino": [int(t_train[0]), int(t_train[-1])],
        "periodo_avaliacao_temporal": [int(t_val[0]), int(t_val[-1])],
        "coeficiente_b0": round(b0, 4),
        "coeficiente_b1_ha_ano": round(b1, 4),
        "r2_referencia": round(r2, 4),
        "nota_r2": "R² isolado não é utilizado como comprovação de capacidade preditiva (Seção 5.6.4).",
        "rmse_treino_ha": round(rmse_treino, 2),
        "rmse_validacao_temporal_ha": round(rmse_validacao, 2),
        "mae_validacao_temporal_ha": round(mae_validacao, 2),
        "rmse_persistencia_ha": round(rmse_persistencia, 2),
        "reta_melhor_que_persistencia": rmse_validacao < rmse_persistencia,
        "durbin_watson_residuos": round(dw, 3),
        "ultimo_ano_observado": ultimo_ano,
        "area_construida_ultimo_ano_ha": round(float(y_all[-1]), 2),
        "coeficiente_b1_serie_inteira_ha_ano": round(b1_total, 4),
        "acrescimo_projetado_5a_ha": round(acrescimo_5a, 2),
        "ano_projecao_tendencia": ano_proj,
        "area_projetada_5a_ha": round(proj_5a, 2),
        "intervalo_previsao_95": "N/A: resíduos autocorrelacionados (Durbin-Watson baixo) tornariam o intervalo enganoso.",
    }


# -----------------------------------------------------------------------------
# 3. EXECUÇÃO DO PROTOCOLO COMPLETO (HAND 9x + C(x) + 27 COMBINAÇÕES)
# -----------------------------------------------------------------------------
def executar_modelagem_completa():
    agora_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Carrega áreas oficiais dos 3 compartimentos a partir do dado oficial processado
    est_path = os.path.join(PROCESSED_DIR, "estatisticas_oficiais_mindu.json")
    with open(est_path, "r", encoding="utf-8") as f:
        est = json.load(f)

    setores_meta = {}
    for c in est["compartimentos"]:
        setores_meta[c["codigo"]] = {
            "codigo": c["codigo"],
            "nome": c["curso"],
            "area_total_ha": round(float(c["area_km2"]) * 100.0, 2),
            "setores_risco_sgb_contexto": int(c["setores_risco_cprm"]),
            "pessoas_risco_sgb_contexto": int(c["pessoas_risco_cprm"]),
            "domicilios_inundacao_contexto": int(c["domicilios_inundacao"]),
        }

    # 3.1 e 3.2 HAND da ANA (principal), nove configurações calculadas e consistência C(x)
    with open(os.path.join(PRODUCTS_DIR, "hand_anadem.json"), "r", encoding="utf-8") as f:
        hand = json.load(f)
    configuracoes_hand = hand["configuracoes_hand"]
    consistencia_por_setor = hand["consistencia_espacial_C"]

    # 3.3 Área urbanizada medida no MapBiomas, 2000-2024, e regressão OLS (analysis/16_area_urbanizada_mapbiomas.py)
    with open(os.path.join(PRODUCTS_DIR, "area_urbanizada_mapbiomas.json"), "r", encoding="utf-8") as f:
        urbana = json.load(f)
    regressoes = urbana["regressoes"]
    for cod, reg in regressoes.items():
        # Compatibilidade com o limite físico: o acréscimo precisa caber na área livre do setor (Seção 5.6.4)
        reg["compativel_limite_setor"] = (
            reg["acrescimo_projetado_5a_ha"] <= urbana["alocacao_cenarios"][cod]["area_livre_elegivel_ha"])

    # 3.4 Três cenários exploratórios de ocupação (Seção 5.6.4)
    # 1) Referência (2024)
    # 2) Tendência 5 anos (2029) — acréscimo alocado nas células livres mais próximas da mancha urbana
    # 3) Contenção exploratória (2029) — direciona o acréscimo para FORA da máscara HAND de referência
    cenarios = [
        {
            "codigo": "CEN-REF",
            "nome": "Referência (Ocupação Recente)",
            "descricao": "Área urbanizada medida pelo MapBiomas em 2024.",
            "regra_alocacao": "Distribuição observada/base sem expansão adicional.",
        },
        {
            "codigo": "CEN-TEND-5A",
            "nome": "Tendência (Horizonte 5 anos)",
            "descricao": "Soma à área de 2024 o acréscimo de 5 anos da regressão OLS A(t), respeitando limites físicos.",
            "regra_alocacao": "Expansão adjacente à mancha construída existente (semente=42), preservando corpos d'água.",
        },
        {
            "codigo": "CEN-CONT-5A",
            "nome": "Contenção Exploratória (Fora do HAND Ref.)",
            "descricao": "Direciona o mesmo acréscimo de 5 anos para células elegíveis fora da máscara HAND de referência (CFG-05-L2-H2).",
            "regra_alocacao": "Máscara HAND de referência fixada antes dos cruzamentos (semente=42); saldo não alocado reportado.",
        },
    ]

    # 3.5 Matriz completa de até 27 combinações (9 HAND x 3 Cenários) e Estabilidade de Prioridades (5.7.1)
    matriz_27 = []
    posicoes_abs = {c: [] for c in setores_meta}
    posicoes_rel = {c: [] for c in setores_meta}

    for cfg in configuracoes_hand:
        if not cfg["admissivel"]:
            continue
        for cen in cenarios:
            resultados_setor = {}
            for cod in setores_meta:
                resultados_setor[cod] = dict(urbana["exposicao_por_combinacao"][cfg["codigo"]][cen["codigo"]][cod])

            # Ordenação separada preservando empates (Seção 5.7.1)
            def ranquear(chave: str) -> dict:
                ranks = {}
                for c in setores_meta:
                    v = resultados_setor[c][chave]
                    # Posição = 1 + quantidade de setores estritamente maiores (preserva empates!)
                    ranks[c] = 1 + sum(1 for o in setores_meta if resultados_setor[o][chave] > v)
                return ranks

            rank_abs = ranquear("area_construida_suscetivel_ha")
            rank_rel = ranquear("exposicao_relativa_pct")

            for cod in setores_meta:
                resultados_setor[cod]["posicao_magnitude_absoluta"] = rank_abs[cod]
                resultados_setor[cod]["posicao_exposicao_relativa"] = rank_rel[cod]
                posicoes_abs[cod].append(rank_abs[cod])
                posicoes_rel[cod].append(rank_rel[cod])

            matriz_27.append({
                "id_combinacao": f"{cfg['codigo']}__{cen['codigo']}",
                "config_hand": cfg["codigo"],
                "cenario_ocupacao": cen["codigo"],
                "setores": resultados_setor,
            })

    total_comb = len(matriz_27)
    estabilidade_prioridades = {}
    for cod, meta in setores_meta.items():
        p_abs = posicoes_abs[cod]
        p_rel = posicoes_rel[cod]
        prop_1_abs = round((sum(1 for p in p_abs if p == 1) / total_comb) * 100.0, 1) if total_comb else 0.0
        prop_1_rel = round((sum(1 for p in p_rel if p == 1) / total_comb) * 100.0, 1) if total_comb else 0.0

        estabilidade_prioridades[cod] = {
            "setor": meta["nome"],
            "magnitude_absoluta_ha": {
                "intervalo_posicoes": [min(p_abs), max(p_abs)],
                "proporcao_em_1_lugar_pct": prop_1_abs,
                "classificacao": "Prioridade Persistente" if all(p == 1 for p in p_abs) else "Variável conforme combinação",
            },
            "exposicao_relativa_pct": {
                "intervalo_posicoes": [min(p_rel), max(p_rel)],
                "proporcao_em_1_lugar_pct": prop_1_rel,
                "classificacao": "Prioridade Persistente" if all(p == 1 for p in p_rel) else "Variável conforme combinação",
            },
        }

    # A mesma ordenação com o HAND principal (ANA) e a área urbanizada medida em 2024
    prioridades_ana = []
    for item in urbana["hand_ana_x_area_urbanizada"]:
        if item["ano"] != 2024:
            continue
        ordem = {chave: sorted(item["setores"], key=lambda c: -item["setores"][c][campo])
                 for chave, campo in (("ordem_magnitude_absoluta", "area_construida_suscetivel_ha"),
                                      ("ordem_exposicao_relativa", "exposicao_relativa_pct"))}
        prioridades_ana.append({"corte_altura_hand_m": item["corte_altura_hand_m"], **ordem})

    # Inventário de eventos e resumo de avaliação (Seção 5.6.2)
    inv_eventos = montar_inventario_eventos(hand["hand_principal"]["rua_leonidas"])
    avaliacao_evidencias = {
        "natureza": "Ocorrências publicadas",
        "total_ocorrencias": len(inv_eventos["eventos"]),
        "ocorrencias_localizadas": sum(1 for e in inv_eventos["eventos"] if e["localizada"]),
        "proporcao_na_area_indicada_pct": "N/A",
        "metricas_poligonais": calcular_metricas_evidencia_poligonal(0.0, 0.0, 0.0),
        "limitacao_declarada": (
            "Uma única rua localizada não permite medir acerto. CSI, omissão e excedente ficam 'N/A' até haver "
            "ocorrências com coordenadas ou polígonos observados (Seção 5.6.2)."
        ),
    }

    projecao = "Medida em 2024 e projetada para 2029"
    saida = {
        "versao_protocolo": "3.0.0",
        "data_geracao_utc": agora_iso,
        "natureza_dados": "Mista: ver natureza_por_parte",
        "natureza_por_parte": {
            "hand_principal": hand["hand_principal"]["natureza_dados"],
            "configuracoes_hand": hand["natureza_dados"],
            "consistencia_espacial_C": hand["natureza_dados"],
            "area_urbanizada": urbana["natureza_dados"],
            "regressoes_ols_area_construida": "Ajustada sobre área medida no MapBiomas",
            "cenarios_exploratorios": projecao,
            "estabilidade_prioridades": projecao,
            "matriz_27_combinacoes": projecao,
            "avaliacao_evidencias_independentes": "Ocorrências publicadas",
        },
        "aviso_transparencia": (
            "O HAND da ANA é o principal e o calculado pelo SIGWEB mede a sensibilidade. A área urbanizada vem do MapBiomas "
            "(2000 a 2024). Os cenários de tendência e contenção (2029) são projeções, não medições. Decisão dos autores "
            "em 2026-12-26, aguardando o orientador."
        ),
        "interpretacao_hand": hand["interpretacao_hand"],
        "setores_referencia": setores_meta,
        "hand_principal": hand["hand_principal"],
        "configuracoes_hand": configuracoes_hand,
        "consistencia_espacial_C": consistencia_por_setor,
        "area_urbanizada": {k: urbana[k] for k in (
            "natureza_dados", "fonte", "limites", "anos", "area_urbanizada_ha", "hand_ana_x_area_urbanizada",
            "alocacao_cenarios")},
        "regressoes_ols_area_construida": regressoes,
        "cenarios_exploratorios": cenarios,
        "total_combinacoes_matriz": total_comb,
        "estabilidade_prioridades": estabilidade_prioridades,
        "prioridades_hand_ana_2024": {
            "ordens": prioridades_ana,
            "nota": "A estabilidade acima considera só as nove configurações calculadas. Quando a ordem do HAND da ANA for "
                    "diferente, a prioridade não deve ser tratada como persistente.",
        },
        "matriz_27_combinacoes": matriz_27,
        "avaliacao_evidencias_independentes": avaliacao_evidencias,
    }

    for dest_dir in (PRODUCTS_DIR, PUBLIC_DATA_DIR):
        with open(os.path.join(dest_dir, "modelagem_hand_e_prioridades.json"), "w", encoding="utf-8") as f:
            json.dump(saida, f, ensure_ascii=False, indent=2)
        with open(os.path.join(dest_dir, "inventario_eventos_inundacao.json"), "w", encoding="utf-8") as f:
            json.dump(inv_eventos, f, ensure_ascii=False, indent=2)

    print(f"Modelagem HAND ({len(configuracoes_hand)} configs) + OLS + Matriz {total_comb} combinações gerada com sucesso!")
    for cod, est_p in estabilidade_prioridades.items():
        print(
            f"  - {est_p['setor']}: Abs={est_p['magnitude_absoluta_ha']['classificacao']} "
            f"(1º em {est_p['magnitude_absoluta_ha']['proporcao_em_1_lugar_pct']}%) | "
            f"Rel={est_p['exposicao_relativa_pct']['classificacao']} "
            f"(1º em {est_p['exposicao_relativa_pct']['proporcao_em_1_lugar_pct']}%)"
        )


if __name__ == "__main__":
    executar_modelagem_completa()
