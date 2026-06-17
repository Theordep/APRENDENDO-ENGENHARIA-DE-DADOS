# 07 — Dashboard: KPIs e Métricas

Layout: **One Page View** (tudo em uma única tela)  
Fonte de dados: camada **Gold** (`fato_pedidos` + dimensões)

---

## Ferramenta (decisão pendente)

| Opção | Prós | Contras |
|-------|------|---------|
| **Metabase** (Docker) | Grátis, fácil, SQL direto | Visual menos corporativo |
| **Power BI** | Visual profissional | Setup Windows, licença |

- [ ] Ferramenta escolhida: _______________
- [ ] Conectado à Gold ou Postgres espelho

### Estratégia de conexão

**Opção A — Direto na Gold (Delta):**  
Power BI com conector ou export periódico.

**Opção B — Postgres espelho (recomendado para simplicidade):**  
Script final do pipeline grava views/tabelas em Postgres `entregasatc_consumo` para o dashboard ler via SQL.

- [ ] Estratégia definida

---

## Layout One Page (wireframe)

```
┌──────────────────────────────────────────────────────────────────────┐
│  EntregaSATC — Painel Operacional                    [Filtro: Ano ▼]│
├──────────────┬──────────────┬──────────────┬──────────────────────────┤
│  KPI 1       │  KPI 2       │  KPI 3       │  KPI 4                   │
│  Receita     │  Pedidos     │  Ticket      │  Tempo médio             │
│  Total       │  Entregues   │  Médio       │  Entrega (min)           │
│  R$ XXX.XXX  │  XX.XXX      │  R$ XX,XX    │  XX min                  │
├──────────────┴──────────────┴──────────────┴──────────────────────────┤
│  Métrica 1: Qtd Itens Vendidos          │  Métrica 2: Nota Média      │
│  ████████████████  XXX.XXX              │  ★★★★☆  X,X / 5,0          │
├─────────────────────────────────────────┴────────────────────────────┤
│  Gráfico: Receita por mês (linha)     │  Gráfico: Top 5 restaurantes  │
├──────────────────────────────────────┴───────────────────────────────┤
│  Gráfico: Pedidos por status (pizza) │  Mapa/tabela: por zona        │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 4 KPIs (obrigatório)

| # | KPI | Fórmula SQL | Campo Gold |
|---|-----|-------------|------------|
| 1 | **Receita Total** | `SUM(valor_total) WHERE NOT flag_cancelado` | `fato_pedidos.valor_total` |
| 2 | **Pedidos Entregues** | `COUNT(*) WHERE NOT flag_cancelado` | `fato_pedidos` |
| 3 | **Ticket Médio** | `SUM(valor_total) / COUNT(*)` | calculado |
| 4 | **Tempo Médio de Entrega** | `AVG(tempo_entrega_min) WHERE NOT flag_cancelado` | `fato_pedidos.tempo_entrega_min` |

- [ ] KPI 1 implementado
- [ ] KPI 2 implementado
- [ ] KPI 3 implementado
- [ ] KPI 4 implementado

---

## 2 Métricas (obrigatório)

| # | Métrica | Fórmula SQL | Campo Gold |
|---|---------|-------------|------------|
| 1 | **Quantidade de Itens Vendidos** | `SUM(qtd_itens) WHERE NOT flag_cancelado` | `fato_pedidos.qtd_itens` |
| 2 | **Nota Média de Avaliação** | `AVG(nota_avaliacao) WHERE nota IS NOT NULL` | `fato_pedidos.nota_avaliacao` |

- [ ] Métrica 1 implementada
- [ ] Métrica 2 implementada

---

## Filtros sugeridos

| Filtro | Dimensão | Uso na demo |
|--------|----------|-------------|
| Ano | `dim_tempo.ano` | Mostrar evolução 2023–2026 |
| Mês | `dim_tempo.mes` | Drill-down |
| Restaurante | `dim_restaurante.nome` | Top performers |
| Status | derivado de `flag_cancelado` | Taxa cancelamento |

---

## Queries de referência

### KPI — Receita Total

```sql
SELECT ROUND(SUM(f.valor_total), 2) AS receita_total
FROM fato_pedidos f
JOIN dim_tempo t ON f.sk_tempo = t.sk_tempo
WHERE f.flag_cancelado = FALSE
  AND t.ano = 2025;
```

### KPI — Ticket Médio

```sql
SELECT ROUND(AVG(f.valor_total), 2) AS ticket_medio
FROM fato_pedidos f
WHERE f.flag_cancelado = FALSE;
```

### Métrica — Nota Média

```sql
SELECT ROUND(AVG(f.nota_avaliacao), 2) AS nota_media
FROM fato_pedidos f
WHERE f.nota_avaliacao IS NOT NULL;
```

---

## Demo na apresentação A3

Roteiro sugerido (3 min):

1. Mostrar dashboard com dados completos (carga full)
2. Inserir ~50 pedidos novos no Postgres origem (script `scripts/seed_incremental.py`)
3. Disparar DAG Airflow
4. Atualizar dashboard → KPIs devem subir

- [ ] Script incremental de demo criado
- [ ] Roteiro testado antes da A3

---

## Próximo documento

→ [08 — Checklist e próximos passos](./08-checklist-e-proximos-passos.md)
