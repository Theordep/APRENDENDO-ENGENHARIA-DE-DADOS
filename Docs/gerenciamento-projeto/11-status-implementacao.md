# 11 — Status da Implementação

> Atualizado: 10/06/2026  
> **Git:** ainda não publicado (subir só no final).

---

## Concluído

### Ambiente WSL

- [x] Docker Engine no WSL (sem Docker Desktop)
- [x] OpenJDK 17, UV, Python 3.12
- [x] `scripts/wsl-env.sh` — **Postgres na porta 5433** (evita conflito com Postgres do Windows na 5432)

### Infra Docker

- [x] Postgres 16 + MinIO + Airflow + Metabase no `docker-compose.yml`
- [x] Buckets MinIO: `landing-zone`, `bronze`, `silver`, `gold`

### Banco origem

- [x] DDL + seed Faker: **12.000 pedidos**, 35.995 itens, 2023–2026

### Pipeline (PySpark + Delta)

- [x] Landing → Bronze → Silver → Gold → Export **validado no WSL**
- [x] SCD2 (`dim_cliente`, `dim_restaurante`) + checkpoint `fato_pedidos`
- [x] Export para schema `dashboard` + views `vw_kpis` e `vw_fato_analitico`
- [x] Sync MinIO via `docker mc` após cada camada (S3A do host WSL não lista buckets)

### Orquestração

- [x] DAG `pipeline_entregasatc` carregada no Airflow (sem erros de import)
- [x] Task **landing** executada com sucesso via Airflow
- [ ] Bronze/Silver/Gold via Airflow — bronze falhou (Spark no container; corrigido `SPARK_LOCAL_DIRS`)

### Dashboard

- [x] Metabase no ar em **http://localhost:3001** (porta 3000 ocupada no Windows)
- [x] Dados em `dashboard.*` no Postgres Docker — prontos para conectar no Metabase

### Incremental

- [x] `seed_incremental.py` — 50 pedidos inseridos (12.050 total)
- [ ] Gold incremental — requer reexecução isolada (`--step gold --incremental`)

---

## Comandos para reproduzir

```bash
source /mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS/scripts/wsl-env.sh
bash scripts/start-docker.sh
dcompose up -d postgres minio
bash scripts/create_minio_buckets.sh
uv sync
uv run python scripts/seed_database.py
uv run python scripts/run_pipeline.py
dcompose up -d airflow metabase
```

## Acessos

| Serviço | URL |
|---------|-----|
| PostgreSQL (host WSL) | `localhost:5433` |
| MinIO Console | http://localhost:9091 |
| Airflow | http://localhost:8080 |
| Metabase | http://localhost:3001 |

Credenciais: [credenciais-local.md](./credenciais-local.md)

