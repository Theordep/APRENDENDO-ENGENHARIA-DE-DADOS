# 08 — Checklist Geral e Próximos Passos

> **Última atualização:** 10/06/2025  
> Atualizar este arquivo ao concluir cada entrega.

---

## Progresso geral

| Fase | Progresso | Status |
|------|---------|--------|
| Documentação e planejamento | ██████████ 100% | 🟢 Concluído |
| Ambiente WSL + Docker Engine | ██████████ 100% | 🟢 Concluído |
| Infra Docker (Postgres + MinIO) | ██████████ 100% | 🟢 Concluído |
| Banco origem + seed Faker | ██████████ 100% | 🟢 Concluído |
| Pipeline Landing → Bronze | ░░░░░░░░░░ 0% | ⬜ Não iniciado |
| Pipeline Bronze → Silver | ░░░░░░░░░░ 0% | ⬜ Não iniciado |
| Pipeline Silver → Gold | ░░░░░░░░░░ 0% | ⬜ Não iniciado |
| SCD 2 + Checkpoint | ░░░░░░░░░░ 0% | ⬜ Não iniciado |
| Orquestração Airflow | ░░░░░░░░░░ 0% | ⬜ Não iniciado |
| Dashboard | ░░░░░░░░░░ 0% | ⬜ Não iniciado |
| GitHub (PRs, Issues, branch protection) | ░░░░░░░░░░ 0% | ⬜ Não iniciado |
| MkDocs publicado | ░░░░░░░░░░ 0% | ⬜ Não iniciado |
| Apresentação A3 | ░░░░░░░░░░ 0% | ⬜ Não iniciado |

---

## Checklist master

### 📋 Planejamento
- [x] Tema definido: Delivery EntregaSATC
- [x] Requisitos do trabalho documentados
- [x] Stack proposta documentada
- [x] Modelo origem (12 tabelas) documentado
- [x] Modelo dimensional Gold documentado
- [x] DDL origem criado
- [x] Guia de instalação WSL documentado (doc `09`)
- [x] Credenciais locais documentadas (gitignored)
- [ ] Diagrama ER exportado (`assets/diagramas/`)
- [x] Decisão: **UV** (não Poetry) — doc `10`
- [x] Pasta do projeto: **`/mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS`**
- [ ] Decisão: Metabase vs Power BI
- [ ] Grupo e divisão de tarefas definidos

### 🐧 Ambiente WSL (doc `09`)
- [x] Pacotes base instalados (`apt update`, build-essential...)
- [x] Docker Engine instalado no WSL (sem Docker Desktop)
- [x] `sudo service docker start` funcionando
- [x] Usuário `pedroalmeida` no grupo `docker`
- [x] Python 3.12.3 (sistema)
- [x] Pipx + **UV** instalados
- [x] OpenJDK 17 (Spark)
- [ ] Git configurado (nome e e-mail)
- [x] `scripts/wsl-env.sh` criado

### 🐳 Infraestrutura
- [x] `docker/docker-compose.yml` (Postgres + MinIO)
- [x] Buckets MinIO criados
- [ ] Astro CLI / Airflow configurado
- [ ] Repositório GitHub criado a partir do template SATC
- [ ] Branch protection na `main`

### 🗄️ Banco origem
- [x] DDL aplicado no Postgres
- [x] `scripts/seed_database.py` implementado
- [x] ≥ 12.000 pedidos gerados (12.000)
- [x] ≥ 25.000 itens_pedido gerados (35.995)
- [x] Datas cobrindo 2023–2026
- [ ] `scripts/seed_incremental.py` para demo

### 🔄 Pipeline
- [ ] Extração Postgres → Landing (CSV)
- [ ] Landing → Bronze (Delta)
- [ ] Bronze → Silver (data quality)
- [ ] Silver → Gold (dimensional)
- [ ] SCD 2: `dim_cliente`
- [ ] SCD 2: `dim_restaurante`
- [ ] Checkpoint: `fato_pedidos`
- [ ] DAG Airflow encadeada
- [ ] Execução end-to-end testada

### 📊 Dashboard
- [ ] 4 KPIs implementados
- [ ] 2 métricas implementadas
- [ ] Layout One Page
- [ ] Filtro por ano funcionando
- [ ] Atualiza após carga incremental

### 📚 Entrega
- [ ] README completo
- [ ] MkDocs com todas as seções
- [ ] `mkdocs gh-deploy` publicado
- [ ] Issues fechadas via PRs
- [ ] Slides apresentação (20 min)
- [ ] Entrega AVA (24/06 18:59h)

---

## Issues GitHub sugeridas

Copiar para o repositório ao criá-lo:

```
#1  [docs] Documentação inicial do projeto EntregaSATC
#2  [infra] Docker Compose Postgres + MinIO
#3  [db] DDL origem + script seed Faker
#4  [pipeline] Extração origem → Landing CSV
#5  [pipeline] Landing → Bronze Delta Lake
#6  [pipeline] Bronze → Silver data quality
#7  [pipeline] Silver → Gold modelo dimensional
#8  [pipeline] SCD tipo 2 dim_cliente e dim_restaurante
#9  [pipeline] Checkpoint e carga incremental fato_pedidos
#10 [orchestration] DAG Airflow pipeline completo
#11 [dashboard] One Page 4 KPIs + 2 métricas
#12 [docs] MkDocs + gh-deploy
#13 [docs] README reprodução ambiente
#14 [demo] Script seed incremental para apresentação A3
```

---

## Próximos passos (fila imediata)

### Passo 0 — Ambiente WSL ✅
1. Docker Engine, Java 17, UV instalados no WSL
2. `source scripts/wsl-env.sh` antes de trabalhar

### Passo 1 — Infra local ✅
1. `docker/docker-compose.yml` criado
2. Postgres + MinIO no ar; buckets criados

### Passo 2 — Banco origem ✅
1. Seed executado — ver [11 — Status](./11-status-implementacao.md)

### Passo 3 — Pipeline Landing ⬜
1. `src/ingestion/extract_to_landing.py`
2. Extração Postgres → CSV no MinIO `landing-zone`

### Passo 3 — Diagrama ER ⬜
1. Modelar no dbdiagram.io
2. Exportar PNG para `assets/diagramas/`

### Passo 4 — Primeiro PR ⬜
1. Branch `feature/infra-e-seed`
2. PR com Docker + DDL + seed
3. Review do grupo

---

## Cronograma sugerido (até entrega 24/06)

| Período | Entrega |
|---------|---------|
| Semana 1 | Infra Docker + seed Faker + diagrama ER |
| Semana 2 | Landing + Bronze + Silver |
| Semana 3 | Gold + SCD 2 + checkpoint |
| Semana 4 | Airflow + dashboard |
| Semana 5 | MkDocs + README + ensaio demo incremental |
| **24/06 18:59h** | **Entrega AVA (GitHub + MkDocs) + Apresentação A3** |

---

## Histórico de atualizações

| Data | O que foi feito |
|------|-----------------|
| 10/06/2026 | Criada pasta `Docs/gerenciamento-projeto` com docs 01–08 e DDL |
| 10/06/2026 | Doc `09` WSL + credenciais locais + `.gitignore` |
| 10/06/2026 | Doc `10`: UV, `/mnt/c`, automático vs manual |
| 10/06/2026 | Infra Docker + seed 12k pedidos + buckets MinIO (doc `11`) |

---

## Documentos relacionados

- [README do gerenciamento](./README.md)
- [01 — Requisitos](./01-requisitos-trabalho-final.md)
- [05 — Modelo origem](./05-modelo-dados-origem.md)
- [DDL origem](./sql/ddl_origem_postgresql.sql)
