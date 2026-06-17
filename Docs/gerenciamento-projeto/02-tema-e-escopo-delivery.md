# 02 — Tema e Escopo: Delivery de Alimentos

---

## Nome do projeto

**EntregaSATC** — Pipeline analítico de um aplicativo fictício de delivery de alimentos.

---

## Por que este tema?

| Critério | Como o delivery atende |
|----------|------------------------|
| Clareza na apresentação | Todo mundo entende pedido, entrega e avaliação |
| Modelo dimensional | Uma fato central (`fato_pedidos`) resolve a Gold |
| KPIs naturais | Receita, ticket médio, tempo de entrega |
| SCD 2 | Cliente muda endereço; restaurante muda comissão/status |
| Carga incremental | Novos pedidos por `data_pedido` + checkpoint |
| Geração de dados | Faker gera nomes, endereços e datas facilmente |

---

## Narrativa para apresentação (elevator pitch)

> O **EntregaSATC** é um app de delivery fictício. Coletamos dados operacionais de pedidos, entregas e avaliações de um banco PostgreSQL, ingerimos em um Data Lake com arquitetura Medalhão (MinIO + Delta Lake), transformamos com Apache Spark e disponibilizamos um modelo dimensional na camada Gold para um dashboard com KPIs de negócio.

---

## Escopo funcional

### Dentro do escopo

- Banco origem PostgreSQL com 12 tabelas
- Geração automática de massa de dados (Faker)
- Pipeline Landing → Bronze → Silver → Gold
- Modelo dimensional Kimball na Gold
- SCD 2 em `dim_cliente` e `dim_restaurante`
- Checkpoint em `fato_pedidos`
- Orquestração com Airflow (Astro CLI)
- Dashboard One Page com 4 KPIs + 2 métricas
- Documentação MkDocs + README

### Fora do escopo (por ora)

- App mobile real
- API em produção
- Machine Learning / predição
- Multi-tenant ou autenticação
- Cloud obrigatória (início local com Docker)

---

## Entidades de negócio (visão de domínio)

```
┌─────────────┐     faz pedido      ┌──────────┐
│   Cliente   │────────────────────►│  Pedido  │
└─────────────┘                     └────┬─────┘
                                         │
              ┌──────────────────────────┼──────────────────────────┐
              │                          │                          │
              ▼                          ▼                          ▼
       ┌─────────────┐           ┌─────────────┐           ┌─────────────┐
       │ Restaurante │           │ Entregador  │           │  Pagamento  │
       └─────────────┘           └─────────────┘           └─────────────┘
              │
              ▼
       ┌─────────────┐
       │   Cardápio  │
       └─────────────┘
```

---

## Tabelas principais (origem)

| Tabela | Papel | Volume estimado |
|--------|-------|-----------------|
| `pedidos` | Transação central | **≥ 12.000** linhas |
| `itens_pedido` | Detalhe do pedido | **≥ 25.000** linhas |
| `clientes` | Quem pede | ~800 |
| `restaurantes` | Parceiros | ~50 |
| `cardapio` | Itens do menu | ~300 |
| `entregadores` | Quem entrega | ~100 |
| Demais | Suporte (pagamento, avaliação, cupom, zona…) | variável |

---

## Decisões já tomadas

| Decisão | Escolha | Motivo |
|---------|---------|--------|
| Tipo de origem | **PostgreSQL** (relacional) | CSV na Landing; mais simples que NoSQL |
| Formato Landing | **CSV** | Exigência do trabalho para SQL |
| Modelo Gold | **Dimensional (Kimball)** | Mais didático que OBT para a apresentação |
| Object storage | **MinIO** (Docker) | Já visto nos trabalhos 1 e 2 |
| Geração de dados | **Faker + script Python** | Não inserir manualmente |
| Gerenciador de pacotes | **UV** | Decisão fechada — ver doc `10` |
| Pasta do projeto | **`/mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS`** | WSL + acesso Windows |
| Ambiente | **Ubuntu WSL** (`pedroalmeida`) | Sem Docker Desktop |

---

## Decisões pendentes

- [ ] Ferramenta de dashboard: **Metabase** vs **Power BI**
- [ ] Nome final do repositório GitHub
- [ ] Membros do grupo e divisão de issues

→ Decisões fechadas e matriz automático/manual: [10 — Decisões do projeto](./10-decisoes-e-automatizacao.md)

---

## Próximo documento

→ [03 — Stack e ferramentas](./03-stack-e-ferramentas.md)
