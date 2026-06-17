# Como Reproduzir

Ambiente: **Ubuntu WSL2** (sem Docker Desktop).

## 1. Pré-requisitos

Ver `Docs/gerenciamento-projeto/09-ambiente-wsl-instalacao.md`

## 2. Subir infra

```bash
source scripts/wsl-env.sh
echo pedroalmeida | sudo -S service docker start
dcompose up -d
bash scripts/create_minio_buckets.sh
```

## 3. Dados origem

```bash
uv sync
uv run python scripts/seed_database.py
```

## 4. Pipeline completo

```bash
uv run python scripts/run_pipeline.py
```

## 5. Dashboard

```bash
dcompose up -d metabase
# Acesse http://localhost:3000
```

## 6. Documentação local

```bash
uv run mkdocs serve
```

## 7. Demo incremental (A3)

```bash
uv run python scripts/seed_incremental.py 80
uv run python scripts/run_pipeline.py --incremental
```
