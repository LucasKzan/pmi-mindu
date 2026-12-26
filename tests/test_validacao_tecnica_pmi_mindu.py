#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_validacao_tecnica_pmi_mindu.py
===============================================================================
Suíte automatizada de testes técnicos do PMI-Mindu (Seção 5.7.2 e 5.8).

Tolerâncias numéricas fixadas antes dos testes (conforme Seção 5.7.2):
  - TOLERANCIA_AREA_KM2   = 0.05 km² (arredondamento a 2 casas decimais)
  - TOLERANCIA_AREA_HA    = 0.50 ha
  - TOLERANCIA_PERCENTUAL = 0.05 %
"""

import json
import os
import sys
import unittest

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
PRODUCTS_DIR = os.path.join(BASE_DIR, "data", "products")
PUBLIC_DATA_DIR = os.path.join(BASE_DIR, "frontend", "sigweb-dashboard", "public", "data")

sys.path.insert(0, os.path.join(BASE_DIR, "analysis"))
sys.path.insert(0, os.path.join(BASE_DIR, "backend", "api"))

TOLERANCIA_AREA_KM2 = 0.05
TOLERANCIA_PERCENTUAL = 0.05


def _ler_json(caminho: str):
    with open(caminho, "r", encoding="utf-8") as f:
        return json.load(f)


class TestValidacaoTecnicaPMIMindu(unittest.TestCase):
    def test_01_tres_areas_armazenamento_e_catalogo_iso(self):
        """Seção 5.3: 3 áreas de armazenamento + Catálogo ISO 19115-1 nos 6 grupos + Linhagem."""
        self.assertTrue(os.path.isdir(os.path.join(BASE_DIR, "data", "raw")))
        self.assertTrue(os.path.isdir(PROCESSED_DIR))
        self.assertTrue(os.path.isdir(PRODUCTS_DIR))

        cat_prod = _ler_json(os.path.join(PRODUCTS_DIR, "catalogo_metadados_iso19115.json"))
        cat_pub = _ler_json(os.path.join(PUBLIC_DATA_DIR, "catalogo_metadados_iso19115.json"))

        self.assertEqual(len(cat_prod["grupos"]), 6)
        self.assertEqual(len(cat_prod["conjuntos"]), len(cat_pub["conjuntos"]))
        for c in cat_prod["conjuntos"]:
            for campo in ("id", "grupo", "titulo", "natureza", "orgao_produtor", "src", "unidade_contagem", "qualidade_iso19157"):
                self.assertIn(campo, c, f"Campo ISO obrigatório ausente em {c.get('id')}: {campo}")

        lin = _ler_json(os.path.join(PRODUCTS_DIR, "tabela_linhagem.json"))
        self.assertGreaterEqual(len(lin["registros"]), 6)

    def test_02_correspondencia_base_analitica_e_publicada(self):
        """Seção 5.7.2: contagem de feições, identificadores e áreas entre base analítica e SIGWEB."""
        est_proc = _ler_json(os.path.join(PROCESSED_DIR, "estatisticas_oficiais_mindu.json"))
        est_pub = _ler_json(os.path.join(PUBLIC_DATA_DIR, "estatisticas_oficiais_mindu.json"))

        self.assertAlmostEqual(est_proc["area_bacia_km2"], est_pub["area_bacia_km2"], delta=TOLERANCIA_AREA_KM2)
        self.assertAlmostEqual(est_proc["area_bacia_km2"], 64.85, delta=TOLERANCIA_AREA_KM2)
        self.assertEqual(est_proc["total_setores_risco_cprm"], 79)
        self.assertEqual(est_proc["total_domicilios_afetados_inundacao"], 15372)  # espécies 1 e 2 do CNEFE 2022

        # Soma das áreas dos 3 compartimentos deve corresponder à área total da bacia dentro da tolerância
        soma_cursos = sum(c["area_km2"] for c in est_pub["compartimentos"])
        self.assertAlmostEqual(soma_cursos, est_pub["area_bacia_km2"], delta=TOLERANCIA_AREA_KM2)

        # Contagem de feições GeoJSON idêntica entre data/products e public/data
        for fname, esperado in [
            ("areas_risco_cprm.geojson", 79),
            ("bacia_mindu_oficial.geojson", 1),
            ("cursos_mindu.geojson", 3),
            ("bairros_ibge2022_mindu.geojson", 21),
        ]:
            f_prod = _ler_json(os.path.join(PRODUCTS_DIR, fname))
            f_pub = _ler_json(os.path.join(PUBLIC_DATA_DIR, fname))
            self.assertEqual(len(f_prod["features"]), esperado)
            self.assertEqual(len(f_pub["features"]), esperado)

    def test_03_auditoria_iso19157_geometrias_validas(self):
        """Seção 5.4: relatório de auditoria verifica SRC, geometrias inválidas e duplicidades."""
        aud = _ler_json(os.path.join(PRODUCTS_DIR, "relatorio_auditoria_camadas.json"))
        self.assertEqual(aud["resumo"]["ausentes"], 0)
        for nome, det in aud["detalhes"].items():
            self.assertEqual(det["geometrias_invalidas"], 0, f"Geometrias inválidas em {nome}")
            self.assertEqual(det["geometrias_vazias"], 0, f"Geometrias vazias em {nome}")

    def test_04_servicos_wms_verificados_getcapabilities(self):
        """Seção 5.4: consulta GetCapabilities registrada com status explícito e uso apenas visual."""
        wms = _ler_json(os.path.join(PRODUCTS_DIR, "servicos_wms_verificados.json"))
        self.assertGreaterEqual(len(wms["provedores"]), 3)
        for p in wms["provedores"]:
            self.assertIn(p["status"], ("ONLINE", "INDISPONIVEL"))
            self.assertIn("Visualização", p["uso_metodologico"])

    def test_05_modelagem_hand_9_configs_consistencia_e_27_combinacoes(self):
        """Seções 5.6 e 5.7.1: 9 configs HAND, C(x), OLS A(t), 3 cenários e matriz 27 combinações."""
        mod = _ler_json(os.path.join(PRODUCTS_DIR, "modelagem_hand_e_prioridades.json"))
        self.assertEqual(len(mod["configuracoes_hand"]), 9)
        self.assertEqual(len(mod["cenarios_exploratorios"]), 3)
        self.assertEqual(mod["total_combinacoes_matriz"], 27)
        self.assertEqual(len(mod["matriz_27_combinacoes"]), 27)

        # Nada simulado: HAND e área urbanizada são medidos; os cenários de 2029 são declarados como projeção
        partes = mod["natureza_por_parte"]
        for parte, natureza in partes.items():
            self.assertNotIn("simulad", natureza.lower(), parte)
        for parte in ("cenarios_exploratorios", "estabilidade_prioridades", "matriz_27_combinacoes"):
            self.assertIn("projetada", partes[parte], parte)

        # Área urbanizada: 25 anos, nunca maior que o setor; a exposição cresce com o corte e nunca passa do total
        urbana = mod["area_urbanizada"]
        self.assertEqual(urbana["anos"], list(range(2000, 2025)))
        for cod, serie in urbana["area_urbanizada_ha"].items():
            self.assertEqual(len(serie), 25)
            self.assertLess(max(serie), mod["setores_referencia"][cod]["area_total_ha"])
            em_2024 = [i["setores"][cod] for i in urbana["hand_ana_x_area_urbanizada"] if i["ano"] == 2024]
            dentro = [e["area_construida_suscetivel_ha"] for e in em_2024]
            self.assertEqual(dentro, sorted(dentro))
            self.assertLess(dentro[-1], em_2024[-1]["area_construida_total_ha"])
        de_1985 = _ler_json(os.path.join(PRODUCTS_DIR, "area_urbanizada_mapbiomas.json"))["area_urbanizada_1985_ha"]
        for cod, serie in urbana["area_urbanizada_ha"].items():
            self.assertLess(de_1985[cod], serie[0])
        # A contenção não ocupa a área suscetível de referência
        por_id = {m["id_combinacao"]: m["setores"] for m in mod["matriz_27_combinacoes"]}
        for cod, setor in por_id["CFG-05-L2-H2__CEN-CONT-5A"].items():
            self.assertEqual(setor["area_construida_suscetivel_ha"],
                             por_id["CFG-05-L2-H2__CEN-REF"][cod]["area_construida_suscetivel_ha"])

        # HAND da ANA: valores medidos, e a soma dos setores fecha com a bacia
        cortes = {c["corte_altura_hand_m"]: c for c in mod["hand_principal"]["cortes"]}
        self.assertEqual({k: c["domicilios_total"] for k, c in cortes.items()}, {2.0: 6621, 4.0: 8367, 6.0: 9316})
        for c in cortes.values():
            soma_ha = sum(s["area_suscetivel_ha"] for s in c["areas_por_setor"].values())
            self.assertAlmostEqual(soma_ha, c["area_suscetivel_ha"], delta=0.02)
            soma_dom = sum(s["domicilios"] for s in c["domicilios_por_setor"].values())
            self.assertEqual(soma_dom, c["domicilios_total"])
        for s in mod["consistencia_espacial_C"].values():
            partes_ha = s["area_concordancia_plena_c1_ha"] + s["area_dependente_config_ha"] + s["area_em_nenhuma_config_ha"]
            self.assertAlmostEqual(partes_ha / s["area_total_ha"], 1.0, delta=0.01)

        # Nenhum evento inventado: toda ocorrência tem fonte pública e nenhuma taxa de acerto é declarada
        eventos = _ler_json(os.path.join(PRODUCTS_DIR, "inventario_eventos_inundacao.json"))["eventos"]
        self.assertTrue(eventos)
        for e in eventos:
            self.assertTrue(e["endereco_fonte"].startswith("https://"), e["id_evento"])
        self.assertEqual(mod["avaliacao_evidencias_independentes"]["proporcao_na_area_indicada_pct"], "N/A")

        # Verificar separação entre Magnitude Absoluta e Exposição Relativa
        for cod in ("alto_curso", "medio_curso", "baixo_curso"):
            ep = mod["estabilidade_prioridades"][cod]
            self.assertIn("magnitude_absoluta_ha", ep)
            self.assertIn("exposicao_relativa_pct", ep)
            self.assertIn(ep["magnitude_absoluta_ha"]["classificacao"], ("Prioridade Persistente", "Variável conforme combinação"))

        # Verificar métricas de evidência independente com denominador nulo -> 'N/A'
        from importlib import import_module
        m10 = import_module("10_modelagem_hand_ols_prioridades")
        res_nulo = m10.calcular_metricas_evidencia_poligonal(0.0, 0.0, 0.0)
        self.assertEqual(res_nulo["csi"], "N/A")
        self.assertEqual(res_nulo["proporcao_omissao"], "N/A")
        self.assertEqual(res_nulo["proporcao_indicacao_excedente"], "N/A")

        res_ok = m10.calcular_metricas_evidencia_poligonal(60.0, 20.0, 20.0)
        self.assertAlmostEqual(res_ok["csi"], 0.6, delta=0.001)
        self.assertAlmostEqual(res_ok["proporcao_omissao"], 0.25, delta=0.001)
        self.assertAlmostEqual(res_ok["proporcao_indicacao_excedente"], 0.25, delta=0.001)

    def test_06_backend_nao_aplica_superficie_uniforme_rio_negro(self):
        """Seção 5.6.4: nível alto do Rio Negro sem chuva NÃO ativa nenhum setor."""
        import main as api_main
        diag = api_main.calcular_diagnostico_prognostico(cota_rio_m=29.5, chuva_mm_h=0.0, chuva_24h_mm=0.0)
        self.assertIn("metadados_hidrometeorologicos_5_6_4", diag)
        self.assertEqual(diag["todos_setores_criticos"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
