# Modelagem de inundação no Mindu (HEC-HMS e HEC-RAS): auditoria e viabilidade

**Situação em 29 dez. 2026:** estudo. Nada foi simulado, nenhum dado novo do Mindu entrou no projeto e nenhum número do HAND mudou. O piloto e a camada no site dependem de aprovação.

## Resposta
- **Bacia inteira no HEC-RAS: não vale agora.** O relevo disponível não representa o igarapé.
- **Trecho piloto no HEC-RAS: vale, com uma condição:** topografia detalhada do trecho, com o fundo do canal.
- **HEC-HMS para a bacia inteira: viável como primeira etapa**, depois de conferir a equação de chuva e definir os parâmetros. Sem vazão medida em cheia, sai **sem calibração**.
- **Para a banca:** apresentar como próxima etapa da pesquisa, sem mancha no site.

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
| Tipo de solo (grupo hidrológico) | **Não** | – | – | Falta | Se houver infiltração | Mapa pedológico e classificação |
| Chuva em tempo real | Sim | CEMADEN, 5 estações na bacia | Horária, consultada ao vivo | Parcial | Parcial | O sistema não guarda o histórico |
| Série histórica de chuva | **Não** | CEMADEN e INMET | O arquivo do projeto tem 0 registros | Falta | – | Baixar as séries |
| Equação de chuva (IDF) | Existe, fora do projeto | SGB/CPRM, 2015 | Estação Manaus (INMET 82331) | Essencial | Indireto | Conferir equação e faixas no PDF |
| Nível do igarapé | Parcial | ANA 14970000; CEMADEN 130260302H | ANA: médias mensais de 2011 a 2014 em artigo. CEMADEN: 97 leituras repetidas em dez. 2026 | Calibração | Validação | Série diária ou horária e curva-chave |
| Vazão | Parcial | Queiroz, Batista e Alves (2020) | 6 pontos, 14 medições com flutuador, sem chuva; erro do método de 10 a 25% | Só ordem de grandeza | Só ordem de grandeza | Vazão em cheia |
| Seções e fundo do canal | **Não** | O artigo dá largura e profundidade média | Não são seções completas | – | Falta | Levantamento topobatimétrico |
| Pontes, bueiros e galerias | **Não** | Prefeitura | – | – | Falta | Cadastro ou visita de campo |
| Nível do Rio Negro | Sim | ANA e SGB | Régua; altitude = leitura − 6,83 m | – | Sim | Escolher o nível de cada cenário |
| Eventos de inundação | Parcial | 8 ocorrências publicadas | 1 localizada com segurança (Rua Leônidas, 24 jan. 2025) | Fraco | Fraco | Marcas d'água, fotos com hora, lista da Defesa Civil |
| Mancha de 2021 (SGB) | Sim | SGB/CPRM | 0,09 km² dentro da bacia; cheia do Rio Negro | – | Só na foz | Não valida enxurrada; republicação a autorizar |

**Diferença a corrigir:** a documentação do projeto diz que o Mindu não tem estação ativa da ANA. O artigo mostra que a estação 14970000 teve dados de 2011 a 2014. Falta confirmar a situação atual no HidroWeb.

O HEC-HMS e o HEC-RAS não foram encontrados na pasta padrão deste computador.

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

É uma proposta técnica. Não localizei norma que imponha esses quatro valores ao caso.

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

## 3. Piloto: como escolher o trecho
Sugestão para discutir: **um trecho do Médio Curso**, a mais de 2 km da foz, para separar a enxurrada do efeito do Rio Negro. Critérios, em ordem:
1. topografia existente ou acesso seguro para levantar;
2. evento conhecido, com data e marca d'água;
3. estação de chuva ou de nível por perto;
4. poucas pontes e galerias;
5. domicílios próximos ao canal.

A Rua Leônidas tem o único evento bem localizado, mas a causa dele é indeterminada: pode ter sido falha de drenagem, e não o igarapé.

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

## Decisões pendentes
| Decisão | Quem | Proposta |
|---|---|---|
| Fazer o piloto e se ele entra na dissertação ou em trabalho futuro | Lucas e orientador | Trabalho futuro, se a banca estiver próxima |
| Trecho piloto | Lucas, Adrielly e orientador | Médio Curso, pelos critérios acima |
| Tempos de retorno | Orientador | 10, 25, 50 e 100 anos |
| Duração e distribuição da chuva | Orientador | Testar durações próximas do tempo de concentração |
| CN e umidade inicial do solo | Orientador | Sem valor proposto até haver mapa de solos |
| Manning por superfície | Orientador | Faixas do manual, com teste de sensibilidade |
| Ocupação atual ou futura | Orientador | Começar pela atual (MapBiomas 2024) |
| Nível do Rio Negro em cada cenário | Orientador | Um normal e um de cheia |

## Dados a obter, se aprovado
Nada foi baixado para o projeto. Ordem sugerida:

| O quê | De onde | Por quê |
|---|---|---|
| Diagnóstico de drenagem do Plano de Saneamento (PDF, mais de 10 MB) | Prefeitura de Manaus | O sumário traz IDF e macrodrenagem; pode ter vazões e pontos do Mindu |
| Relatório IDF de Manaus, 2015, e consolidado de 2023 (PDF) | SGB/CPRM | Conferir equação, parâmetros e validade |
| Série da estação 14970000 | ANA, HidroWeb | Verificar se serve para calibrar |
| Séries históricas de chuva | CEMADEN e INMET | Eventos reais na bacia |
| Mapa de solos | IBGE ou Embrapa | Grupo hidrológico, para o CN |
| Base topográfica detalhada e cadastro de drenagem | Prefeitura, por pedido formal | Principal condição do HEC-RAS; a busca na internet não localizou uma base pública |

Se não houver base pública, a saída é levantar o trecho com drone, pontos GNSS e seções do canal. A fotogrametria não mede o fundo coberto por água nem o terreno sob vegetação densa.

## Fontes
Acesso em 29 dez. 2026.
- QUEIROZ, M. S. de; BATISTA, S. P. M.; ALVES, N. de S. Análise hidrológica do igarapé do Mindu, Manaus, Amazonas, Brasil. *Revista da Casa da Geografia de Sobral*, v. 22, n. 3, p. 57-71, 2020. DOI: 10.35701/rcgs.v22n3.704. Lido no texto completo; medições nas p. 63 e 67, tempo de concentração na p. 65.
- SGB/CPRM. Equação IDF de Manaus, 2015: https://rigeo.sgb.gov.br/jspui/handle/doc/23586. **PDF não lido.**
- MANAUS. Diagnóstico e prognóstico da drenagem urbana, 2025: https://planodesaneamento.manaus.am.gov.br/wp-content/uploads/2025/12/Diagnostico-e-Prognostico-Drenagem-Urbana.pdf. **Só o sumário foi visto nesta análise.**
- USACE. HEC-HMS, modelo de perdas CN: https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/canopy-surface-infiltration-and-runoff-volume/infiltration/scs-curve-number-loss-model (resumo de busca).
- USACE. HEC-RAS 2D, propriedades da malha e Manning: https://www.hec.usace.army.mil/confluence/rasdocs/r2dum/6.6/development-of-a-2d-or-combined-1d-2d-model/creating-hydraulic-property-tables-for-2d-flow-areas (resumo de busca).
- USACE. HEC-RAS, chuva e infiltração: https://www.hec.usace.army.mil/confluence/rasdocs/ras1dtechref/6.6/overview-of-optional-capabilities/modeling-precipitation-and-infiltration (resumo de busca).
- USACE. HEC-RAS 6.6, redes de tubos: https://www.hec.usace.army.mil/confluence/rasdocs/rasum/6.6/pipe-networks-beta/pipe-network-geometry (resumo de busca).
- EPA. Storm Water Management Model: https://www.epa.gov/water-research/storm-water-management-model-swmm.
- UNIVERSITY OF BRISTOL. LISFLOOD-FP: https://www.bristol.ac.uk/geography/research/hydrology/models/lisflood/ (resumo de busca).
- Dados do projeto: `docs/08_HAND_ANADEM_ANTES_E_DEPOIS.md`, `docs/09_COTAS_E_REGUA_DO_RIO_NEGRO.md` e `data/products/inventario_eventos_inundacao.json`.

O vídeo de referência do Instagram não foi consultado.
