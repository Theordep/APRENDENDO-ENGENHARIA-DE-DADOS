# EntregaSATC

Pipeline analítico de um aplicativo fictício de **delivery de alimentos**.

## Objetivo

Coletar dados do PostgreSQL (OLTP), ingerir em um Data Lake com arquitetura **Medalhão** (MinIO + Delta Lake), transformar com **Apache Spark** e disponibilizar modelo **dimensional Kimball** para dashboard **Metabase**.

## Stack

| Camada | Tecnologia |
|--------|------------|
| Origem | PostgreSQL 16 |
| Lake | MinIO + Delta Lake |
| Transformação | PySpark 3.5 |
| Orquestração | Apache Airflow 2.9 |
| Dashboard | Metabase |
| Pacotes | UV + Python 3.12 |

## Fluxo

```
PostgreSQL → Landing (CSV) → Bronze (Delta) → Silver (Delta) → Gold (Dimensional) → Dashboard
```

Veja [Arquitetura](arquitetura.md) e [Como Reproduzir](reproducao.md).
