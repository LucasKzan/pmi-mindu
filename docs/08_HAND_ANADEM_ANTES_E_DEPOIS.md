# HAND do Mindu com relevo real: antes e depois

**Situação:** em 26 dez. 2026 os autores decidiram usar o HAND da ANA como principal e manter o cálculo próprio, com os três limiares, como conferência. O painel e a API já usam os valores novos. **A decisão ainda aguarda o orientador.**

## Resumo
- Os valores antigos de HAND eram **simulados**: frações fixas multiplicadas pela área de cada setor.
- **Principal: HAND da ANA** (30 m, derivado do ANADEM). Até 4 m acima da drenagem, a área suscetível é de **1.540 ha (23,8% da bacia)**; o valor simulado era 1.213 ha (18,7%).
- **Conferência: cálculo próprio** sobre o mesmo relevo, com limiares de 5, 10 e 20 ha. Com 10 ha e 4 m, dá 2.047 ha (31,6%).
- Muda a leitura entre setores: no simulado, o Baixo Curso se destacava (25,5%). No HAND da ANA os três ficam quase iguais (Alto 24,1%, Médio 23,3%, Baixo 24,2%).
- Dos 15.372 domicílios do levantamento (espécies 1 e 2 do CNEFE/IBGE 2022), **8.367 (54,4%)** estão até 4 m acima da drenagem no HAND da ANA e 9.016 (58,7%) no cálculo próprio.
- **O limite principal:** o erro vertical do ANADEM medido pelo IBGE no Amazonas é de 4,50 m, da mesma ordem dos cortes. Os números servem para comparar áreas, não para dizer se uma casa específica alaga.

## HAND principal: ANA
| Corte | Alto | Médio | Baixo | Bacia | Domicílios: Alto / Médio / Baixo | Domicílios: total |
|---|---|---|---|---|---|---|
| 2 m | 246 ha (16,3%) | 468 ha (14,9%) | 275 ha (15,1%) | 989 ha (15,3%) | 2.529 / 3.371 / 721 | 6.621 (43,1%) |
| 4 m | 364 ha (24,1%) | 735 ha (23,3%) | 441 ha (24,2%) | 1.540 ha (23,8%) | 3.282 / 4.013 / 1.072 | 8.367 (54,4%) |
| 6 m | 468 ha (30,9%) | 975 ha (31,0%) | 590 ha (32,4%) | 2.033 ha (31,4%) | 3.745 / 4.341 / 1.230 | 9.316 (60,6%) |

**Como a ANA define a drenagem.** Não há um limiar único. Os registros irmãos (Guaíba e Rio Grande do Sul) descrevem o método TPS, com área de contribuição mínima, área máxima e posição no relevo, no programa TerraHidro 5 do INPE. Nos arquivos `tps.tif` e `d8ca.tif`, publicados junto com o HAND nacional, medimos no recorte do Mindu drenagem a partir de 100 células (9 ha) e sempre a partir de cerca de 1.000 células (90 ha). **Esses dois valores são medição nossa, não texto da ANA.**

**Valores negativos.** 0,55% das células da bacia ficam abaixo de zero (mínimo de -2,71 m) e contam como área baixa.

**Conferência com o SGB/CPRM.** Até 4 m, o HAND da ANA contém 81,5% da área dos 27 setores de risco com processo hídrico e só 7,6% da área dos 52 setores de deslizamento ou erosão. Na bacia inteira, a proporção é de 23,8%.

**Medida.** A fração das células de cada setor é multiplicada pela área oficial do setor.

## Cálculo próprio: antes e depois
A linha em negrito é a configuração de referência. "Antes" vem de `modelagem_hand_e_prioridades.json` e "depois" de `hand_anadem.json`. "Antes" é a versão até 26 dez. 2026, guardada no histórico do Git.

| Limiar | Corte | Alto: antes → depois | Médio: antes → depois | Baixo: antes → depois | Bacia: antes → depois |
|---|---|---|---|---|---|
| 5 ha | 2 m | 180 → 335 ha (11,9 → 22,1%) | 434 → 833 ha (13,8 → 26,4%) | 381 → 476 ha (20,9 → 26,1%) | 996 → 1.644 ha (15,4 → 25,4%) |
| 5 ha | 4 m | 250 → 467 ha (16,5 → 30,9%) | 603 → 1.159 ha (19,1 → 36,8%) | 530 → 689 ha (29,1 → 37,8%) | 1.383 → 2.316 ha (21,3 → 35,7%) |
| 5 ha | 6 m | 320 → 579 ha (21,2 → 38,2%) | 772 → 1.454 ha (24,5 → 46,2%) | 678 → 869 ha (37,2 → 47,7%) | 1.770 → 2.902 ha (27,3 → 44,8%) |
| 10 ha | 2 m | 158 → 292 ha (10,4 → 19,3%) | 381 → 734 ha (12,1 → 23,3%) | 335 → 420 ha (18,4 → 23,0%) | 873 → 1.445 ha (13,5 → 22,3%) |
| **10 ha** | **4 m** | **220 → 410 ha (14,5 → 27,1%)** | **529 → 1.028 ha (16,8 → 32,6%)** | **465 → 609 ha (25,5 → 33,4%)** | **1.213 → 2.047 ha (18,7 → 31,6%)** |
| 10 ha | 6 m | 281 → 512 ha (18,6 → 33,8%) | 677 → 1.296 ha (21,5 → 41,2%) | 595 → 779 ha (32,6 → 42,7%) | 1.553 → 2.587 ha (23,9 → 39,9%) |
| 20 ha | 2 m | 138 → 251 ha (9,1 → 16,6%) | 331 → 633 ha (10,5 → 20,1%) | 291 → 376 ha (16,0 → 20,6%) | 760 → 1.260 ha (11,7 → 19,4%) |
| 20 ha | 4 m | 191 → 362 ha (12,6 → 23,9%) | 460 → 887 ha (14,6 → 28,2%) | 404 → 546 ha (22,2 → 30,0%) | 1.055 → 1.796 ha (16,3 → 27,7%) |
| 20 ha | 6 m | 244 → 463 ha (16,1 → 30,6%) | 589 → 1.130 ha (18,7 → 35,9%) | 517 → 706 ha (28,4 → 38,7%) | 1.351 → 2.299 ha (20,8 → 35,5%) |

## Domicílios dentro de cada corte
São os domicílios do levantamento dos pesquisadores (espécies 1 e 2 do CNEFE), contados um a um pelo HAND da célula em que caem. A porcentagem é sobre os pontos do próprio setor (Alto 6.831, Médio 6.833, Baixo 1.708), **não sobre todos os domicílios da bacia**.

| Limiar | Corte | Alto | Médio | Baixo | Total |
|---|---|---|---|---|---|
| 5 ha | 2 m | 3.046 (44,6%) | 3.900 (57,1%) | 1.155 (67,6%) | 8.101 (52,7%) |
| 5 ha | 4 m | 3.638 (53,3%) | 4.349 (63,6%) | 1.317 (77,1%) | 9.304 (60,5%) |
| 5 ha | 6 m | 4.003 (58,6%) | 4.712 (69,0%) | 1.430 (83,7%) | 10.145 (66,0%) |
| 10 ha | 2 m | 2.868 (42,0%) | 3.797 (55,6%) | 1.155 (67,6%) | 7.820 (50,9%) |
| **10 ha** | **4 m** | **3.448 (50,5%)** | **4.260 (62,3%)** | **1.308 (76,6%)** | **9.016 (58,7%)** |
| 10 ha | 6 m | 3.795 (55,6%) | 4.518 (66,1%) | 1.428 (83,6%) | 9.741 (63,4%) |
| 20 ha | 2 m | 2.739 (40,1%) | 3.631 (53,1%) | 943 (55,2%) | 7.313 (47,6%) |
| 20 ha | 4 m | 3.175 (46,5%) | 4.074 (59,6%) | 989 (57,9%) | 8.238 (53,6%) |
| 20 ha | 6 m | 3.461 (50,7%) | 4.416 (64,6%) | 1.083 (63,4%) | 8.960 (58,3%) |

Um em cada quatro domicílios está a mais de 14,6 m acima da drenagem calculada. A mediana é de 3,9 m no Alto Curso, 1,3 m no Médio e 0,3 m no Baixo. Os pontos altos podem ser alagamento por falha de drenagem urbana, que o HAND não enxerga, ou imprecisão do levantamento ou do relevo. Vale perguntar aos autores do levantamento como os pontos foram definidos.

## Método
1. **Relevo.** Recorte do ANADEM v1 (blocos 20M e 21M, porque a bacia cruza o meridiano 60° O) com 2 km de folga. As altitudes são as originais, sem reamostragem.
2. **Correção de depressões.** Preenchimento de Wang e Liu (2006), que cobre 9,8% da bacia.
3. **Direção e acúmulo de fluxo.** Oito direções (D8), com cada célula escoando para o vizinho mais baixo.
4. **Drenagem.** Células que recebem água de pelo menos 5, 10 ou 20 ha.
5. **HAND.** Altura de cada célula acima do ponto da drenagem para onde ela escoa (Rennó et al., 2008; Nobre et al., 2011), sobre o relevo corrigido.
6. **Medidas.** Uma célula pertence a um setor quando seu centro está dentro dele. A soma das células dá 6.485 ha, contra 6.484 ha oficiais.

Para refazer:

```powershell
pip install geopandas rasterio scipy pyflwdir==0.6.0
python analysis/15_hand_anadem.py --baixar
python analysis/15_hand_anadem.py --baixar-hand-ana
```

O terceiro comando baixa cerca de 200 MB do servidor da ANA. Depois, rode `analysis/10_modelagem_hand_ols_prioridades.py` para atualizar o painel. O teste `tests/test_hand_anadem.py` confere o cálculo em relevos sintéticos de resposta conhecida. O resultado saiu idêntico com dois conjuntos de versões das bibliotecas.

## Conferências
### Quadro-resumo
Configuração de referência: drenagem de 10 ha e corte de 4 m. Os detalhes estão nas subseções seguintes.

| Conferência | O que foi comparado | Resultado | O que permite afirmar |
|---|---|---|---|
| HAND oficial da ANA | Cálculo do SIGWEB x HAND publicado pela ANA, célula a célula | 89,3% das células coincidem; IoU de 67,7%; bacia dentro do corte: 23,8% (ANA) e 31,6% (SIGWEB) | O cálculo reproduz o padrão espacial do produto oficial, com área maior |
| Rede de drenagem | Canais calculados x rede mapeada, tolerância de 60 m | 86,3% dos canais perto da rede; ao acaso seriam 35,0% | A drenagem calculada segue a rede mapeada bem acima do acaso |
| Áreas de risco do SGB/CPRM | Área dos setores de risco dentro do corte | 85,5% nos 27 setores com processo hídrico; 9,3% nos 52 só de deslizamento ou erosão | O HAND distingue fundos de vale de encostas |
| Verificação do programa | Relevos sintéticos de resposta conhecida | 6 de 6 testes aprovados | O código calcula o HAND como definido |

**Como ler os números.** A coincidência de células inclui as áreas que os dois mapas deixam de fora, por isso é sempre mais alta que o IoU, que mede só a sobreposição das manchas. Convém citar os dois. Nenhuma das conferências usa registros de inundação observada: elas mostram **coerência**, não acurácia na previsão de alagamentos.

### Texto de apoio para a dissertação
Rascunho para adaptar, com revisão do autor e do orientador:

> Adotou-se o HAND publicado pela Agência Nacional de Águas e Saneamento Básico (ANA), derivado do modelo digital de terreno ANADEM, com resolução de 30 m (LAIPELT et al., 2024). Com corte de 4 m, 23,8% da sub-bacia (1.540 ha) foi classificada como topograficamente suscetível, com proporções próximas entre os setores: 24,1% no Alto Curso, 23,3% no Médio e 24,2% no Baixo. Para medir a sensibilidade do resultado, o HAND também foi calculado sobre o mesmo relevo, segundo Rennó et al. (2008) e Nobre et al. (2011), com áreas de contribuição mínima de 5, 10 e 20 ha e cortes de 2, 4 e 6 m. Na configuração de 10 ha e 4 m, a área suscetível foi de 31,6% da sub-bacia, com coincidência de 89,3% das células e IoU de 67,7% em relação ao produto da ANA. O HAND da ANA contém 81,5% da área dos setores de risco hídrico do SGB/CPRM e 7,6% da área dos setores de deslizamento ou erosão. Esses resultados indicam coerência espacial, e não acurácia na previsão de inundações.

### Verificação do programa
`tests/test_hand_anadem.py` tem seis testes, em relevos artificiais de resposta conhecida:
1. num vale em V, o HAND é igual à altura da encosta acima do canal;
2. um limiar maior de drenagem produz menos canais;
3. uma depressão falsa é preenchida até o ponto de saída, sem HAND negativo;
4. uma célula que não chega à drenagem fica sem valor;
5. cada domicílio recebe o valor da célula em que está;
6. a extensão da drenagem é a soma dos trechos.

Eles rodam com as bibliotecas de análise instaladas. Sem elas, como na verificação automática do GitHub (CI), a suíte geral pula esse arquivo e segue com os demais testes. A verificação de qualidade do código (`ruff`) não apontou problemas.

### Com o HAND publicado pela ANA
A ANA publica um HAND pronto para a América do Sul, feito sobre o mesmo ANADEM. É a conferência mais forte do cálculo, mas não testa o relevo, que é o mesmo.

| Corte | Bacia dentro: ANA | Bacia dentro: SIGWEB (10 ha) | Células iguais | Sobreposição (IoU) | Domicílios: ANA | Domicílios: SIGWEB |
|---|---|---|---|---|---|---|
| 2 m | 15,3% | 22,3% | 90,0% | 57,9% | 6.621 | 7.820 |
| 4 m | 23,8% | 31,6% | 89,3% | 67,7% | 8.367 | 9.016 |
| 6 m | 31,4% | 39,9% | 88,6% | 72,5% | 9.316 | 9.741 |

O padrão espacial concorda, e o HAND da ANA indica **menos área** que o nosso. A concordância melhora quando usamos o limiar de 20 ha, o que sugere que a ANA usa uma drenagem menos detalhada. A medição do limiar está em "HAND principal: ANA".

### Com a rede de drenagem mapeada
A rede do projeto tem 175,3 km dentro da bacia. "Ao acaso" é o resultado que qualquer ponto da bacia teria.

| Limiar | Extensão calculada | Canais calculados a até 60 m da rede mapeada (ao acaso) | Rede mapeada a até 60 m dos calculados (ao acaso) |
|---|---|---|---|
| 5 ha | 188,2 km | 82,5% (35,0%) | 78,7% (31,8%) |
| 10 ha | 138,4 km | 86,3% (35,0%) | 65,9% (24,1%) |
| 20 ha | 100,4 km | 86,7% (35,0%) | 50,1% (17,9%) |

Os canais calculados seguem a rede mapeada bem acima do acaso. A extensão do limiar de 5 ha é a mais próxima da mapeada. Ressalva: os atributos do arquivo (`cat`, `value`) sugerem que a rede também foi extraída de um modelo de relevo, e não levantada em campo. Em 26 dez. 2026 os autores confirmaram: a rede foi **extraída do MDE ALOS PALSAR**. Não é levantamento de campo nem rede oficial, então esta comparação mostra coerência entre dois modelos de relevo.

### Com as áreas de risco do SGB/CPRM
Porcentagem da área dos setores de risco que fica dentro de cada corte (drenagem de 10 ha):

| Corte | Setores com processo hídrico (27) | Setores só de deslizamento ou erosão (52) | Bacia inteira |
|---|---|---|---|
| 2 m | 77,9% | 5,0% | 22,3% |
| 4 m | 85,5% | 9,3% | 31,6% |
| 6 m | 88,6% | 14,1% | 39,9% |

O HAND separa bem os dois tipos de processo: os setores com inundação, enchente, alagamento ou enxurrada ficam quase todos nas partes baixas, e os de deslizamento, nas encostas.

### Altitude dos domicílios
O ANADEM está em média **16,0 m acima** da cota gravada nos pontos de domicílio (desvio padrão de 2,8 m). O diagnóstico em `docs/09_COTAS_E_REGUA_DO_RIO_NEGRO.md` atribui cerca de 11,9 m à referência vertical: a hipsometria muito provavelmente usa altura elipsoidal, o que falta confirmar com a autora. Os cerca de 4 m restantes não têm causa confirmada. Isso **não afeta o HAND**, que é uma diferença de alturas, mas essas cotas **não devem ser comparadas com a régua do Rio Negro**.

## Limites
- **Erro vertical.** No Amazonas, o IBGE mediu erro médio quadrático de 4,50 m e diferença média de 1,67 m, com 521 pontos (ANA, 2025, Tabela 4). O corte de 2 m é o mais frágil. A própria ANA recomenda validação local em áreas de floresta tropical densa.
- **Resolução de 30 m.** Canais estreitos, muros, ruas e a forma das margens não aparecem. Uma casa ocupa uma fração da célula.
- **Igarapé canalizado e aterrado.** O modelo vê a superfície: não conhece galerias, bueiros, comportas nem trechos retificados do Mindu. Pontes e aterros viram barragens falsas, preenchidas na correção. Dentro da área suscetível de referência, 11,1% está em células elevadas em mais de 2 m por essa correção (máximo de 10,6 m); ali o resultado é menos confiável.
- **Rio Negro.** O HAND não inclui o represamento pela cheia do rio, importante no Baixo Curso.
- **O que o HAND não é.** Não é profundidade de água, probabilidade, período de retorno nem mapa de inundação.
- **Escolhas de parâmetro.** Os limiares e cortes vêm do protocolo do projeto (Seção 5.6.1) e não foram calibrados com inundações observadas em Manaus. Entre as nove configurações, a área suscetível vai de 1.260 a 2.902 ha.

## O que é oficial e o que não é
| Dado | Origem | Oficial? |
|---|---|---|
| Relevo ANADEM v1 | ANA e UFRGS, licença CC BY 4.0 | Sim |
| Acurácia do ANADEM | Avaliação do IBGE publicada pela ANA | Sim |
| HAND da ANA (principal) | ANA, Produtos Derivados do ANADEM | Sim |
| Áreas de risco | SGB/CPRM, setores datados de 2024 | Sim, recorte feito pelos pesquisadores |
| HAND deste documento | Cálculo do SIGWEB sobre dado oficial | Resultado próprio da pesquisa |
| Domicílios afetados e hipsometria | Levantamento dos pesquisadores | Não; citar como dado da pesquisa |
| Rede de drenagem | Extraída do MDE ALOS PALSAR pelos pesquisadores | Não; citar como dado da pesquisa |

## Ocorrências reais de alagamento
Oito ocorrências publicadas substituíram os eventos fictícios em `inventario_eventos_inundacao.json`. Nenhuma fonte traz coordenadas, e só a Rua Leônidas (Jorge Teixeira, 24 jan. 2025) pôde ser localizada sem ambiguidade. Nela, 52% da extensão está até 4 m acima da drenagem no HAND da ANA. **Um caso não mede acerto**, por isso não há taxa. Para medir, é preciso a lista da Defesa Civil com endereço ou coordenada.

## Decisões dos autores (26 dez. 2026)
1. Trocar os valores simulados pelos reais.
2. Manter os três limiares (5, 10 e 20 ha) no cálculo próprio.
3. Usar o HAND da ANA como principal.

**Aguardando o orientador.** Se algo mudar, corrigem-se os produtos e publica-se de novo.

## Área urbanizada real (MapBiomas)
As séries simuladas de área construída deram lugar à classe 24 (área urbanizada) do MapBiomas Coleção 10, de 2000 a 2024.

| Setor | 2000: simulado | 2000: MapBiomas | 2024: simulado | 2024: MapBiomas | Mudança real |
|---|---|---|---|---|---|
| Alto | 480 ha | 1.427 ha | 965 ha | 1.462 ha | +2,4% |
| Médio | 1.710 ha | 2.431 ha | 2.295 ha | 2.649 ha | +9,0% |
| Baixo | 1.120 ha | 1.515 ha | 1.320 ha | 1.592 ha | +5,1% |

**A bacia já era urbana em 2000.** O simulado mostrava o Alto Curso dobrando de área construída; o mapa mostra que ele já tinha 94% de área urbanizada.

**O maior crescimento foi antes de 2000.** Comparação com o mapa de 1985, da mesma coleção:

| Setor | 1985 | 2000 | 2024 | Mudança 1985-2024 |
|---|---|---|---|---|
| Alto | 232 ha (15% do setor) | 1.427 ha | 1.462 ha | multiplicou por 6,3 |
| Médio | 1.092 ha (35%) | 2.431 ha | 2.649 ha | +143% |
| Baixo | 1.219 ha (67%) | 1.515 ha | 1.592 ha | +31% |
| Bacia | 2.543 ha (39%) | 5.373 ha | 5.703 ha | +124% |

O dossiê (`docs/03`) citava "mais de 45% desde 1985" no Médio Curso, sem cálculo guardado. O valor medido é 143%, e o texto foi corrigido.

Área urbanizada em 2024 dentro do HAND da ANA:

| Corte | Alto | Médio | Baixo |
|---|---|---|---|
| 2 m | 245 ha (16,8%) | 344 ha (13,0%) | 201 ha (12,6%) |
| 4 m | 362 ha (24,8%) | 549 ha (20,7%) | 335 ha (21,0%) |
| 6 m | 465 ha (31,8%) | 739 ha (27,9%) | 457 ha (28,7%) |

**As duas fontes de HAND concordam em um ponto e divergem em outro.** Em hectares, o Médio Curso é o primeiro em todas. Em proporção, o primeiro é o **Alto Curso** no HAND da ANA e o **Baixo Curso** nas 27 combinações do cálculo próprio. Portanto, a prioridade relativa **não é persistente** entre as fontes, e isso precisa ser dito no texto.

**Regressão.** Os anos de 2020 a 2024 foram reservados para avaliar a reta. Ela só foi melhor do que repetir o último valor no Médio Curso. A projeção para 2029 usa a inclinação da série inteira: +7 ha no Alto, +46 ha no Médio e +16 ha no Baixo. É uma projeção frágil, sem intervalo de confiança, porque os resíduos são autocorrelacionados.

**Limites.** A classe 24 inclui ruas, quintais e lotes e não equivale a área impermeável. A acurácia do MapBiomas não foi medida para o Mindu.

## Referências
Autores, títulos, volumes, páginas e DOI dos artigos foram conferidos no registro Crossref. Acesso em 21 dez. 2026. Conferir a formatação com a norma do programa.

### Dados e documentos oficiais
- AGÊNCIA NACIONAL DE ÁGUAS E SANEAMENTO BÁSICO (ANA). **ANADEM**: Modelo Digital de Terreno para a América do Sul. Versão 1.0. Brasília: ANA; Porto Alegre: IPH/UFRGS, 2024. Escala 1:100.000, resolução de 30 m. Disponível em: https://metadados.snirh.gov.br/geonetwork/srv/api/records/93664c15-1ff8-4e87-bbed-2bb69d321309. Acesso em: 21 dez. 2026.
- AGÊNCIA NACIONAL DE ÁGUAS E SANEAMENTO BÁSICO (ANA). **Nota Técnica nº 3/2025/CCOGI/SHE**: ANADEM – Modelo Digital de Terreno da ANA. Processo nº 02501.004818/2019-02. Brasília: ANA, 15 abr. 2025. Disponível em: https://metadados.snirh.gov.br/geonetwork/srv/api/records/93664c15-1ff8-4e87-bbed-2bb69d321309/attachments/SEI_0031152_Nota_Tecnica_3.pdf. Acesso em: 21 dez. 2026.
- AGÊNCIA NACIONAL DE ÁGUAS E SANEAMENTO BÁSICO (ANA). **Produtos Derivados do ANADEM – Modelo Digital de Terreno da América do Sul**: arquivo hand.tif. Brasília: ANA. Disponível em: https://metadados.snirh.gov.br/geonetwork/srv/api/records/5fd2b554-8576-4f14-b387-96036c69a08b. Acesso em: 21 dez. 2026. *(O arquivo foi lido; a página do registro recusou o acesso automático. Abrir no navegador para completar o ano e confirmar o título.)*
- UNIVERSIDADE FEDERAL DO RIO GRANDE DO SUL (UFRGS). Instituto de Pesquisas Hidráulicas. Hidrologia de Grande Escala. **Download ANADEM**. Porto Alegre: UFRGS. Disponível em: https://www.ufrgs.br/hge/download-anadem/. Acesso em: 21 dez. 2026.
- PEDRAZZI, A. de C. et al. **Cartografia de risco geológico**: atualização de mapeamento: Manaus - AM. Manaus: Serviço Geológico do Brasil - CPRM, 2025. Disponível em: https://rigeo.sgb.gov.br/handle/doc/25628. Acesso em: 21 dez. 2026. *(Os setores do projeto são datados de 2024, o que combina com este relatório; confirmar com os pesquisadores que é a mesma edição.)*

### Artigos do método
- LAIPELT, L.; ANDRADE, B. C. de; COLLISCHONN, W.; TEIXEIRA, A. de A.; PAIVA, R. C. D. de; RUHOFF, A. ANADEM: A Digital Terrain Model for South America. **Remote Sensing**, v. 16, n. 13, art. 2321, 2024. DOI: https://doi.org/10.3390/rs16132321.
- NOBRE, A. D. et al. Height Above the Nearest Drainage – a hydrologically relevant new terrain model. **Journal of Hydrology**, v. 404, n. 1-2, p. 13-29, 2011. DOI: https://doi.org/10.1016/j.jhydrol.2011.03.051.
- NOBRE, A. D. et al. HAND contour: a new proxy predictor of inundation extent. **Hydrological Processes**, v. 30, n. 2, p. 320-333, 2016. DOI: https://doi.org/10.1002/hyp.10581.
- RENNÓ, C. D. et al. HAND, a new terrain descriptor using SRTM-DEM: Mapping terra-firme rainforest environments in Amazonia. **Remote Sensing of Environment**, v. 112, n. 9, p. 3469-3481, 2008. DOI: https://doi.org/10.1016/j.rse.2008.03.018.
- WANG, L.; LIU, H. An efficient method for identifying and filling surface depressions in digital elevation models for hydrologic analysis and modelling. **International Journal of Geographical Information Science**, v. 20, n. 2, p. 193-213, 2006. DOI: https://doi.org/10.1080/13658810500433453.

### Programa usado
- DELTARES. **PyFlwDir**, versão 0.6.0. Disponível em: https://deltares.github.io/pyflwdir/. Acesso em: 21 dez. 2026.
