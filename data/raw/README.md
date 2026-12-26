# Dados brutos (data/raw)

Esta pasta guarda os **originais preservados**, nunca alterados pelo sistema.

| Pasta | No Git? | Origem |
|---|---|---|
| `AM_bairros_CD2022/` | sim | IBGE, Censo 2022 (dado público) |
| `Adrielle_Dados/` | **não** | acervo de Adrielly Amaral (camadas da bacia, SGB/CPRM, domicílios, rasters) |
| `bacia_mindu/` | **não** | delimitação oficial da sub-bacia |
| `anadem/` | não | relevo ANADEM e HAND da ANA, recortados (`python analysis/15_hand_anadem.py --baixar --baixar-hand-ana`) |
| `mapbiomas_gee/` | não | MapBiomas Coleção 10, recortes de 1985 e de 2000 a 2024 (`analysis/gee/02_mapbiomas_mindu.js`) |
| demais subpastas | não | ficam vazias até o download manual (ver `docs/05_CRONOGRAMA_ATUALIZACAO_FONTES_E_METADADOS.md`) |

## Como obter os arquivos que não estão no Git
Peça aos autores (Adrielly Amaral e Lucas Kzan) e copie para as pastas acima, mantendo os nomes.

## Como conferir se um arquivo é o original
`MANIFESTO_SHA256.txt` lista o SHA-256 e o tamanho de cada arquivo. Em PowerShell:

```powershell
Get-FileHash data\raw\bacia_mindu\Delimitacao_Mindu_sem_buracos.shp -Algorithm SHA256
```

O resultado deve ser igual ao da linha correspondente do manifesto.

A API publicada **não** precisa desta pasta: usa só `data/processed`, `data/products` e `frontend/sigweb-dashboard/public/data`. Ela serve apenas para refazer as análises em `analysis/`.