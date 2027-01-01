# Modelos exploratórios: exposição, deslizamento e IVA

**Natureza:** resultado exploratório. Apresentam-se três leituras analíticas da sub-bacia do Igarapé do Mindu, disponibilizadas na tela Modelos e para download na seção Dados. **Nenhuma delas caracteriza o risco individual de edificações nem constitui previsão hidrológica ou geotécnica.**

## Resumo
- **Exposição:** 15.372 de 189.431 domicílios da bacia (8,1%) estão na área de inundação do levantamento. Os setores expostos tendem a ficar juntos (Moran 0,306), mas nenhum setor é significativo sozinho depois da correção.
- **Deslizamento:** o índice relativo concorda com os setores de deslizamento do SGB (AUC 0,879; IC95% 0,859 a 0,896).
- **IVA:** 93 das 161 microbacias têm nota, de 0,203 a 0,532. 17 são da classe baixa, 76 da intermediária e nenhuma da elevada.

Os números deste documento vêm de `data/products/agrupamentos_resumo.json`, `modelos_exploratorios.json` e `iva_resumo.json`.

## 1. Exposição à inundação por setor do censo
### Método
1. Exposição é a divisão dos domicílios em área de inundação pelo total de domicílios do setor. Os dois vêm do CNEFE 2022, espécies 1 e 2, contados pela posição do ponto.
2. Setores com menos de 20 domicílios ficam sem porcentagem.
3. O índice de Moran global mede se setores vizinhos se parecem. São vizinhos os que se tocam (contiguidade Queen).
4. A concentração local compara os vizinhos de cada setor com 9.999 sorteios (semente 42), com correção para testes múltiplos: FDR (Benjamini-Hochberg), 5%.

### Fontes
- IBGE: CNEFE e malha de setores do Censo 2022.
- Levantamento dos pesquisadores: domicílios em área de inundação. Não é dado oficial.

### Resultados
| Parcela de domicílios expostos | Setores | Domicílios expostos |
|---|---|---|
| Nenhum | 540 | 0 |
| Até 10% | 104 | 1.091 |
| 10% a 30% | 90 | 4.716 |
| 30% a 60% | 59 | 6.259 |
| Mais de 60% | 25 | 3.299 |

São 875 setores, 818 deles analisados. Os outros 57 têm poucos domicílios e reúnem 7 dos 15.372 expostos.

- **Moran global:** 0,306 (p = 0,0001). Ao acaso, seria -0,0012.
- **Concentração local:** 59 setores teriam p de até 5% sem correção; com ela, nenhum. Por isso o mapa mostra a parcela exposta, e não focos.

### Limites
- Descreve o levantamento: se a área de inundação mudar, o resultado muda.
- Depende da posição do ponto de cada domicílio no CNEFE.
- Não há teste de sensibilidade para outra definição de vizinhança nem para outro mínimo de domicílios.

## 2. Suscetibilidade relativa a deslizamento
### Método
O índice é a média, com pesos iguais, de quatro fatores em células de 30 m:

| Fator | Medida |
|---|---|
| Declividade | método de Horn, janela 3 x 3 |
| Curvatura | laplaciano do relevo suavizado; valores maiores em terreno côncavo |
| Amplitude | diferença entre a maior e a menor altitude na janela 5 x 5 |
| Cobertura do solo | floresta 0; vegetação campestre, pastagem e mosaico de usos 0,5; área urbana e solo exposto 1 |

Os três primeiros entram como posição relativa na bacia, de 0 a 1. O índice é cortado em quintis: cada classe reúne cerca de um quinto da bacia. **"Muito alta" quer dizer alta em relação ao resto da bacia.**

### Fontes
- ANA: relevo ANADEM v1, 30 m.
- MapBiomas: cobertura do solo de 2025, 30 m.
- SGB: setores de risco de Manaus, usados só na conferência.
- IBGE: CNEFE 2022 (células com domicílio) e setores do Censo 2022, usados só na conferência.

### Resultados
Área em hectares:

| Trecho | Muito baixa | Baixa | Média | Alta | Muito alta | Parte na classe muito alta |
|---|---|---|---|---|---|---|
| Alto Curso | 203,3 | 245,3 | 254,1 | 326,9 | 484,3 | 32,0% |
| Médio Curso | 715,5 | 637,3 | 611,7 | 606,9 | 574,0 | 18,2% |
| Baixo Curso | 377,4 | 413,8 | 430,3 | 362,6 | 238,2 | 13,1% |
| Bacia | 1.296,2 | 1.296,4 | 1.296,1 | 1.296,4 | 1.296,5 | 20,0% |

Ficam sem classe 3,0 ha, por serem água.

### Conferência com o SGB
**Regra definida antes do cálculo:** um tema só é publicado se o limite inferior do IC95% da AUC ficar acima de 0,5.

A AUC expressa a probabilidade de uma célula pertencente a um setor do SGB apresentar índice superior ao de uma célula externa (sendo 0,5 o valor esperado ao acaso). O cálculo restringe-se a células com domicílios, e o intervalo de confiança deriva de 2.000 reamostragens por agrupamento (sorteio de setores inteiros do SGB e do censo, evitando a seleção de células isoladas).

| Medida | Valor |
|---|---|
| AUC | 0,879 |
| IC95% | 0,859 a 0,896 |
| Setores do SGB na conta | 60 |
| Células dentro e fora | 1.254 e 33.864 |

A bacia tem 61 setores do SGB com deslizamento. A diferença para os 60 da conta é de setores sem célula com domicílio.

**Isto mede concordância com o SGB, não acerto de previsão.** Não há registro datado de deslizamentos para testar previsão.

### Sensibilidade
Cada linha refaz o índice sem um dos fatores:

| Variante | Classe muito alta mantida | AUC |
|---|---|---|
| Sem declividade | 81,0% | 0,811 |
| Sem curvatura | 67,1% | 0,926 |
| Sem amplitude | 82,9% | 0,795 |
| Sem cobertura | 86,5% | 0,878 |

Sem a curvatura a AUC sobe. O índice publicado continua com os quatro fatores, porque nem os fatores nem os pesos foram ajustados ao resultado da conferência.

### Tema reprovado na mesma regra
O índice relativo de erosão, calculado no mesmo script, **não passou**: AUC 0,454; IC95% 0,382 a 0,622, com 28 setores do SGB. Não é exibido no site nem oferecido para download. O registro numérico está em `data/products/modelos_exploratorios.json`.

### Limites
- Tipo de solo, geologia, chuva, cortes de terreno e obras de contenção não entram.
- Uma célula de 30 m é maior que um lote.
- As classes comparam a bacia com ela mesma e não valem para comparar com outra bacia.

## 3. Índice de Vulnerabilidade Ambiental (IVA) por microbacia
### Método
Amaral e Wachholz, Revista TCE/AM, v.1 n.2, 2026. Só o método vem do artigo; os dados são os do projeto.

IVA = (V + P + S) / 3, com as três partes de 0 a 1:

| Parte | Medida |
|---|---|
| V, pouca vegetação | fração da área com NDVI abaixo de 0,30 |
| P, proximidade da drenagem | fração da área a até 100 m da rede de drenagem |
| S, declividade | média da declividade dividida por 45%, com teto de 1 |

Classes: baixo, até 1/3; intermediário, de 1/3 a 2/3; elevado, a partir de 2/3. Só recebe nota a microbacia com pelo menos 1 ha, 9 células de relevo e 80% de cobertura válida de relevo e de imagem.

Diferenças para o artigo: imagem Sentinel-2 no lugar da PlanetScope e relevo usado direto do modelo de elevação, sem curvas de nível.

### Fontes
- Copernicus Sentinel-2 L2A, 04/08/2025 (S2B_20MRB_20250804_0_L2A).
- Relevo do projeto (MDE ALOS PALSAR).
- Rede de drenagem e microbacias dos pesquisadores.

### Resultados
- Nota de 0,203 a 0,532, com média de 0,404.
- 17 microbacias na classe baixa, 76 na intermediária e 0 na elevada. 68 ficam sem nota.

O que verificar em campo, e em quantas microbacias (uma pode entrar em mais de uma linha):

| Sugestão | Microbacias |
|---|---|
| Arborização, jardins e telhados verdes, piso permeável | 31 |
| Recuperação de margem ou área degradada | 9 |
| Plantio para conter erosão | 31 |

As sugestões são **hipóteses do projeto**, não do artigo. Uma microbacia entra quando a parte correspondente está no terço mais alto da bacia. Elas aparecem só na tela, com essa explicação, e não vão no arquivo baixado.

### Sensibilidade
Pesos de V, P e S diferentes dos iguais:

| Pesos (%) | Microbacias que mudam de classe | Correlação de Spearman com o IVA |
|---|---|---|
| 50/25/25 | 10,75% | 0,9580 |
| 25/50/25 | 7,53% | 0,8507 |
| 25/25/50 | 26,88% | 0,9775 |
| 50/50/0 | 29,03% | 0,9777 |

41 das 93 microbacias ficam na mesma classe com todos os pesos testados.

### Limites
- Não houve conferência com o SGB: o IVA é um índice ambiental, não de deslizamento nem de inundação.
- NDVI baixo não é o mesmo que solo impermeável.
- A faixa de 100 m não delimita APP nem área de inundação.
- A imagem é de um único dia.

## 4. Downloads
Na tela Dados, grupo "Modelos (Resultado Exploratório)", em CSV, GeoJSON, Shapefile, GeoPackage e KML. Toda linha leva `natureza`, `fonte` e `gerado_em_utc` (data do cálculo).

| Base | Arquivo em `data/products/` | Linhas | Colunas próprias |
|---|---|---|---|
| Exposição | `agrupamentos_setores.geojson` | 875 setores | `CD_SETOR`, `NM_BAIRRO`, `domicilios`, `domicilios_expostos`, `exposicao_pct`, `classe` (concentração local), `p`, `q` (p corrigido) |
| Deslizamento | `suscetibilidade_deslizamento.geojson` | 5 classes | `classe` (1 a 5), `suscetibilidade`, `area_ha` |
| IVA | `iva_microbacias.geojson` | 161 microbacias | `microbacia`, `V`, `P`, `S`, `iva`, `classe`, `classe_estavel`, `v_alto`, `p_alto`, `s_alto` |

- Campo vazio quer dizer sem dado.
- O Shapefile corta nomes em 10 letras: `domicilios_expostos` vira `domicili_1`, `exposicao_pct` vira `exposicao_` e `suscetibilidade` vira `suscetibil`. Prefira o GeoPackage.
- A base de exposição respeita o filtro de bairro do mapa. As outras duas vêm inteiras.
- `area_ha` reparte a área oficial de cada trecho pela proporção de células. Medida no desenho, a área difere menos de 0,5%.

## 5. Procedimento de reprodução
Os dados brutos ficam fora do Git (`data/raw/README.md`). Em PowerShell, na raiz do projeto:

```powershell
python -m venv venv
venv\Scripts\python -m pip install -r analysis/requirements-modelos.txt
venv\Scripts\python analysis/15_hand_anadem.py --baixar
venv\Scripts\python analysis/17_suscetibilidade_encostas.py
venv\Scripts\python analysis/18_agrupamentos.py
venv\Scripts\python analysis/19_iva_mindu.py
venv\Scripts\python analysis/09_auditoria_iso19115_e_linhagem.py
```

- O 17 também gera o mapa e o resumo do site. Se o tema deixar de passar na regra, ele apaga esses arquivos e a base para download.
- O 19 baixa o recorte da imagem na primeira vez.
- O 09 vem por último, porque lê os resumos para montar o catálogo e a linhagem.

Para conferir:

```powershell
venv\Scripts\python -m unittest tests.test_modelos tests.test_iva
python -m unittest tests.test_downloads_modelos
```

## Referências
- AMARAL; WACHHOLZ. Método do IVA. **Revista TCE/AM**, v. 1, n. 2, 2026.
- As fontes do índice reprovado estão na seção 9 de [00_DISSERTACAO_DOCUMENTACAO_COMPLETA_SIGWEB.md](00_DISSERTACAO_DOCUMENTACAO_COMPLETA_SIGWEB.md).
- As referências do ANADEM estão em [08_HAND_ANADEM_ANTES_E_DEPOIS.md](08_HAND_ANADEM_ANTES_E_DEPOIS.md).
