# 04 — Arquitetura do Pipeline

---

## Fluxo end-to-end

```mermaid
flowchart LR
    subgraph origem [Origem OLTP]
        PG[(PostgreSQL<br/>entregasatc)]
    end

    subgraph orch [Orquestração]
        AF[Airflow DAG]
    end

    subgraph minio [MinIO - Medalhão]
        L[landing-zone<br/>CSV]
        B[bronze<br/>Delta]
        S[silver<br/>Delta]
        G[gold<br/>Delta]
    end

    subgraph spark [Motor]
        PY[PySpark]
    end

    subgraph consumo [Consumo]
        DB2[(Postgres consumo<br/>opcional)]
        DASH[Dashboard<br/>One Page]
    end

    PG -->|1 extract| AF
    AF --> L
    L -->|2 bronze| PY
    PY --> B
    B -->|3 silver DQ| PY
    PY --> S
    S -->|4 gold dim| PY
    PY --> G
    G --> DB2
    G --> DASH
    DB2 --> DASH
```

---

## Responsabilidade por camada (Medalhão)

### Landing

| Item | Definição |
|------|-----------|
| **O quê** | Primeira cópia dos dados da origem |
| **Formato** | CSV (uma pasta por tabela) |
| **Transformação** | Nenhuma — dados brutos |
| **Quem acessa** | Engenheiro de dados |
| **Script** | `src/ingestion/extract_to_landing.py` |

- [ ] Implementado
- [ ] Orquestrado no Airflow

### Bronze

| Item | Definição |
|------|-----------|
| **O quê** | Cópia imutável com histórico completo |
| **Formato** | Delta Lake |
| **Transformação** | Conversão CSV → Delta; metadados de ingestão |
| **Particionamento** | Por `ano/mes/dia` da carga |
| **Script** | `src/bronze/landing_to_bronze.py` |

Colunas de metadados sugeridas:

- `_ingested_at` — timestamp da ingestão
- `_source_table` — nome da tabela origem
- `_source_file` — arquivo CSV de origem

- [ ] Implementado
- [ ] Orquestrado no Airflow

### Silver

| Item | Definição |
|------|-----------|
| **O quê** | Dados limpos, padronizados, sem duplicatas |
| **Formato** | Delta Lake |
| **Transformação** | Data quality, nomenclatura, tipos, nulos |
| **SCD** | Preparação para SCD 2 (histórico de alterações) |
| **Script** | `src/silver/bronze_to_silver.py` |

Regras de qualidade (exemplos):

- Remover pedidos com `valor_total <= 0`
- Padronizar status: `ENTREGUE`, `CANCELADO`, `EM_TRANSITO`
- Normalizar nomes de colunas para `snake_case`
- Deduplicar por chave de negócio + timestamp

- [ ] Implementado
- [ ] Orquestrado no Airflow

### Gold

| Item | Definição |
|------|-----------|
| **O quê** | Modelo dimensional para consumo analítico |
| **Formato** | Delta Lake |
| **Transformação** | Kimball: fatos + dimensões |
| **SCD 2** | `dim_cliente`, `dim_restaurante` |
| **Checkpoint** | `fato_pedidos` por `data_pedido` |
| **Script** | `src/gold/silver_to_gold.py` |

- [ ] Implementado
- [ ] Orquestrado no Airflow

---

## DAG Airflow (tarefas encadeadas)

```
dag_pipeline_entregasatc
│
├── task_seed_check          # valida se origem tem dados
├── task_extract_landing     # Postgres → CSV (landing-zone)
├── task_bronze              # Landing → Delta bronze
├── task_silver              # Bronze → Delta silver
├── task_gold                # Silver → Delta gold
└── task_refresh_dashboard   # opcional: refresh Metabase
```

Agendamento sugerido para demo: `@daily` ou trigger manual na apresentação.

- [ ] DAG criada
- [ ] Dependências entre tasks configuradas
- [ ] Teste de execução completa

---

## Carga incremental

### Dimensões — SCD Tipo 2

Quando um atributo rastreado muda (ex.: endereço do cliente):

1. Fechar registro atual (`dt_fim = hoje`, `flag_atual = false`)
2. Inserir novo registro (`dt_inicio = hoje`, `flag_atual = true`)
3. Manter mesma `nk_cliente`, nova `sk_cliente`

### Fato — Checkpoint

Tabela de controle (Delta ou Postgres):

```sql
-- Exemplo conceitual
CREATE TABLE checkpoint_fato_pedidos (
    ultima_data_processada DATE NOT NULL,
    ultimo_id_processado   BIGINT,
    atualizado_em          TIMESTAMP DEFAULT NOW()
);
```

Na carga incremental:

```python
# Pseudocódigo
ultima_data = ler_checkpoint()
novos_pedidos = pedidos.filter(col("data_pedido") > ultima_data)
# ... gravar na fato ...
atualizar_checkpoint(max(data_pedido))
```

- [ ] Tabela checkpoint criada
- [ ] Lógica SCD 2 em `dim_cliente`
- [ ] Lógica SCD 2 em `dim_restaurante`
- [ ] Demo de segunda carga preparada

---

## Próximo documento

→ [05 — Modelo de dados origem](./05-modelo-dados-origem.md)
