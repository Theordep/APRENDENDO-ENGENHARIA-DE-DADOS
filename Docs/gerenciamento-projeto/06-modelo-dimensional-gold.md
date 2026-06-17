# 06 — Modelo Dimensional — Camada Gold

Abordagem: **Ralph Kimball (Star Schema)**  
Formato físico: **Delta Lake** no bucket `gold` do MinIO.

> DDL de referência: [sql/ddl_gold_referencia.sql](./sql/ddl_gold_referencia.sql)

---

## Diagrama estrela

```
                    dim_tempo
                        │
                        │
    dim_cliente ────────┼──────── dim_restaurante
    (SCD 2)             │              (SCD 2)
                        │
                   fato_pedidos  ◄── checkpoint incremental
                        │
            ┌───────────┴───────────┐
            │                       │
    dim_entregador           dim_pagamento
```

---

## Tabela fato

### `fato_pedidos`

Grão (granularidade): **1 linha = 1 pedido**

| Coluna | Tipo | Origem | Descrição |
|--------|------|--------|-----------|
| `sk_fato_pedido` | BIGINT | gerado | Surrogate key da fato |
| `nk_pedido` | BIGINT | `pedidos.id_pedido` | Natural key |
| `sk_tempo` | INT | `dim_tempo` | FK dimensão tempo |
| `sk_cliente` | INT | `dim_cliente` | FK (versão SCD 2 vigente) |
| `sk_restaurante` | INT | `dim_restaurante` | FK (versão SCD 2 vigente) |
| `sk_entregador` | INT | `dim_entregador` | FK |
| `sk_pagamento` | INT | `dim_pagamento` | FK |
| `qtd_itens` | INT | calculado | Itens do pedido |
| `valor_itens` | DECIMAL | `pedidos` | Valor dos itens |
| `taxa_entrega` | DECIMAL | `pedidos` | Taxa |
| `desconto` | DECIMAL | `pedidos` | Desconto |
| `valor_total` | DECIMAL | `pedidos` | **Métrica principal** |
| `tempo_entrega_min` | INT | `pedidos` | **KPI** |
| `nota_avaliacao` | DECIMAL | `avaliacoes` | **Métrica** |
| `flag_cancelado` | BOOLEAN | `pedidos.status` | Para KPI cancelamento |

---

## Dimensões

### `dim_tempo`

Dimensão conforme Kimball (calendário).

| Coluna | Exemplo |
|--------|---------|
| `sk_tempo` | 20250610 |
| `data` | 2025-06-10 |
| `ano` | 2025 |
| `mes` | 6 |
| `nome_mes` | junho |
| `dia` | 10 |
| `nome_dia_semana` | terça-feira |
| `trimestre` | 2 |
| `semestre` | 1 |

- [ ] Gerada por script (range 2023–2026)
- [ ] Gravada em Delta no bucket `gold`

### `dim_cliente` — SCD Tipo 2

| Coluna | Descrição |
|--------|-----------|
| `sk_cliente` | Surrogate key (muda a cada versão) |
| `nk_cliente` | `clientes.id_cliente` |
| `nome` | Nome do cliente |
| `email` | E-mail |
| `cidade` | Cidade do endereço vigente |
| `bairro` | Bairro |
| `dt_inicio` | Início da vigência |
| `dt_fim` | Fim da vigência (`9999-12-31` se atual) |
| `flag_atual` | `true` se registro vigente |

**Atributos rastreados (SCD 2):** `cidade`, `bairro`, `logradouro`

- [ ] Lógica SCD 2 implementada no PySpark
- [ ] Testado com alteração simulada de endereço

### `dim_restaurante` — SCD Tipo 2

| Coluna | Descrição |
|--------|-----------|
| `sk_restaurante` | Surrogate key |
| `nk_restaurante` | `restaurantes.id_restaurante` |
| `nome` | Nome fantasia |
| `categoria` | Categoria culinária |
| `taxa_comissao` | % comissão (**rastreado SCD 2**) |
| `status` | ATIVO / INATIVO (**rastreado SCD 2**) |
| `dt_inicio` | Início vigência |
| `dt_fim` | Fim vigência |
| `flag_atual` | Registro atual |

- [ ] Lógica SCD 2 implementada

### `dim_entregador`

| Coluna | Descrição |
|--------|-----------|
| `sk_entregador` | Surrogate key |
| `nk_entregador` | Natural key |
| `nome` | Nome |
| `veiculo` | MOTO, BICICLETA, CARRO |
| `zona` | Zona de atuação |

- [ ] Implementada (SCD 1 ou tipo 1 — sem histórico)

### `dim_pagamento`

| Coluna | Descrição |
|--------|-----------|
| `sk_pagamento` | Surrogate key |
| `forma_pagamento` | PIX, CARTAO, DINHEIRO |
| `status_pagamento` | APROVADO, PENDENTE, ESTORNADO |

- [ ] Implementada

---

## Checkpoint — carga incremental da fato

### Tabela `checkpoint_fato_pedidos`

| Coluna | Descrição |
|--------|-----------|
| `nome_processo` | `fato_pedidos` |
| `ultima_data_processada` | Última `data_pedido` carregada |
| `ultimo_id_processado` | Último `id_pedido` (desempate) |
| `atualizado_em` | Timestamp da última execução |

### Fluxo incremental

```
1. Ler checkpoint → ultima_data
2. Filtrar pedidos Silver onde data_pedido > ultima_data
3. Resolver SKs das dimensões (flag_atual = true)
4. Inserir novos registros em fato_pedidos (append)
5. Atualizar checkpoint
```

- [ ] Tabela checkpoint criada
- [ ] Segunda execução do pipeline carrega só pedidos novos
- [ ] Demonstração preparada para A3

---

## Mapeamento Origem → Gold

| Gold | Origem Silver |
|------|---------------|
| `fato_pedidos` | `pedidos` + `itens_pedido` + `avaliacoes` |
| `dim_cliente` | `clientes` + `enderecos_cliente` |
| `dim_restaurante` | `restaurantes` + `categorias_restaurante` |
| `dim_entregador` | `entregadores` + `zonas_entrega` |
| `dim_pagamento` | `pagamentos` |
| `dim_tempo` | gerada a partir de `pedidos.data_pedido` |

---

## Paths Delta no MinIO

```
s3://gold/dim_tempo/
s3://gold/dim_cliente/
s3://gold/dim_restaurante/
s3://gold/dim_entregador/
s3://gold/dim_pagamento/
s3://gold/fato_pedidos/
s3://gold/checkpoint_fato_pedidos/
```

---

## Próximo documento

→ [07 — Dashboard KPIs e métricas](./07-dashboard-kpis-metricas.md)
