# Aba "Propostas": IVA por microbacia

## Objetivo
Dar à banca propostas de mitigação apoiadas em um método publicado. O SIGWEB aplica a **metodologia** do IVA (Amaral e Wachholz, Revista TCE/AM, v.1 n.2, 2026) aos **seus próprios dados**. Os valores publicados no artigo não aparecem na tela.

## Fora do escopo
- Análise de solo (exige coleta e laboratório).
- Indicação de espécies arbóreas (fase posterior, depende de fonte oficial).
- Projeto de obra, viabilidade de telhado verde, delimitação de APP ou previsão de inundação.

## Abordagens consideradas
1. **Aba dentro de Modelos (escolhida, decisão minha a confirmar).** Modelos já reúne resultados exploratórios e o menu do celular está cheio.
2. Item novo no menu: mais visível, mas aperta o rodapé no celular.
3. Cálculo ao vivo no servidor: sem ganho, pois os dados não mudam no dia a dia.

## Cálculo
Script novo em `analysis/`, que grava um GeoJSON e um resumo JSON em `data/products/` e copia para `frontend/sigweb-dashboard/public/data/`.

| Item | Regra |
|---|---|
| Unidades | 161 microbacias (`BHM_microbacias.tif`), recortadas pelo limite da bacia do projeto |
| V | fração dos pixels válidos com NDVI < 0,30; Sentinel-2 L2A de 04/08/2025 (`S2B_20MRB_20250804_0_L2A`, B04, B08, SCL; 10 m) |
| P | fração da área a até 100 m de `rede_drenagem.gpkg` |
| S | média de min(declividade% / 45, 1); Horn 3x3 em 30 m, sobre o relevo do projeto (ALOS PALSAR, via `BHM_Hipsometria.shp`) |
| IVA | (V + P + S) / 3 |
| Elegibilidade | área ≥ 0,01 km², ≥ 9 células de 30 m, cobertura de NDVI e relevo ≥ 80% |
| Classes | baixo < 1/3; intermediário < 2/3; elevado ≥ 2/3 |
| Sensibilidade | pesos 50/25/25, 25/50/25, 25/25/50 e 50/50/0; marcar se a classe da unidade muda |

Diferenças em relação ao artigo, declaradas na tela: sensor (Sentinel-2 em vez de PlanetScope) e relevo usado direto do MDE, sem interpolar curvas de nível.

Ensaio já feito: 93 unidades elegíveis, IVA de 0,203 a 0,532, 17 baixas, 76 intermediárias, nenhuma elevada.

## Tela
- Modelos passa a ter duas abas: "Exposição" (a atual) e "Propostas".
- Mapa: microbacias coloridas pelo IVA; sem nota em cinza.
- Ao clicar: V, P, S, IVA, classe, se a classe é estável e as sugestões.
- Selo de exploratório e citação do artigo como fonte do **método**.

## Sugestões
Hipóteses a verificar em campo. **Não vêm do artigo** e a tela diz isso. "Alto" = terço superior entre as unidades com nota (comparação relativa, não um limite absoluto).

| Condição | Sugestão |
|---|---|
| V alto | arborização, jardins e telhados verdes, piso permeável |
| V alto e P alto | recuperação de margem ou área degradada |
| S alto | plantio para conter erosão |
| Nenhuma | sem sugestão específica |

Esta tabela precisa do aval de quem assina o artigo.

## Testes
Teste novo em `tests/`: 161 unidades, IVA entre 0 e 1, unidades sem nota sem IVA, sugestões coerentes com V, P e S. Mais lint e build do front.

## Cuidados
- `data/raw/Adrielle_Dados` não está no Git: o script roda só na máquina que tem os arquivos.
- Antes de publicar, consultar `docs/checklist-seguranca.md`.
- Base: ramo `modelos-exploratorios`; trabalho no ramo `iva-propostas`, em cópia separada.
