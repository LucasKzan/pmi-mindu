# Complemento SIGWEB Mindu para QGIS

Disponibiliza a metodologia do SIGWEB para outras sub-bacias hidrográficas e reúne os dados de referência do Igarapé do Mindu. Testado no QGIS 3.44 para Windows.

| Função | O que faz |
|---|---|
| **Calcular HAND** | Do relevo e do limite da bacia, gera o raster HAND, a drenagem, a mancha suscetível e a tabela de área por setor |
| **Medir exposição** | Cruza uma mancha com bairros e domicílios e mostra quanto e quantos estão dentro |
| **Painel do Mindu** | Abre as camadas e os três modelos exploratórios com as cores do site (sem internet) e mostra a cota do Rio Negro e a chuva (com internet) |

> O HAND indica suscetibilidade do terreno. Não é profundidade, probabilidade nem previsão de alagamento, e não substitui a Defesa Civil (199).

## Instalação
1. Gerar o pacote ZIP por meio de `python qgis/empacotar.py` (saída em `qgis/dist/sigweb_mindu.zip`).
2. No QGIS, acessar **Complementos > Gerenciar e Instalar Complementos > Instalar a partir do ZIP**.
3. Abrir o painel pelo ícone correspondente; as ferramentas também ficam disponíveis na Caixa de Ferramentas de Processamento, em **SIGWEB**.

As camadas são copiadas para `sigweb_mindu_dados/`, no perfil do QGIS, e continuam lá depois de desinstalar, para os projetos salvos não perderem as camadas. Se os dados mudarem, aumente `version` em `metadata.txt`; sem isso, a cópia antiga continua em uso.

## Modelos exploratórios
O painel também abre a exposição por setor do censo, o IVA por microbacia e a suscetibilidade relativa a deslizamento, todos desmarcados ao abrir. São resultados exploratórios: não indicam o risco de cada casa nem são previsão. Cada feição leva `natureza`, `fonte` e `gerado_em_utc`. O método e os limites estão em [`../docs/10_MODELOS_EXPLORATORIOS.md`](../docs/10_MODELOS_EXPLORATORIOS.md).

Para ver melhor as cores de um modelo, abra um por vez e desligue os setores de risco.

## Usar em outra bacia
- O relevo deve estar em metros e cobrir a bacia com sobra. O ANADEM (ANA/UFRGS, 30 m) atende o Brasil: https://www.ufrgs.br/hge/download-anadem/
- O recorte pode ter até 5 milhões de células, cerca de 4.500 km² em 30 m.
- O limiar de drenagem (10 ha) e o corte (4 m) são os de referência no Mindu. Em outra bacia, compare a drenagem calculada com a rede mapeada antes de adotá-los.

## Conferência com o Mindu
O cálculo foi reescrito só com `numpy`, porque o `pyflwdir`, usado na pesquisa, não vem com o QGIS. Sobre o mesmo relevo ANADEM, nas nove configurações (limiares de 5, 10 e 20 ha; cortes de 2, 4 e 6 m) e nos três setores, em comparação com `hand_anadem.json`:

| Comparação | Maior diferença de área |
|---|---|
| Só o cálculo, com a mesma área de célula (UTM) | 0,69% |
| Plugin completo, com a área medida no elipsoide | 1,64% (5 ha e 2 m, Alto Curso) |

Na referência (10 ha e 4 m), o plugin dá 2.027 ha, contra 2.047 ha. No elipsoide a célula é 0,18% menor do que em UTM, e o limiar de 10 ha passa de 112 para 113 células. A folga ao redor da bacia (1,5 a 2 km) não mudou o resultado.

Domicílios na mancha de referência: 8.957 pelo plugin, contra 9.016 na pesquisa, sobre os 15.372 do levantamento (CNEFE/IBGE 2022, espécies 1 e 2).

**Os números do plugin não substituem os da dissertação.** Por decisão dos autores, que aguarda o orientador, o HAND principal do SIGWEB é o publicado pela ANA: 1.540 ha e 8.367 domicílios até 4 m. O cálculo do plugin equivale ao da pesquisa, usado como análise de sensibilidade.

## Testar
```powershell
python -m unittest tests.test_plugin_hand
python qgis/empacotar.py
& "C:\Program Files\QGIS 3.44.15\bin\python-qgis-ltr.bat" qgis\testar_no_qgis.py
```

## Antes de publicar no repositório oficial do QGIS
Falta escolher uma licença compatível com a GPL, com acordo dos dois autores, e preencher o `email` em `metadata.txt`, que fica visível para quem instala.
