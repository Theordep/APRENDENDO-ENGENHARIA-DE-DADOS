# Arquitetura

```mermaid
flowchart LR
    PG[(PostgreSQL OLTP)] --> L[Landing CSV]
    L --> B[Bronze Delta]
    B --> S[Silver Delta]
    S --> G[Gold Dimensional]
    G --> MB[Metabase]
    AF[Airflow] -.-> L
    AF -.-> B
    AF -.-> S
    AF -.-> G
```

## Medalhão

| Camada | Formato | Descrição |
|--------|---------|-----------|
| Landing | CSV | Cópia bruta das 12 tabelas |
| Bronze | Delta | Histórico imutável + metadados |
| Silver | Delta | Data quality e padronização |
| Gold | Delta | Kimball: fatos + dimensões |

## SCD e incremental

- **SCD tipo 2:** `dim_cliente`, `dim_restaurante`
- **Checkpoint:** `checkpoint_fato_pedidos` na Gold
