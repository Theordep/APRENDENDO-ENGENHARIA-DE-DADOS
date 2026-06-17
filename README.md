# EntregaSATC — Pipeline de Delivery

Trabalho final de **Engenharia de Dados**: pipeline analítico ponta a ponta de um app fictício de delivery de alimentos.

## Requisitos atendidos

- 12 tabelas origem, 12k+ pedidos, 3 anos de dados (Faker)
- Arquitetura **Medalhão** (Landing → Bronze → Silver → Gold)
- **Delta Lake** nas camadas Bronze/Silver/Gold
- **Apache Spark** (PySpark) para transformações
- **SCD tipo 2** + **checkpoint** incremental
- Orquestração **Airflow** (sem cron)
- Dashboard **Metabase** (4 KPIs + 2 métricas)
- **MkDocs** + documentação de gerenciamento

## Quick start (WSL)

```bash
cd /mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS
source scripts/wsl-env.sh
echo pedroalmeida | sudo -S service docker start
dcompose up -d postgres minio
bash scripts/create_minio_buckets.sh
uv sync
uv run python scripts/seed_database.py
uv run python scripts/run_pipeline.py
dcompose up -d metabase airflow
```

> **PostgreSQL:** use porta **5433** no host (`source scripts/wsl-env.sh` já configura). A porta 5432 do Windows conflita com o container Docker.

> **MinIO Console:** use **http://localhost:9091** (não 9001 — no Windows costuma haver outro MinIO vazio nas portas 9000/9001). Login: `minioadmin` / `minioadmin` → **Object Browser** → bucket → pasta `postgres/`. Buckets criados pelo `minio-init` no compose.

## URLs

| Serviço | URL |
|---------|-----|
| MinIO Console | http://localhost:9091 (login: `minioadmin` / `minioadmin`) |
| Airflow | http://localhost:8080 |
| Metabase | http://localhost:3001 |
| MkDocs local | `uv run mkdocs serve` → http://127.0.0.1:8000 |

## Estrutura

```
src/entregasatc/     # código do pipeline
scripts/             # seed, run_pipeline, utilitários
docker/              # compose, airflow, postgres-init
docs/                # MkDocs
Docs/gerenciamento-projeto/  # planejamento do trabalho
tests/
```

## Pipeline

```bash
uv run python scripts/run_pipeline.py              # completo
uv run python scripts/run_pipeline.py --step gold  # uma etapa
uv run python scripts/run_pipeline.py --incremental  # incremental
```

## Demo A3

```bash
uv run python scripts/seed_incremental.py 80
uv run python scripts/run_pipeline.py --incremental
```

## Documentação

- Planejamento: [Docs/gerenciamento-projeto/README.md](Docs/gerenciamento-projeto/README.md)
- MkDocs: [docs/index.md](docs/index.md)
