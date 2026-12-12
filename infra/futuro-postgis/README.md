# PostgreSQL/PostGIS (planejado, NÃO usado hoje)

A API atual usa SQLite. Estes arquivos são o ponto de partida para uma migração futura e **não são carregados pelo sistema**.

Antes de usar, a API precisa ser adaptada: o código tem `PRAGMA`, `AUTOINCREMENT`, `INSERT OR IGNORE` e `lastrowid`, que são específicos do SQLite.

```powershell
$env:POSTGRES_PASSWORD = "<defina uma senha forte>"
docker compose up -d
```