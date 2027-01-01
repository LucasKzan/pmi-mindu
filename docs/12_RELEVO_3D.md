# Relevo 3D: direção e acumulação de fluxo

Tela **Relevo 3D** (menu lateral, `?tela=relevo3d`). Representa o escoamento superficial preferencial condicionado pelo relevo da sub-bacia. **Não constitui simulação de inundação**: não incorpora precipitação, vazão, profundidade nem duração do evento.

## Dados
| Camada | Origem |
|---|---|
| Altitude | ANADEM v1, 30 m, ANA e UFRGS, CC BY 4.0 (referência vertical EGM2008) |
| Declividade | Calculada do ANADEM, método de Horn, em % |
| Direção e acumulação de fluxo | Cálculo próprio em oito direções (D8) |
| Terreno até a cota | HAND da ANA; as áreas exibidas são as mesmas do painel (`hand_anadem.json`) |
| Limite | `bacia_mindu_oficial.geojson` |

## Método
1. O fluxo é calculado no recorte com 2 km de folga e só depois cortado na bacia.
2. As depressões são preenchidas (Wang e Liu, 2006), com o código do plugin (`qgis/sigweb_mindu/hand.py`).
3. Cada célula escoa para o vizinho de **maior declividade**, descontada a distância. Nas áreas planas do preenchimento vale o caminho dele.
4. A acumulação é a área que escoa por cada célula. Os canais começam em 10 ha.

Para reprodução do processamento, consultar o cabeçalho de `analysis/20_relevo_3d.py`. O script interrompe a gravação caso a área calculada até 2, 4 ou 6 m divirja em mais de 1% dos valores publicados.

## Conferências
| Regra de direção | Células em diagonal | Canais a até 60 m da rede mapeada | Bacia na saída principal |
|---|---|---|---|
| Vizinho mais baixo | 83,4% | 89,1% | 97,8% |
| **Maior declividade (usada)** | **48,4%** | **89,2%** | **97,9%** |

- A regra do vizinho mais baixo favorece as diagonais, porque ignora que elas estão mais longe. Ela ainda é usada no **HAND próprio de conferência** (`analysis/15_hand_anadem.py`) e no plugin. O HAND principal, da ANA, não depende dela.
- Área até 2, 4 e 6 m nesta grade: 988, 1.538 e 2.031 ha. Publicado: 989, 1.540 e 2.033 ha.
- A rede mapeada também deriva de um modelo digital de elevação; portanto, a comparação avalia coerência metodológica, não acurácia em campo.

## Limites
- Erro vertical do ANADEM no Amazonas: 4,50 m. Célula de 30 m.
- Galerias, bueiros, canalizações e o represamento pelo Rio Negro não aparecem. Construções que ficaram no relevo podem desviar o fluxo.
- O exagero vertical (padrão 5x) e a velocidade da água são só visuais.

## Conferência no ArcGIS Pro (etapa posterior)
Com a extensão Spatial Analyst, sobre `anadem_v1_mindu.tif`: Fill, Flow Direction (D8) e Flow Accumulation. Comparar os canais e a área na saída, não célula a célula: o tratamento das áreas planas é diferente.

## Programas
Three.js r128 e OrbitControls (licença MIT), servidos pelo próprio site em `public/vendor/three/`. A cena foi adaptada do modelo "Mindu em 3D" dos autores.
