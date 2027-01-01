# Modelagem de inundação no Mindu (HEC-HMS e HEC-RAS): auditoria e viabilidade

**Situação em 30 dez. 2026:** dados obtidos e primeiro teste do HEC-HMS rodado, sem calibração (seção 9). O HEC-RAS não foi rodado e nenhum número do HAND mudou.

## Decisões do Lucas em 29 dez. 2026
- O tema entra na dissertação e no site, e não só como trabalho futuro. Falta combinar com o orientador.
- Downloads e instalação do HEC-HMS autorizados.
- Chuva: testar durações próximas do tempo de concentração (5 a 7 h).
- Trecho: Médio Curso, a mais de 2 km da foz (seção 3).
- **Não haverá levantamento topográfico do canal.** Por isso o HEC-RAS não será rodado com o relevo de 30 m. O caminho que resta é obter topografia pronta (seção 7).

## Síntese da avaliação
- **Bacia inteira no HEC-RAS: inviável nas condições atuais.** O modelo digital de elevação disponível não representa a geometria real do canal.
- **Trecho piloto no HEC-RAS: viável mediante condição técnica:** obtenção de levantamento topobatimétrico detalhado do trecho, contemplando o leito do canal.
- **HEC-HMS para a bacia inteira: viável como etapa preliminar**, após conferência da equação IDF e definição dos parâmetros. Na ausência de medições fluviométricas em eventos de cheia, o modelo resulta **sem calibração**.
- **Publicação no site e na dissertação:** restringir-se a resultados tecnicamente sustentáveis. Sem topografia detalhada, isso compreende apenas vazões estimadas pelo HEC-HMS, sem delimitação de manchas. Em 30 dez. 2026 foi publicada a aba "Vazões (teste)", com aviso explícito da ausência de calibração.

**Por que o relevo é o ponto decisivo**

| Medida | Igarapé (campo, 2018 e 2019) | Relevo ANADEM |
|---|---|---|
| Largura | 2,4 a 19,6 m | célula de 30 m |
| Profundidade média | 0,2 a 3,3 m | erro vertical de 4,50 m no Amazonas |

O canal inteiro cabe dentro de uma célula, e a lâmina d'água é menor que o erro do relevo. Outro sinal: na saída da bacia, o ANADEM marca 25,0 m, acima dos 23,19 m que o Rio Negro atingiu em 2021. Uma mancha calculada assim teria aparência precisa sem ter precisão.

## 1. Auditoria de dados
| Dado | Existe? | Fonte | Resolução ou qualidade | HMS? | RAS? | Lacuna |
|---|---|---|---|---|---|---|
| Relevo ANADEM v1 | Sim | ANA e UFRGS | 30 m; WGS 84; EGM2008; erro de 4,50 m | Sim | Não | Sem canal, margens e ruas |
| Relevo ALOS PALSAR | Só derivados | Pesquisadores | 12,5 m; hipsometria em metros inteiros, referência vertical não confirmada | Com ressalva | Não | Arquivo original |
| Limite, setores e microbacias | Sim | Pesquisadores | 64,84 km²; 3 setores | Sim | Sim | Definir as sub-bacias do modelo |
| Rede de drenagem | Sim | Extraída do ALOS PALSAR | 175,3 km; não é levantamento de campo | Sim | Só apoio | Eixo real do canal e trechos canalizados |
| Uso do solo | Sim | MapBiomas Coleção 10, até 2024 | 30 m; 88,0% da bacia urbanizada | Sim, para o CN | Fraco para o Manning | Não separa rua, telhado e quintal |
| Tipo de solo (grupo hidrológico) | Parcial | IBGE, 1:250.000 (seção 8) | **78,8% da bacia está como "Área Urbana", sem classe de solo**; o resto é Latossolo Amarelo | Com hipótese | Se houver infiltração | Solo sob a cidade e nos fundos de vale |
| Chuva em tempo real | Sim | CEMADEN, 5 estações na bacia | Horária, consultada ao vivo | Parcial | Parcial | O sistema não guarda o histórico |
| Série histórica de chuva | Sim, diária | ANA, código 360000 (estação INMET de Manaus) | 1961 a 2019, com falhas a partir de 2016; não é horária | Só total diário | – | Chuva horária dos eventos |
| Equação de chuva (IDF) | Sim | SGB/CPRM, 2015 | Vale de 5 min a 24 h; confere com a tabela do relatório (diferença de até 1,2%) | Essencial | Indireto | Distribuição da chuva no tempo |
| Nível do igarapé | Parcial | ANA 14970000; CEMADEN 130260302H | ANA: 1.800 dias com leitura às 7h e às 17h, de 2010 a 2015. CEMADEN: leituras repetidas em dez. 2026 | Só coerência | Só coerência | Curva-chave, zero da régua e posição exata |
| Vazão | Parcial | Queiroz, Batista e Alves (2020) | 6 pontos, 14 medições com flutuador, sem chuva; erro do método de 10 a 25% | Só ordem de grandeza | Só ordem de grandeza | Vazão em cheia |
| Seções e fundo do canal | **Não** | O artigo dá largura e profundidade média | Não são seções completas | – | Falta | Levantamento topobatimétrico |
| Pontes, bueiros e galerias | **Não** | Prefeitura | – | – | Falta | Cadastro ou visita de campo |
| Nível do Rio Negro | Sim | ANA e SGB | Régua; altitude = leitura − 6,83 m | – | Sim | Escolher o nível de cada cenário |
| Eventos de inundação | Parcial | 8 ocorrências publicadas | 1 localizada com segurança (Rua Leônidas, 24 jan. 2025) | Fraco | Fraco | Marcas d'água, fotos com hora, lista da Defesa Civil |
| Mancha de 2021 (SGB) | Sim | SGB/CPRM | 0,09 km² dentro da bacia; cheia do Rio Negro | – | Só na foz | Não valida enxurrada; republicação a autorizar |

**Estação 14970000, conferida na ANA:** está inativa. Teve régua de out. 2008 a maio 2015 e nunca teve medição de vazão registrada. O cadastro informa 4 km² de área de drenagem e uma posição a 1,6 km do canal principal, o que não combina com o Mindu na foz. **A localização precisa ser confirmada** antes de usar a série no modelo.

**O nível responde à chuva.** Dos 12 maiores níveis, 8 tiveram 47 mm ou mais no registro diário do mesmo dia ou do seguinte. Exemplo: 340 cm em 8 mar. 2014, com 137 mm. Com duas leituras por dia, o pico real pode não ter sido visto.

O HEC-HMS 4.14 (versão portátil oficial) está na pasta do usuário, em `HEC-HMS\HEC-HMS-4.14`. Abre e calcula normalmente. O HEC-RAS não foi instalado.

## 2. Como seria o trabalho
### HEC-HMS: chuva em vazão
1. **Sub-bacias.** Dividir nas confluências principais, nas estações e nas entradas do trecho piloto. A direção e a acumulação já calculadas para o relevo 3D servem de base.
2. **Perdas.** Método CN/SCS, com uso do solo e grupo hidrológico.
3. **Chuva em vazão.** Hidrograma unitário do SCS. O tempo de concentração publicado é de 7,1 h na média de nove fórmulas e de 5 h pelo método cinemático, o preferido pelos autores. Essa diferença muda o pico e precisa ser testada.
4. **Chuva de projeto.** Equação IDF de Manaus, com duração e distribuição no tempo a definir.
5. **Saída.** Hidrogramas por sub-bacia e tempo de retorno.

**Tempos de retorno propostos:**

| Tempo de retorno | Para que serve |
|---|---|
| 10 anos | Evento frequente, o mais fácil de comparar com ocorrências conhecidas |
| 25 anos | Evento intermediário, para avaliar a drenagem |
| 50 anos | Mostra se o resultado cresce aos poucos ou dá um salto |
| 100 anos | Evento raro, para planejamento do território |

**O que os trabalhos usam:**

| Trabalho | Tempos de retorno | Lido |
|---|---|---|
| Dissertação UFPE, 2026 (rio Tejipió, Recife), HEC-HMS e HEC-RAS | 25, 50 e 100 anos | Resumo e trechos |
| Dissertação USP São Carlos (córrego do Gregório), HEC-HMS e HEC-RAS | 25, 50 e 100 anos | Só resultado de busca |
| Dissertação UTFPR, 2018, manchas de inundação | 25, 50 e 100 anos | Só resultado de busca |
| Trabalho UFPA, 2022, drenagem, HEC-HMS; cita Tucci e Bertoni (2003) | 10 e 50 anos | Trechos |
| Manual de Porto Alegre, macrodrenagem | 10 a 25 anos | Só resultado de busca |

**Recomendação: 10, 25, 50 e 100 anos.** O conjunto 25, 50 e 100 é o que mais se repete nas dissertações vistas; o de 10 anos liga o estudo à prática de drenagem. Se for preciso reduzir, manter 25, 50 e 100. Não localizei norma que imponha esses valores ao caso.

**Referência adotada (Lucas, 30 dez. 2026):** a dissertação da UFPE.

**Precedente para a falta de calibração:** a dissertação da UFPE usa CN de tabela e registra que, sem vazão medida, ele "fornece estimativas de projeto".

### HEC-RAS: vazão em mancha
- **Recomendação: 2D no trecho piloto**, com o fundo do canal incorporado ao terreno. Em área urbana densa, a água que sai do canal corre por ruas e quintais, e o modelo 1D supõe um caminho único. O acoplado 1D/2D fica como alternativa se houver seções levantadas.
- **Entrada:** hidrograma do HEC-HMS a montante e chuva sobre a malha, sem contar a mesma chuva duas vezes.
- **Malha:** mais fina no canal e nas ruas, com linhas de quebra em margens, aterros e muros. Testar pelo menos dois tamanhos.
- **Manning:** por classe de superfície. A documentação do HEC-RAS sugere de 0,25 a 0,5 para edificações.
- **Jusante:** nível do Rio Negro convertido em altitude. O artigo estima influência do rio até 1,5 a 2,0 km da foz. Régua de 27,50, 29,00 e 30,02 m equivale a 20,67, 22,17 e 23,19 m.
- **Saídas:** extensão, profundidade máxima e velocidade.

### Riscos
| Risco | Efeito | Como tratar |
|---|---|---|
| Relevo grosseiro | Mancha errada com aparência precisa | Não rodar sem topografia do trecho |
| Pontes e aterros viram barragens | Água represada onde não existe. No ANADEM, 9,8% da bacia precisa de correção, até 10,6 m | Abrir passagens no terreno e modelar as pontes |
| Galerias não representadas | Alagamento a mais ou no lugar errado | Declarar o limite; testar a rede de tubos do HEC-RAS 6.6, em versão beta |
| Sem calibração | Pico de vazão incerto | Faixa de resultados, não valor único; declarar "sem validação" |
| Canal dragado e alargado | A geometria muda com o tempo | Registrar a data do levantamento |
| Chuva forte com o Rio Negro alto | Cenário combinado arbitrário | Definir com o orientador |

### Esforço
| Etapa | Esforço | Depende de |
|---|---|---|
| Chuva, solo e CN | Baixo a médio | Downloads e decisões |
| HEC-HMS da bacia, sem calibração | Médio | Etapa anterior |
| Topografia e fundo do canal no trecho | **Alto** | Campo ou base da Prefeitura |
| HEC-RAS 2D do trecho | Médio a alto | Topografia |
| Calibração e validação | Alto | Evento com nível ou marca d'água |
| Camada no site | Baixo | Resultado aprovado |

## 3. Trecho escolhido
**Km 10 a 12 do canal principal, contado da saída da bacia, entre Novo Aleixo, São José Operário e Tancredo Neves.** O Médio Curso vai do km 6,3 ao 11,9; o último décimo do trecho já entra no Alto Curso.

| Km | Área que escoa até ali | Domicílios a até 50 m do canal | A até 100 m |
|---|---|---|---|
| 7 | 3.268 ha | 0 | 0 |
| 8 | 2.864 ha | 94 | 186 |
| 9 | 2.299 ha | 23 | 157 |
| **10** | 2.106 ha | 79 | **359** |
| **11** | 1.549 ha | 50 | **450** |

- **Por que ele:** tem mais domicílios perto do canal no Médio Curso e fica longe do efeito do Rio Negro.
- **Ponto fraco:** não há setor de risco de inundação do SGB a até 100 m, nem evento localizado com segurança. Há uma ocorrência de 24 jan. 2025 no Novo Aleixo, em via que não foi encontrada no mapa.
- O canal foi calculado do relevo de 30 m e os domicílios são do CNEFE 2022. A contagem mede proximidade, não exposição a inundação.

## 4. Camada no site: condições
Só com resultado real aprovado. Pode ficar junto do Relevo 3D ou no mapa, sempre **separada do HAND**:
- seletor de tempo de retorno, legenda de profundidade em metros e paleta sem verde nem o laranja do HAND;
- chuva, CN, Manning, relevo, versão dos programas, data, responsável e validação sempre visíveis;
- aviso: "Resultado de modelagem, não previsão. Não usar para decisão de emergência.";
- imagem leve por cenário, já que o piloto cobre uma área pequena.

HAND é a altura do terreno acima da drenagem. HEC-RAS é a água calculada para um evento. A comparação mostra onde coincidem, sem tratar um como prova do outro.

## 5. Documentação para a dissertação
Este documento cobre dados, método proposto e limites. A seção de resultados só pode ser escrita depois do piloto.

## 6. Alternativas
| Programa | O que faz | Aprendizado | Dados exigidos | Defesa acadêmica |
|---|---|---|---|---|
| **HEC-RAS 2D** | Mancha, profundidade e velocidade | Médio a alto | Topografia detalhada e vazão | Forte: gratuito, manual oficial e uso em dissertações brasileiras |
| SWMM (EPA) | Rede de drenagem, refluxo e galerias; a página oficial não descreve superfície 2D | Médio | Cadastro de galerias, que não temos | Forte para drenagem, não para mancha |
| LISFLOOD-FP | Inundação 2D em grade | Alto | Topografia e vazão | Boa em pesquisa; licença e versão a conferir |
| Complementos do QGIS | Preparo e visualização | Baixo | Variável | Apoio; não avaliei um que substitua o HEC-RAS |

**Recomendação: HEC-HMS com HEC-RAS 2D.** O SWMM entra depois, se a Prefeitura fornecer o cadastro de galerias. Trocar de programa não resolve a falta de topografia.

## 7. Topografia: caminhos sem ir a campo
1. **UFAM, 2025.** O Plano de Saneamento (p. 323) usou no HEC-RAS um modelo de terreno feito com "informações topográficas" da UFAM. Não informa resolução nem se inclui o Mindu. **É o primeiro pedido a fazer.**
2. **Obra do Mindu.** O plano cita reservatório e revestimento do canal entre a Av. Autaz Mirim e a Av. Mário Ypiranga. Uma obra assim costuma ter projeto com seções do canal: pedir à SEMINF e à UGPE.
3. **Cadastro de drenagem da SEMINF.** Existe, mas em partes que não se conectam.

A modelagem da Prefeitura trata da **cheia do Rio Negro de 2021**, com células de 50 e 100 m. Não simula enxurrada no Mindu e não substitui o piloto.

**Sem topografia, o que se sustenta** é o HEC-HMS: vazão estimada por sub-bacia e tempo de retorno, sem calibração e sem mancha.

## 8. Solos: bases encontradas
| Base | Escala | Dentro da bacia | Serve? |
|---|---|---|---|
| **IBGE, Pedologia (BDIA)** | 1:250.000 | Área Urbana 78,8%; Latossolo Amarelo Ácrico 19,3%; Latossolo Amarelo Distrófico 1,9% | **Sim, é a principal** |
| Embrapa, água disponível e erodibilidade | 1:250.000 | Mesmo desenho do IBGE e a mesma lacuna urbana | Apoio |
| Embrapa, textura (argila, areia e silte) | 90 m, previsão por modelo | Cobre 100%: argila mediana de 30% na superfície e 52% entre 1 e 2 m | Apoio, sob a área urbana |
| Embrapa, Mapa de Solos do Brasil | 1:5.000.000 | 100% Latossolo Amarelo Distrófico | Só contexto |
| RADAMBRASIL, folha SA.20 | 1:1.000.000 | Não baixado | Só contexto |
| SGB, carta geotécnica da expansão urbana, 2019 | 1:25.000 | Cobertura do Mindu não confirmada | A verificar |

Não localizei mapa de solos de Manaus em escala municipal. Recorte: `data/products/solos_mindu.geojson`, gerado por `analysis/21_solos_mindu.py`.

**Perfil pedológico de campo.** O IBGE disponibiliza um perfil localizado no interior da sub-bacia, em área urbana (SA21YC/P.2, -3,0986, -59,9789): textura arenosa sobre média, bem drenado, com horizonte Bt. A presença do horizonte Bt indica solo compatível com Argissolo, e não Latossolo (interpretação técnica do projeto; a consulta não retornou a classificação taxonômica). Portanto, não é metodologicamente sustentável presumir Latossolo para toda a área urbana.

**Grupo hidrológico.** Sartori, Lombardi Neto e Genovez (2005) põem o Latossolo Amarelo argiloso ou muito argiloso, com alta macroporosidade, no **grupo A** (alta infiltração). Três cuidados:
- solo urbano compactado ou aterrado infiltra menos;
- os Argissolos associados podem cair em B, C ou D;
- o mapa não separa os fundos de vale, onde o solo costuma ser outro.

**Aprovado pelo Lucas em 30 dez. 2026:** calcular com A e com B e mostrar a diferença. Falta o orientador validar.

## 9. Primeiro teste do HEC-HMS
**Teste, sem calibração. Não citar como resultado antes de o orientador validar as hipóteses.** Vazão de pico, em m³/s:

| Tempo de retorno | Km 12, solo A | Km 12, solo B | Saída, solo A | Saída, solo B |
|---|---|---|---|---|
| 10 anos | 100 a 136 | 131 a 175 | 218 a 317 | 293 a 418 |
| 25 anos | 125 a 169 | 158 a 210 | 273 a 395 | 354 a 505 |
| 50 anos | 144 a 194 | 179 a 236 | 316 a 456 | 401 a 572 |
| 100 anos | 164 a 220 | 200 a 263 | 360 a 518 | 449 a 639 |

Cada faixa junta chuvas de 5, 6 e 7 h e tempos de concentração de 5 h e de 7,1 h. São 48 simulações.

**Hipóteses usadas:**
- **Chuva:** equação do SGB, em blocos alternados de 10 min, igual em toda a bacia e sem redução por área.
- **CN:** tabela do TR-55 (NRCS, 1986) por classe do MapBiomas 2024. A área urbanizada entrou como residencial, com 65% impermeável (77 no solo A, 85 no B). Os valores conferem com o manual; tratar toda a área urbanizada como essa classe é escolha do teste, a validar com o orientador.
- **Bacia:** cinco sub-bacias, tiradas do relevo do ANADEM. Somam 97,9% da área; o resto não escoa para a saída principal.
- **Canal:** apenas translação temporal (atraso), sem amortecimento em planícies, reservatórios nem efeito de remanso do Rio Negro; consequentemente, as vazões de pico podem estar superestimadas.

**Conferência:** a mesma conta refeita em Python difere no máximo 0,32%. Isso confirma o cálculo, não as hipóteses. Para refazer: `analysis/22_hec_hms_teste.py`.

## Decisões pendentes
| Decisão | Quem | Proposta |
|---|---|---|
| Confirmar HEC na dissertação, sem mancha se não houver topografia | Orientador | HEC-HMS como resultado; HEC-RAS como limite declarado |
| Validar o trecho (km 10 a 12) | Adrielly e orientador | Seção 3 |
| Tempos de retorno | Orientador | 10, 25, 50 e 100 anos |
| Duração e distribuição da chuva | Lucas aprovou testar 5 a 7 h; falta a distribuição no tempo, com o orientador | Testar 5, 6 e 7 h |
| Grupo hidrológico, CN e umidade inicial do solo | Orientador | Testar grupos A e B (seção 8) |
| Manning por superfície | Orientador | Faixas do manual, com teste de sensibilidade |
| Ocupação atual ou futura | Orientador | Começar pela atual (MapBiomas 2024) |
| Nível do Rio Negro em cada cenário | Orientador | Um normal e um de cheia |

## Dados que ainda faltam
| O quê | De onde | Por quê |
|---|---|---|
| Topografia de 2025 | UFAM | Principal condição do HEC-RAS |
| Projeto e seções do canal do Mindu | SEMINF e UGPE | Fundo e largura do canal |
| Chuva horária dos eventos | CEMADEN e INMET | Calibrar tempo e pico |
| Ficha e localização da estação 14970000 | ANA ou SGB | Usar os níveis no modelo |

Os arquivos baixados ficam em `data/raw/hec/`, fora do Git.

Se não houver base pública, a saída é levantar o trecho com drone, pontos GNSS e seções do canal. A fotogrametria não mede o fundo coberto por água nem o terreno sob vegetação densa.

## Fontes
Acesso em 29 dez. 2026.
- QUEIROZ, M. S. de; BATISTA, S. P. M.; ALVES, N. de S. Análise hidrológica do igarapé do Mindu, Manaus, Amazonas, Brasil. *Revista da Casa da Geografia de Sobral*, v. 22, n. 3, p. 57-71, 2020. DOI: 10.35701/rcgs.v22n3.704. Lido no texto completo; medições nas p. 63 e 67, tempo de concentração na p. 65.
- SGB/CPRM. Equação IDF de Manaus, 2015: https://rigeo.sgb.gov.br/jspui/handle/doc/23586. Lido.
- MANAUS. Diagnóstico e prognóstico da drenagem urbana, 2025: https://planodesaneamento.manaus.am.gov.br/wp-content/uploads/2025/12/Diagnostico-e-Prognostico-Drenagem-Urbana.pdf. Lidos os trechos sobre o Mindu, o cadastro e a modelagem (p. 321 a 328).
- SARTORI, A.; LOMBARDI NETO, F.; GENOVEZ, A. M. Classificação hidrológica de solos brasileiros, parte 1. *RBRH*, v. 10, n. 4, p. 5-18, 2005. Tabela 4.
- IBGE. Banco de Dados e Informações Ambientais, Pedologia: https://geoservicos.ibge.gov.br/geoserver/ows (camada BDIA:pedo_area).
- EMBRAPA. GeoInfo: https://geoinfo.dados.embrapa.br (mapas de solos, água disponível, erodibilidade e textura de 90 m).
- ANA. HidroWeb, estações 14970000 (nível) e 360000 (chuva).
- MALINCONICO, C. H. da S. Avaliação dos efeitos da urbanização sobre a resposta hidrológica [...] na bacia do rio Tejipió, Recife-PE. Dissertação (Mestrado em Engenharia Civil), UFPE, 2026: https://attena.ufpe.br/handle/123456789/72130.
- ROCHA NETO, J. C. da. Orientações hidrológicas para projetos de drenagem. UFPA, turma 2021-2022: https://www.ppggrd.propesp.ufpa.br.
- NRCS. Urban Hydrology for Small Watersheds, TR-55, 1986. Valores de CN da tabela 2-2, conferidos no manual em 30 dez. 2026: https://www.hydrocad.net/pdf/TR-55%20Manual.pdf.
- USACE. HEC-HMS, modelo de perdas CN: https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/canopy-surface-infiltration-and-runoff-volume/infiltration/scs-curve-number-loss-model (resumo de busca).
- USACE. HEC-RAS 2D, propriedades da malha e Manning: https://www.hec.usace.army.mil/confluence/rasdocs/r2dum/6.6/development-of-a-2d-or-combined-1d-2d-model/creating-hydraulic-property-tables-for-2d-flow-areas (resumo de busca).
- USACE. HEC-RAS, chuva e infiltração: https://www.hec.usace.army.mil/confluence/rasdocs/ras1dtechref/6.6/overview-of-optional-capabilities/modeling-precipitation-and-infiltration (resumo de busca).
- USACE. HEC-RAS 6.6, redes de tubos: https://www.hec.usace.army.mil/confluence/rasdocs/rasum/6.6/pipe-networks-beta/pipe-network-geometry (resumo de busca).
- EPA. Storm Water Management Model: https://www.epa.gov/water-research/storm-water-management-model-swmm.
- UNIVERSITY OF BRISTOL. LISFLOOD-FP: https://www.bristol.ac.uk/geography/research/hydrology/models/lisflood/ (resumo de busca).
- Dados do projeto: `docs/08_HAND_ANADEM_ANTES_E_DEPOIS.md`, `docs/09_COTAS_E_REGUA_DO_RIO_NEGRO.md` e `data/products/inventario_eventos_inundacao.json`.

O vídeo de referência do Instagram não foi consultado.
