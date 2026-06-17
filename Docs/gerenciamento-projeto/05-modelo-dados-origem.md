# 05 — Modelo de Dados — Origem (OLTP)

Banco: **PostgreSQL**  
Database: `entregasatc`  
Finalidade: simular sistema transacional do app **EntregaSATC**.

> DDL completo: [sql/ddl_origem_postgresql.sql](./sql/ddl_origem_postgresql.sql)

---

## Diagrama ER (texto)

```
categorias_restaurante (1) ──< (N) restaurantes (1) ──< (N) cardapio
                                      │
zonas_entrega (1) ────────────────────┤
                                      │
clientes (1) ──< (N) enderecos_cliente
    │
    └──< (N) pedidos (N) >── (1) restaurantes
              │
              ├──< (N) itens_pedido (N) >── (1) cardapio
              ├──< (1) pagamentos
              ├──< (0..1) avaliacoes
              ├── (N) >── (1) entregadores
              └── (N) >── (0..1) cupons
```

---

## Inventário de tabelas (12 tabelas)

| # | Tabela | Tipo | Linhas alvo | Descrição |
|---|--------|------|-------------|-----------|
| 1 | `categorias_restaurante` | Dimensão | ~10 | Pizza, japonesa, lanches… |
| 2 | `zonas_entrega` | Dimensão | ~20 | Bairros/regiões de entrega |
| 3 | `restaurantes` | Dimensão | ~50 | Parceiros cadastrados |
| 4 | `cardapio` | Dimensão | ~300 | Itens do menu |
| 5 | `clientes` | Dimensão | ~800 | Usuários do app |
| 6 | `enderecos_cliente` | Dimensão | ~1.200 | Endereços (histórico para SCD 2) |
| 7 | `entregadores` | Dimensão | ~100 | Motoboys |
| 8 | `cupons` | Dimensão | ~30 | Códigos promocionais |
| 9 | `pedidos` | **Fato operacional** | **≥ 12.000** | Pedidos realizados |
| 10 | `itens_pedido` | Detalhe | **≥ 25.000** | Itens de cada pedido |
| 11 | `pagamentos` | Detalhe | ~12.000 | Pagamento do pedido |
| 12 | `avaliacoes` | Detalhe | ~10.000 | Notas de restaurante/entrega |

**Total: 12 tabelas** ✓ (requisito: mínimo 10)

---

## Tabela `pedidos` (central)

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| `id_pedido` | BIGSERIAL PK | Identificador |
| `id_cliente` | INT FK | Cliente |
| `id_restaurante` | INT FK | Restaurante |
| `id_entregador` | INT FK | Entregador |
| `id_cupom` | INT FK NULL | Cupom aplicado |
| `data_pedido` | TIMESTAMP | Data/hora do pedido (**3 anos**) |
| `data_entrega` | TIMESTAMP NULL | Data/hora da entrega |
| `status` | VARCHAR(20) | ENTREGUE, CANCELADO, EM_TRANSITO |
| `valor_itens` | DECIMAL(10,2) | Soma dos itens |
| `taxa_entrega` | DECIMAL(10,2) | Taxa de entrega |
| `desconto` | DECIMAL(10,2) | Desconto do cupom |
| `valor_total` | DECIMAL(10,2) | Valor final |
| `tempo_entrega_min` | INT NULL | Minutos até entrega |

---

## Distribuição temporal (3 anos)

| Período | % dos pedidos | Motivo |
|---------|---------------|--------|
| 2023 | ~30% | Histórico |
| 2024 | ~35% | Histórico |
| 2025 | ~25% | Ano corrente |
| 2026 (YTD) | ~10% | Dados recentes para demo incremental |

- [ ] Script seed implementa essa distribuição
- [ ] Validado com `SELECT EXTRACT(YEAR FROM data_pedido), COUNT(*) FROM pedidos GROUP BY 1`

---

## Geração de dados (não é INSERT manual)

O script `scripts/seed_database.py` deve:

1. Executar o DDL (`sql/ddl_origem_postgresql.sql`)
2. Popular tabelas dimensão (lotes pequenos)
3. Gerar `pedidos` em loop com **bulk insert** (Faker)
4. Derivar `itens_pedido`, `pagamentos`, `avaliacoes` dos pedidos
5. Imprimir relatório de contagem por tabela

```bash
# Comando previsto
docker compose up -d postgres
uv run python scripts/seed_database.py
```

- [ ] DDL criado
- [ ] Script seed criado
- [ ] Validação de volumes (≥ 10k em `pedidos` e `itens_pedido`)
- [ ] Validação de 3 anos de datas

---

## Campos importantes para o pipeline downstream

| Origem | Uso na Silver/Gold |
|--------|-------------------|
| `pedidos.data_pedido` | Particionamento + checkpoint |
| `pedidos.valor_total` | Métrica na fato |
| `pedidos.tempo_entrega_min` | KPI dashboard |
| `pedidos.status` | KPI taxa de cancelamento |
| `enderecos_cliente` | SCD 2 em `dim_cliente` |
| `restaurantes.taxa_comissao` | SCD 2 em `dim_restaurante` |
| `avaliacoes.nota` | Métrica nota média |

---

## Diagrama ER (ferramenta externa)

Criar em [dbdiagram.io](https://dbdiagram.io) e exportar para:

```
assets/diagramas/er-origem-entregasatc.png
```

- [ ] Diagrama criado no dbdiagram
- [ ] Exportado para `assets/diagramas/`

---

## Próximo documento

→ [06 — Modelo dimensional Gold](./06-modelo-dimensional-gold.md)
