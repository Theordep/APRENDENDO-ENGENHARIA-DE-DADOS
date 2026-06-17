# Dashboard — Metabase

## Acesso

- URL: http://localhost:3000
- Dados: schema `dashboard` no PostgreSQL

## KPIs (4)

| KPI | Fonte |
|-----|-------|
| Receita total | `vw_kpis.receita_total` |
| Pedidos entregues | `vw_kpis.pedidos_entregues` |
| Ticket médio | `vw_kpis.ticket_medio` |
| Tempo médio entrega | `vw_kpis.tempo_medio_entrega` |

## Métricas (2)

| Métrica | Fonte |
|---------|-------|
| Qtd itens vendidos | `vw_kpis.qtd_itens_vendidos` |
| Nota média | `vw_kpis.nota_media` |

## Setup Metabase

1. Conectar ao Postgres `entregasatc` / usuário `entregasatc`
2. Sincronizar schema `dashboard`
3. Criar perguntas SQL em `vw_kpis` e `vw_fato_analitico`
4. Montar dashboard **One Page View** com os 6 indicadores
