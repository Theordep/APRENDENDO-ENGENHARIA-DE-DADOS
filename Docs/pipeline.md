# Pipeline Medalhão

## Scripts

| Etapa | Módulo |
|-------|--------|
| Landing | `src/entregasatc/ingestion/landing.py` |
| Bronze | `src/entregasatc/bronze/bronze.py` |
| Silver | `src/entregasatc/silver/silver.py` |
| Gold | `src/entregasatc/gold/gold.py` |
| Export | `src/entregasatc/export/postgres.py` |

## Executar tudo

```bash
source scripts/wsl-env.sh
uv run python scripts/run_pipeline.py
```

## Carga incremental

```bash
uv run python scripts/seed_incremental.py 80
uv run python scripts/run_pipeline.py --incremental
```
