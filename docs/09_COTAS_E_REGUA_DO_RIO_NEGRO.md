# Cotas do terreno e régua do Rio Negro: diagnóstico

**Situação:** diagnóstico e proposta. Nenhum dado, API ou tela foi alterado.

## Resposta
**Não, as cotas do projeto não podem ser comparadas diretamente com a régua do Porto de Manaus.** São duas referências diferentes, e os dois erros empurram para o mesmo lado: inundar mais do que o real.

1. **A régua não mede altitude.** O zero dela fica a **-6,83 m**. Uma leitura de 29,00 m equivale a 22,17 m de altitude (SGB, 2021).
2. **A hipsometria quase certamente usa altura elipsoidal**, que em Manaus é cerca de **11,9 m menor** que a altitude.

Somadas, as duas diferenças dão cerca de **18,7 m**. Com a régua em 29,00 m, o corte correto na hipsometria seria perto de 10,3 m, e não 29 m.

## Quantos domicílios mudam
Pontos do levantamento com cota abaixo do nível do rio, entre os 17.964:

| Régua | Sem correção | Corrigido | Faixa com folga de ±4,5 m |
|---|---|---|---|
| 27,50 m (inundação) | 3.811 | 0 | 0 a 404 |
| 29,00 m (inundação severa) | 4.958 | 271 | 0 a 423 |
| 30,02 m (cheia de 2021) | 6.047 | 337 | 0 a 462 |

- Em 29,00 m, **4.687 pontos** deixariam de aparecer abaixo do rio. Desses, 3.862 ficam no Alto e no Médio Curso.
- **Setores de risco do Baixo Curso:** a regra atual ativa 7 de 10 setores (2.136 pessoas) a partir de 27,50 m. Com a correção, seriam 0 em 27,50 m e em 29,00 m, e 1 (860 pessoas) em 30,02 m.
- **O número corrigido também não serve como alerta.** O SGB fixou os 27,50 m por um ponto de inundação em São Jorge e registrou moradias atingidas em 2021 às margens do Mindu, em Nossa Senhora das Graças. Zero domicílio em 27,50 m é provavelmente subestimado.

A folga de 4,5 m é o erro do ANADEM no Amazonas, usado como ordem de grandeza. O erro da hipsometria nunca foi medido.

Para refazer a tabela: `python analysis/14_diagnostico_cotas_regua.py`.

## Onde o sistema faz a comparação
| Lugar | `main` (publicado) | `sala-de-situacao` |
|---|---|---|
| Regra que ativa setores do Baixo Curso (`cota_setor <= cota_g`) | Sim | **Continua** |
| Mapa de calor do simulador, filtrado pela "cota efetiva" | Sim | Já retirado |
| "Cota efetiva" (régua + chuva) na tela, no boletim e nas exportações | Sim | Já retirada |
| Texto do `docs/02`, seção 3 | Sim | Já corrigido |
| Filtro `cota_max_m` do Hub de Dados | Compara com um número escolhido pelo usuário, não com o rio. O problema é o rótulo "altitude" | Igual |

O total de "domicílios atingidos" do painel **não** vem dessa comparação: vem do HAND.

## Evidências
### Zero da régua: confirmado em fonte oficial
- O SGB levantou com GPS geodésico a referência de nível RN 3 da estação 14990000: 31,41 m na régua e 24,58 m de altitude, diferença de **-6,83 m** (Tabela 2, p. 11). O processamento usou o serviço PPP do IBGE e o modelo geoidal MAPGEO2015 (p. 7).
- Outra nota do SGB confirma: a régua usa "cotas arbitrárias", e os 30,02 m de 2021 correspondem a 23,19 m de altitude.

### Altura elipsoidal: muito provável, falta a confirmação da autora
Os arquivos não registram a origem do relevo; os metadados estão vazios. Os indícios:

1. **Grade de 12,5 m.** Os polígonos da hipsometria e a declividade seguem células de 12,5 m, o espaçamento do relevo que acompanha o ALOS PALSAR RTC, da Alaska Satellite Facility (ASF).
2. **A ASF converte esse relevo para altura elipsoidal.** O guia do produto diz isso na p. 6. Fora dos Estados Unidos, a fonte é o SRTM de 30 m, com altitude EGM96.
3. **A foz não fecha de outro jeito.** O SRTM foi medido de 11 a 22 de fevereiro de 2000, com a régua entre 21,73 e 22,29 m, ou seja, 14,9 a 15,5 m de altitude. A hipsometria tem 0,70 km² com valores de 5 a 14 m, que estariam debaixo do rio se fossem altitude.

O catálogo do projeto (`analysis/09_auditoria_iso19115_e_linhagem.py`) informa "EGM96/EGM2008" e "raster 30 m" para essa camada. Os indícios contradizem os dois.

### Os 16,0 m de diferença para o ANADEM
A ondulação geoidal explica **11,9 m**. Sobram cerca de **4 m** sem explicação confirmada. O valor é da ordem do erro do próprio ANADEM (4,50 m, com diferença média de 1,67 m no Amazonas). Por isso, **não se deve somar 16 m às cotas**: seria ajustar um modelo impreciso a outro.

Pelo ANADEM, só 5 domicílios ficariam abaixo da cheia de 2021 (0 a 403 com a folga). No ponto de São Jorge medido pelo SGB (20,62 m), o ANADEM marca 20,97 m. É um bom sinal, mas é um ponto só.

## Proposta de correção
**1. Trocar a regra por uma mancha oficial (recomendado).** O SGB publicou os arquivos vetoriais da mancha da cheia de 2021 (ZIP de 857,6 KB). O setor seria ativado quando a régua passar do limiar **e** ele tocar a mancha, com o texto "área alcançada pela cheia de 2021 (30,02 m)". Isso dispensa comparar cotas. Limite: a mancha vale para 30,02 m; em 27,50 m, mostra área a mais.

**2. Até lá, retirar `cota_setor <= cota_g`** e apresentar o Rio Negro só como nível e limiar oficial, sem listar setores por cota.

**3. Corrigir os rótulos.** Trocar "altitude" por "cota da hipsometria (referência vertical não confirmada)" no Hub, nos laudos e nas exportações, e ajustar o catálogo. Os valores gravados não mudam.

**4. Perguntar à autora da hipsometria** de onde veio o relevo. Um arquivo com nome `AP_..._RT1.dem.tif` ou `AP_..._RT2.dem.tif` confirmaria o ALOS PALSAR.

Não recomendo gravar cotas "corrigidas": a soma de 11,9 m resolve a referência, mas não o erro do relevo.

## Texto sugerido para a dissertação
> As leituras da régua do Porto de Manaus (estação 14990000) seguem um sistema de cotas arbitrárias, cujo zero corresponde à altitude de -6,83 m (ALVES; SOTÉRIO; DIAS, 2021). A hipsometria utilizada não tem referência vertical documentada, e há indícios de que expresse alturas elipsoidais. Por isso, o nível do Rio Negro não foi comparado com as cotas do terreno para estimar domicílios inundados.

A última frase só vale depois de aplicada a proposta 1 ou 2.

## O que não foi confirmado
- **Ondulação pelo modelo oficial brasileiro.** O valor de -11,9 m vem dos modelos globais EGM96 (-11,88 m) e EGM2008 (-11,97 m), pela calculadora GeographicLib, no ponto 3,06° S 59,97° O. O modelo do IBGE é o hgeoHNOR2020; a página da estação Manaus no IBGE não respondeu. Para o texto final, calcular no serviço do IBGE. Espera-se diferença pequena, mas ela não foi medida.
- **Conteúdo do ZIP da mancha de 2021.** Não foi baixado; o formato e os termos de uso precisam ser conferidos.
- **Curvas de nível municipais.** O próprio SGB relata inconsistências nas curvas de 2017 e apoiou parte da mancha em ortofotos e campo.

## Referências
Acesso em 21 dez. 2026. Conferir a formatação com a norma do programa.

### Oficiais
- AGÊNCIA NACIONAL DE ÁGUAS E SANEAMENTO BÁSICO (ANA). **Série histórica de cotas**: estação 14990000, Manaus, fevereiro de 2000, dados consistidos. Disponível em: http://telemetriaws1.ana.gov.br/ServiceANA.asmx.
- AGÊNCIA NACIONAL DE ÁGUAS E SANEAMENTO BÁSICO (ANA). **Nota Técnica nº 3/2025/CCOGI/SHE**: ANADEM – Modelo Digital de Terreno da ANA. Brasília: ANA, 2025. *(Fonte do erro do ANADEM; valores citados a partir de `docs/08_HAND_ANADEM_ANTES_E_DEPOIS.md`, na branch do HAND.)*
- ALVES, L. G. S.; SOTÉRIO, P. W.; DIAS, F. L. **Relatório para estabelecimento de cotas de referência para alerta hidrológico em municípios da Amazônia Ocidental**. Manaus: CPRM, jan. 2021. Disponível em: https://rigeo.sgb.gov.br/handle/doc/22012.
- INSTITUTO BRASILEIRO DE GEOGRAFIA E ESTATÍSTICA (IBGE). **Modelo hgeoHNOR2020 para conversão de altitudes geométricas em altitudes normais**. Rio de Janeiro: IBGE. (Relatórios Metodológicos, v. 47). Disponível em: https://biblioteca.ibge.gov.br/visualizacao/livros/liv101841.pdf. *(Completar o ano pela ficha catalográfica.)*
- SERVIÇO GEOLÓGICO DO BRASIL – CPRM; AMAZONAS. Secretaria do Meio Ambiente. **Nota explicativa da delimitação da mancha de inundação do rio Negro na zona urbana de Manaus (AM)**. Manaus: CPRM, 2021. Disponível em: https://rigeo.sgb.gov.br/handle/doc/23747.

### Técnicas
- ALASKA SATELLITE FACILITY (ASF). **ASF radiometrically terrain corrected ALOS PALSAR products**: product guide. Revision 1.2. 2015. p. 5-6. Disponível em: https://asf.alaska.edu/wp-content/uploads/2019/03/rtc_product_guide_v1.2.pdf.
- GEOGRAPHICLIB. **GeoidEval**, versão 2.5.2. Disponível em: https://geographiclib.sourceforge.io/cgi-bin/GeoidEval.
