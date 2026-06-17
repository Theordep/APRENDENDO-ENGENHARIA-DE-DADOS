# 03 — Stack e Ferramentas

Stack proposta para o **EntregaSATC**, separada por responsabilidade.

> **Ambiente:** Ubuntu WSL2 no Cursor — **sem Docker Desktop**.  
> Instalação passo a passo: [09 — Ambiente WSL](./09-ambiente-wsl-instalacao.md)

---

## Visão geral

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         CAMADA DE ORIGEM                                │
│  PostgreSQL 16 (Docker no WSL)  +  Faker  +  SQLAlchemy/psycopg2        │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      ORQUESTRAÇÃO                                       │
│  Apache Airflow via Astro CLI (Docker no WSL)                           │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      DATA LAKE (Medalhão)                               │
│  MinIO (Object Storage)  +  Delta Lake  +  PySpark                      │
│  landing-zone │ bronze │ silver │ gold                                  │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      CONSUMO / VISUALIZAÇÃO                             │
│  Metabase ou Power BI  ←  Gold (Delta) ou Postgres espelho              │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
┌─────────────────────────────────────────────────────────────────────────┐
│                      ENGENHARIA DE SOFTWARE                             │
│  Git/GitHub  │  UV  │  Pytest  │  MkDocs  │  Ruff                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Stack por camada

### 1. Origem (OLTP)

| Ferramenta | Versão alvo | Função | Status |
|------------|-------------|--------|--------|
| PostgreSQL | 16 | Banco transacional origem | [ ] |
| Docker Engine (WSL) | CE no Ubuntu | Containers sem Docker Desktop | [ ] |
| Docker Compose | plugin | Subir Postgres + MinIO | [ ] |
| Faker | 24+ | Gerar massa de dados | [ ] |
| SQLAlchemy | 2.x | ORM / bulk insert | [ ] |
| psycopg2-binary | — | Driver PostgreSQL | [ ] |

### 2. Ingestão e Lake

| Ferramenta | Versão alvo | Função | Status |
|------------|-------------|--------|--------|
| MinIO | RELEASE.2025+ | Object storage S3-compatible | [ ] |
| Apache Spark | 3.5.x | Motor de transformação | [ ] |
| PySpark | — | API Python do Spark | [ ] |
| Delta Lake | 3.x | Formato Bronze/Silver/Gold | [ ] |
| pandas | — | Apoio na extração (opcional) | [ ] |

### 3. Orquestração

| Ferramenta | Função | Status |
|------------|--------|--------|
| Astro CLI | Airflow local em Docker | [ ] |
| DAGs Python | Encadear Landing→Bronze→Silver→Gold | [ ] |

> **Não usar:** cron, Task Scheduler Windows.

### 4. Modelagem e consumo

| Ferramenta | Função | Status |
|------------|--------|--------|
| Kimball (dimensional) | Modelo Gold | [ ] |
| Metabase **ou** Power BI | Dashboard One Page | [ ] decidindo |
| DuckDB (opcional) | Consultas exploratórias nos arquivos | [ ] |

### 5. DevOps e documentação

| Ferramenta | Função | Status |
|------------|--------|--------|
| Git / GitHub | Versionamento + Issues + PRs | [ ] |
| **UV** | Dependências Python | [x] decisão fechada — doc `10` |
| MkDocs | Documentação web | [ ] |
| Pytest | Testes | [ ] |
| dbdiagram.io | Diagrama ER | [ ] |

---

## Infraestrutura Docker (serviços)

| Container | Porta host | Variáveis principais |
|-----------|------------|----------------------|
| `postgres` | 5432 | `POSTGRES_DB=entregasatc` |
| `minio` | 9000, 9001 | access key / secret key |
| `airflow` (Astro) | 8080 | via Astro CLI |
| `metabase` (opcional) | 3000 | aponta para Postgres consumo |

---

## Buckets MinIO

| Bucket | Camada Medalhão | Conteúdo |
|--------|-----------------|----------|
| `landing-zone` | Landing | CSV bruto por tabela |
| `bronze` | Bronze | Delta Lake (cópia imutável) |
| `silver` | Silver | Delta Lake (limpo, padronizado) |
| `gold` | Gold | Delta Lake (dimensional) |

Estrutura sugerida de path:

```
s3://landing-zone/postgres/pedidos/2025/06/10/pedidos.csv
s3://bronze/postgres/pedidos/
s3://silver/pedidos/
s3://gold/dim_cliente/
s3://gold/fato_pedidos/
```

---

## Dependências Python previstas (`pyproject.toml`)

```toml
# Produção
faker
sqlalchemy
psycopg2-binary
pyspark
delta-spark
pandas

# Desenvolvimento
pytest
mkdocs
mkdocs-material
ruff
```

---

## Referências dos trabalhos anteriores

| Trabalho | O que reutilizar |
|----------|------------------|
| Trabalho 1 | Spark + Delta + Iceberg (conceitos Delta) |
| Trabalho 2 | Spark + MinIO + extração SQL → Landing → Bronze |
| Trabalho 3 | Medalhão completo + Jobs encadeadas |
| Template SATC | Estrutura de pastas, README, MkDocs |

---

## Próximo documento

→ [04 — Arquitetura do pipeline](./04-arquitetura-pipeline.md)
