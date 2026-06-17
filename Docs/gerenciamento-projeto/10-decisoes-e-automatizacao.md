# 10 — Decisões do Projeto e Automático vs Manual

> Registro oficial das escolhas do grupo e do que cada parte (humano / agente / script) executa.  
> **Última atualização:** 10/06/2026

---

## Decisões fechadas

| # | Decisão | Escolha | Motivo |
|---|---------|---------|--------|
| D1 | Tema | **Delivery — EntregaSATC** | Modelo dimensional claro, KPIs naturais |
| D2 | Gerenciador de pacotes Python | **UV** | Mais rápido; permitido pelo professor |
| D3 | Local do projeto | **`/mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS`** | Acesso pelo Windows e WSL; pasta do Cursor |
| D4 | Ambiente de execução | **Ubuntu WSL2** | Sem Docker Desktop |
| D5 | Origem de dados | **PostgreSQL** (relacional) | CSV na Landing |
| D6 | Object storage | **MinIO** (Docker no WSL) | Alinhado aos trabalhos 1 e 2 |
| D7 | Modelo Gold | **Dimensional (Kimball)** | Star schema com `fato_pedidos` |
| D8 | Usuário Linux | **`pedroalmeida`** | WSL local de estudos |

### Caminhos importantes

| Contexto | Caminho |
|----------|---------|
| WSL (terminal) | `/mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS` |
| Windows (Explorer) | `C:\TRABALHO-FINAL-ENGENHARIA-DE-DADOS` |
| Documentação | `Docs/gerenciamento-projeto/` |
| Credenciais locais | `Docs/gerenciamento-projeto/credenciais-local.md` *(gitignored)* |

### Credenciais

Senhas e usuários de desenvolvimento: **[credenciais-local.md](./credenciais-local.md)**  
*(não commitar — arquivo no `.gitignore`)*

---

## Decisões ainda pendentes

| # | Decisão | Opções |
|---|---------|--------|
| P1 | Dashboard | Metabase vs Power BI |
| P2 | Nome do repositório GitHub | ex.: `pipeline-delivery-entregasatc` |
| P3 | Membros do grupo e divisão de issues | A definir em sala |

---

## UV — como usar neste projeto

```bash
cd /mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS

# Instalar uv (se ainda não tiver)
pipx install uv

# Criar venv e instalar dependências (quando pyproject.toml existir)
uv venv
source .venv/bin/activate
uv sync

# Rodar script
uv run python scripts/seed_database.py
```

| Comando | O que faz |
|---------|-----------|
| `uv venv` | Cria `.venv/` na raiz do projeto |
| `source .venv/bin/activate` | Ativa o ambiente virtual |
| `uv add <pacote>` | Adiciona dependência ao `pyproject.toml` |
| `uv sync` | Instala tudo conforme lockfile |
| `uv run <cmd>` | Executa comando dentro do venv |

> **Não usar Poetry** neste repositório — decisão D2.

---

## Automático vs manual

### Automático (agente / terminal / scripts)

Pode ser feito daqui, via linha de comando ou geração de arquivos:

- Documentação Markdown, DDL, `docker-compose.yml`
- `git init`, commits, branches, estrutura de pastas
- `apt install`, Docker Engine, `uv`, pyenv, Java
- `docker compose up -d` (Postgres + MinIO)
- `scripts/seed_database.py` — Faker, 10k+ linhas, bulk insert
- Pipelines PySpark (Landing → Gold)
- DAG Airflow
- Queries SQL dos KPIs
- `mkdocs build`, conteúdo do README
- Validações (`COUNT(*)`, `docker ps`, testes)

### Manual (humano obrigatório)

| Tarefa | Por quê |
|--------|---------|
| Apresentação A3 em sala (20 min) | Avaliação presencial — ausência = zero |
| Demo ao vivo explicando o pipeline | Professor avalia participação |
| Criar repositório GitHub + convidar grupo | Login / 2FA pessoal |
| Branch protection na `main` | Settings do GitHub (UI) |
| Abrir Issues, revisar e aprovar PRs | Fluxo do grupo |
| `gh auth login` / token GitHub | Autenticação pessoal |
| Entrega no Portal AVA | Sistema da faculdade |
| Montar layout visual do dashboard | UI (arrastar gráficos, cores) |
| Montar slides (PowerPoint etc.) | Apresentação visual |
| Escolher Metabase vs Power BI | Decisão pendente P1 |
| Reabrir terminal WSL após `usermod -aG docker` | Recarregar grupo do usuário |

### Semi-automático (agente prepara, humano confirma)

| Tarefa | Divisão |
|--------|---------|
| `sudo` na sessão WSL | Agente roda comando; senha em [credenciais-local.md](./credenciais-local.md) |
| Diagrama ER (dbdiagram.io) | Agente gera código DBML; humano exporta PNG |
| `mkdocs gh-deploy` | Automático após `gh auth login` manual |
| Carga incremental na demo A3 | Script automático; humano dispara e narra |
| Cloud (Azure ADLS) se adotar depois | `az login` manual + Terraform aplicável pelo agente |

---

## Resumo visual

```
┌─────────────────────────────────────────────────────────────┐
│  DECISÕES FECHADAS                                          │
│  UV · /mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS · WSL       │
│  Delivery · PostgreSQL · MinIO · Kimball · sem Docker Desktop│
└─────────────────────────────────────────────────────────────┘
         │
         ▼
┌──────────────────┐     ┌──────────────────┐
│   AUTOMÁTICO     │     │     MANUAL       │
│ docs, código,    │     │ GitHub UI, AVA,  │
│ docker, seed,    │     │ dashboard UI,  │
│ pipeline, uv run │     │ apresentação A3  │
└──────────────────┘     └──────────────────┘
```

---

## Histórico de decisões

| Data | Registro |
|------|----------|
| 10/06/2026 | Criado doc `10` com UV, path `/mnt/c`, usuário WSL |
| 10/06/2026 | Matriz automático vs manual consolidada |

---

## Documentos relacionados

- [09 — Ambiente WSL](./09-ambiente-wsl-instalacao.md)
- [08 — Checklist](./08-checklist-e-proximos-passos.md)
- [03 — Stack](./03-stack-e-ferramentas.md)
