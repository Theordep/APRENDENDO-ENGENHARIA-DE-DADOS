# Gerenciamento do Projeto — Pipeline Delivery EntregaSATC

Documentação interna do trabalho final de Engenharia de Dados.

Os arquivos seguem numeração crescente (`01`, `02`, `03`…). Novos tópicos devem manter essa convenção.

## Índice

| # | Documento | Conteúdo |
|---|-----------|----------|
| 01 | [Requisitos do trabalho final](./01-requisitos-trabalho-final.md) | O que o professor exige (premissas, entrega, avaliação) |
| 02 | [Tema e escopo — Delivery](./02-tema-e-escopo-delivery.md) | Domínio de negócio, narrativa e decisões do tema |
| 03 | [Stack e ferramentas](./03-stack-e-ferramentas.md) | Tecnologias por camada, com justificativa |
| 04 | [Arquitetura do pipeline](./04-arquitetura-pipeline.md) | Fluxo Medalhão, orquestração e integrações |
| 05 | [Modelo de dados — Origem (OLTP)](./05-modelo-dados-origem.md) | ER, tabelas, relacionamentos e regras |
| 06 | [Modelo dimensional — Gold](./06-modelo-dimensional-gold.md) | Fatos, dimensões, SCD 2 e checkpoint |
| 07 | [Dashboard — KPIs e métricas](./07-dashboard-kpis-metricas.md) | Indicadores One Page View |
| 08 | [Checklist e próximos passos](./08-checklist-e-proximos-passos.md) | Progresso geral, checkboxes e fila de trabalho |
| 09 | [Ambiente WSL — instalação](./09-ambiente-wsl-instalacao.md) | Setup Ubuntu WSL, Docker (sem Desktop), comandos |
| 10 | [Decisões e automático vs manual](./10-decisoes-e-automatizacao.md) | UV, path `/mnt/c`, o que é humano vs script |
| 11 | [Status da implementação](./11-status-implementacao.md) | O que já foi feito no código/infra |

## Ambiente de desenvolvimento

| Item | Detalhe |
|------|---------|
| SO | **Ubuntu 24.04 WSL2** — terminal no Cursor |
| Usuário WSL | `pedroalmeida` |
| Docker | **Docker Engine no WSL** — **não** usar Docker Desktop |
| Projeto (WSL) | `/mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS` |
| Projeto (Windows) | `C:\TRABALHO-FINAL-ENGENHARIA-DE-DADOS` |
| Pacotes Python | **UV** (não Poetry) |
| Credenciais locais | [credenciais-local.md](./credenciais-local.md) *(gitignored)* |

## SQL e DDL

| Arquivo | Descrição |
|---------|-----------|
| [sql/ddl_origem_postgresql.sql](./sql/ddl_origem_postgresql.sql) | DDL completo do banco origem (PostgreSQL) |
| [sql/ddl_gold_referencia.sql](./sql/ddl_gold_referencia.sql) | DDL de referência da camada Gold (consumo/dashboard) |

## Convenções

- Marcar itens concluídos com `[x]` nos checklists.
- Atualizar a seção **Próximos passos** do documento `08` ao final de cada sprint.
- Diagramas ER devem ser exportados para `assets/diagramas/` quando criados (dbdiagram, Excalidraw, etc.).

## Repositório de referência (professor)

- Template: https://github.com/jlsilva01/projeto-ed-satc
- Spark + MinIO: https://github.com/jlsilva01/spark-delta-minio-sqlserver
