# Aba "Propostas" (IVA por microbacia) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Mostrar na tela Modelos um mapa do IVA por microbacia, com sugestões de mitigação a verificar em campo.

**Architecture:** Um script em `analysis/` calcula tudo uma vez e grava um GeoJSON e um resumo JSON. O mapa (`mapa_oficial.html`) e um painel React só leem esses arquivos. Nada no backend.

**Tech Stack:** Python 3.12 (numpy, scipy não é necessário, geopandas, rasterio), Next 16, React 19, Leaflet.

**Spec:** `docs/superpowers/specs/2026-12-26-iva-propostas-design.md`

## Global Constraints

- V = fração dos pixels válidos com NDVI < 0,30; Sentinel-2 `S2B_20MRB_20250804_0_L2A` (B04, B08, SCL; 10 m). SCL inválido: 0, 1, 3, 8, 9, 10. O offset já vem aplicado: não subtrair.
- P = fração da área a até 100 m de `rede_drenagem.gpkg` (grade de 5 m).
- S = média de min(declividade% / 45, 1); Horn 3x3 em 30 m sobre `BHM_Hipsometria.shp` (`DN`), com borda de 600 m.
- IVA = (V + P + S) / 3. Classes: baixo < 1/3 ≤ intermediário < 2/3 ≤ elevado.
- Elegibilidade: área ≥ 0,01 km², ≥ 9 células de 30 m, cobertura de NDVI e relevo ≥ 80%.
- Limite: `data/products/bacia_mindu_oficial.geojson`. CRS de cálculo: 32720.
- A tela não mostra valores publicados no artigo; cita-o como fonte do método e diz que as sugestões não vêm dele.
- Selo "Resultado exploratório" na tela e no popup.
- Ramo `iva-propostas`. Commits **sem coautoria**. Sem push sem pedido.
- `data/raw/Adrielle_Dados` só existe no checkout principal: `C:\Users\CINDACTA IV\Desktop\SIGWEB\data\raw\Adrielle_Dados` (somente leitura).

## Review Focus

- Trocar de aba com o GeoJSON ainda baixando: só a camada da aba aberta aparece (Tarefa 2).
- Falha no download: o painel avisa e o mapa continua usável (Tarefas 2 e 3).
- Microbacia sem nota: cinza, popup diz "sem nota", sem sugestões (Tarefas 1 e 2).
- Microbacia sem componente alto: "sem sugestão específica" (Tarefas 1 e 2).
- Script sem os dados brutos: erro que diz qual pasta falta e como passar `--dados` (Tarefa 1).

---

### Task 1: Cálculo e produtos

**Files:**
- Create: `analysis/19_iva_mindu.py`, `tests/test_iva.py`
- Create (gerados): `data/products/iva_microbacias.geojson`, `data/products/iva_resumo.json`, `frontend/sigweb-dashboard/public/data/mapa/iva_microbacias.geojson`, `frontend/sigweb-dashboard/public/data/iva_resumo.json`
- Modify: `.gitignore` (acrescentar `data/raw/sentinel2/`)

**Interfaces:**
- Produces: `classificar(iva: float) -> str` (`"baixo" | "intermediário" | "elevado"`); `declividade(z: np.ndarray, res: float) -> np.ndarray` (%; borda NaN); `sugerir(t: pd.DataFrame) -> pd.DataFrame` (entra com colunas `V, P, S, elegivel`; acrescenta `v_alto, p_alto, s_alto: bool` e `sugestoes: list[str]`).
- Produces, propriedades do GeoJSON: `id:int, V, P, S, iva: float|null (3 casas), classe: str ("sem nota" se não elegível), classe_estavel: bool|null, v_alto, p_alto, s_alto: bool, sugestoes: list[str]`.
- Produces, `iva_resumo.json`: `natureza, gerado_em_utc, referencia_metodo, fontes: list, unidades: {total, com_nota}, iva: {minimo, maximo, media}, classes: {"baixo","intermediário","elevado"}, classe_estavel: int, sugestoes: list[{texto, unidades}], sensibilidade: list[{pesos, spearman, mudanca_pct}]`.

- [ ] **Step 1: Testes** (`tests/test_iva.py`, no padrão de `tests/test_modelos.py`: carrega o módulo por `importlib`, `skipIf` sem as bibliotecas; a classe de produtos só usa `json`)

```python
ARBORIZAR = "arborização, jardins e telhados verdes, piso permeável"
MARGEM = "recuperação de margem ou área degradada"
EROSAO = "plantio para conter erosão"

def test_classes_nos_cortes(self):
    self.assertEqual([m.classificar(x) for x in (0.0, 1/3, 2/3)], ["baixo", "intermediário", "elevado"])

def test_declividade_de_um_plano_de_10_por_cento(self):
    z = np.tile(np.arange(10) * 3.0, (10, 1))  # sobe 3 m a cada 30 m
    self.assertAlmostEqual(float(m.declividade(z, 30)[5, 5]), 10.0, places=6)

def test_sugestoes_pelo_terco_superior(self):
    t = pd.DataFrame({"V": [.9, .9, .1, .1], "P": [.9, .1, .1, .1], "S": [.1, .1, .9, .1], "elegivel": [True] * 4})
    r = m.sugerir(t)
    self.assertEqual(r.sugestoes[0], [ARBORIZAR, MARGEM])
    self.assertEqual(r.sugestoes[3], [])

def test_sem_nota_nao_recebe_sugestao(self):
    t = pd.DataFrame({"V": [.9, .1, .1], "P": [.9, .1, .1], "S": [.9, .1, .1], "elegivel": [False, True, True]})
    self.assertEqual(m.sugerir(t).sugestoes[0], [])

# produtos (roda no CI)
def test_site_usa_a_mesma_versao_e_fecha(self):
    # data/products == public/data para os dois arquivos
    self.assertEqual(r["natureza"], "Resultado exploratório")
    self.assertEqual(r["unidades"], {"total": 161, "com_nota": 93})
    self.assertEqual(sum(r["classes"].values()), 93)
    self.assertEqual(len(g["features"]), 161)
    for p in (f["properties"] for f in g["features"]):
        if p["iva"] is None:
            self.assertEqual((p["classe"], p["sugestoes"]), ("sem nota", []))
        else:
            self.assertTrue(0 <= p["iva"] <= 1)
            self.assertAlmostEqual(p["iva"], (p["V"] + p["P"] + p["S"]) / 3, delta=0.002)
```

- [ ] **Step 2:** `python -m unittest tests.test_iva -v` com o ambiente de `analysis/requirements-modelos.txt`. Esperado: FALHA (arquivo não existe).
- [ ] **Step 3: Implementar `analysis/19_iva_mindu.py`**
  - `main()` com `--dados` (padrão `data/raw/Adrielle_Dados`); pasta ausente → `SystemExit` citando o caminho e `--dados`.
  - "Alto" = valor `>` quantil 2/3 entre elegíveis. Ordem das sugestões: ARBORIZAR (v_alto), MARGEM (v_alto e p_alto), EROSAO (s_alto).
  - Recorte Sentinel-2 por `/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/20/M/RB/2025/8/S2B_20MRB_20250804_0_L2A/`; guardar em `data/raw/sentinel2/recorte.npz` e reusar sem rede.
  - Unidade de cada célula: amostrar `BHM_microbacias.tif` (SIRGAS 2000, nodata 65535) no centro da célula. Área = células de 5 m × 25e-6 km².
  - Polígonos: `rasterio.features.shapes`, recorte pelo limite, `simplify(5)` em 32720, saída em 4326 com `COORDINATE_PRECISION=6`. Cópias para o site como em `analysis/18_agrupamentos.py`.
  - Sensibilidade: pesos (50,25,25), (25,50,25), (25,25,50), (50,50,0). `classe_estavel` = mesma classe nos quatro.
- [ ] **Step 4:** `python analysis/19_iva_mindu.py --dados "C:\Users\CINDACTA IV\Desktop\SIGWEB\data\raw\Adrielle_Dados"`. Esperado, igual ao ensaio: 161 unidades, 93 com nota, IVA 0,203 a 0,532, classes 17/76/0. Se divergir, parar e explicar antes de seguir.
- [ ] **Step 5:** `python -m unittest tests.test_iva -v` e `ruff check tests`. Esperado: passa.
- [ ] **Step 6: Commit** `Calcula o IVA por microbacia com os dados do SIGWEB`

### Task 2: Camada no mapa

**Files:**
- Modify: `frontend/sigweb-dashboard/public/mapa_oficial.html` (`mostrarModelo`, legenda)

**Interfaces:**
- Consumes: `/data/mapa/iva_microbacias.geojson` (propriedades da Tarefa 1).
- Produces: a mensagem `{ type: 'MODELO', tema: 'exposicao' | 'iva' | null }`.

- [ ] **Step 1:** Em `mostrarModelo(tema)`, escolher arquivo, estilo e popup por tema (um cache por tema). Depois do `await`, sair se `estado.modelo !== tema`; manter a proteção contra camada duplicada.
- [ ] **Step 2:** Cores pelo valor do IVA (escolha deste plano: com as classes do método o mapa teria só duas cores): até 0,30 `#f3eef7`; até 0,40 `#cdb9de`; até 0,45 `#9f7dbd`; acima `#6f4796`; sem nota `#c4c8c0`. Legenda por tema, sem misturar as duas.
- [ ] **Step 3:** Popup: "Microbacia {id}"; IVA e classe; V como "Pouca vegetação", P como "Perto do igarapé (até 100 m)", S como "Declividade relativa"; "Classe muda conforme os pesos" quando `classe_estavel === false`; lista "Verificar em campo" ou "Sem sugestão específica"; sem nota: só "Sem nota: área ou dados insuficientes"; rodapé "Resultado exploratório".
- [ ] **Step 4:** `npm run lint` e `npm run build`. Esperado: sem erros. (A verificação no navegador é da Tarefa 3.)
- [ ] **Step 5: Commit** `Mostra o IVA por microbacia no mapa`

### Task 3: Aba Propostas

**Files:**
- Create: `frontend/sigweb-dashboard/src/app/componentes/paineis/Propostas.js`, `frontend/sigweb-dashboard/src/app/lib/telas.test.mjs`
- Modify: `src/app/lib/telas.js`, `src/app/hooks/useTelaNaUrl.js`, `src/app/page.js`, `src/app/componentes/GuiaRapido.js` (todos sob `frontend/sigweb-dashboard/`)

**Interfaces:**
- Consumes: `/data/iva_resumo.json` (Tarefa 1); `{ type: 'MODELO', tema: 'iva' }` (Tarefa 2).
- Produces: tela `PROPOSTAS`, endereço `?tela=propostas`.

- [ ] **Step 1: Teste** (`telas.test.mjs`, como `filtros.test.mjs`)

```js
test('Propostas é aba de Modelos', () => {
  assert.equal(grupoDaTela('PROPOSTAS'), 'MODELOS');
  assert.deepEqual(abasDaTela('MODELOS'), [['MODELOS', 'Exposição'], ['PROPOSTAS', 'Propostas']]);
  assert.ok(AO_LADO_DO_MAPA.has('PROPOSTAS'));
});
```

- [ ] **Step 2:** `npm test`. Esperado: FALHA.
- [ ] **Step 3:** `telas.js` (ABAS.MODELOS, `TITULOS.PROPOSTAS = 'Modelos'`, AO_LADO_DO_MAPA), `useTelaNaUrl.js` (`PROPOSTAS: 'propostas'`), `page.js` (renderizar `<Propostas />`; o efeito do modelo envia `'exposicao'` ou `'iva'` conforme a tela), Guia (uma frase sobre a aba).
- [ ] **Step 4: `Propostas.js`**, mesma estrutura de `Modelos.js` (carregando e erro): selo; quantas das 161 têm nota; tabela das três classes; unidades por sugestão; "Toque em uma microbacia no mapa"; aviso "As sugestões são hipóteses do projeto; não vêm do artigo"; `<details>` com método, sensibilidade, as duas diferenças para o artigo (Sentinel-2; MDE direto) e a citação "Amaral e Wachholz, Revista TCE/AM, v.1 n.2, 2026".
- [ ] **Step 5:** `npm test`, `npm run lint`, `npm run build`. Esperado: passa.
- [ ] **Step 6: Verificar no navegador** (`npm run dev`, computador e celular): abrir `?tela=propostas`; clicar numa microbacia com nota e numa cinza; alternar as abas várias vezes rápido (só uma camada e uma legenda); bloquear o GeoJSON e o resumo (aviso, mapa usável); fechar a tela (mapa volta ao normal).
- [ ] **Step 7:** Consultar `docs/checklist-seguranca.md`; rodar `python -m unittest discover -s tests`.
- [ ] **Step 8: Commit** `Adiciona a aba Propostas à tela Modelos`
