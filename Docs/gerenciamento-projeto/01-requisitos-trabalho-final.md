# 01 — Requisitos do Trabalho Final

> Fonte: `Docs/Trabalho_final_com_base_em_metodologias_ativas_de_aprendizagem_202601_QUARTA.pdf`  
> Avaliação: **A3** | Entrega: **24/06 às 18:59h** | Apresentação: **20 min + demo ao vivo**

---

## Objetivo do projeto

Construir um **pipeline de dados completo**:

```
Origem → Data Lake (Medalhão) → Modelo Dimensional/OBT → Dashboard
```

---

## Premissas obrigatórias (checklist de conformidade)

### Origem de dados

- [ ] Banco relacional **ou** não relacional (escolha do grupo)
- [ ] Mínimo de **10 tabelas/coleções**
- [ ] Mínimo de **10.000 linhas** em cada tabela principal
- [ ] Datas distribuídas nos **últimos 3 anos**
- [ ] Massa de dados pode ser gerada com **Faker** ou similar

### Data Lake — Arquitetura Medalhão

- [ ] Object storage (local Docker ou cloud)
- [ ] Camadas: **Landing → Bronze → Silver → Gold**

| Camada | Formato exigido |
|--------|-----------------|
| Landing | Bruto: **CSV** (SQL) ou **JSON** (NoSQL) |
| Bronze | **Delta Lake** |
| Silver | **Delta Lake** |
| Gold | **Delta Lake** |

### Processamento e orquestração

- [ ] Motor de transformação: **Apache Spark** (PySpark)
- [ ] Ingestão, transformação e movimentação **orquestradas e agendadas**
- [ ] Ferramenta de orquestração à escolha (Docker local ou cloud)
- [ ] **Proibido:** Agendador de Tarefas do Windows ou `cron` do Linux

### Modelagem e cargas

- [ ] Gold em modelo **dimensional** (fatos + dimensões) **ou** **OBT**
- [ ] Dimensões: carga **SCD tipo 2** (incremental)
- [ ] Fatos: **tabela de checkpoint** para carga incremental

### Dashboard

- [ ] **4 KPIs** + **2 métricas**
- [ ] Layout **One Page View**
- [ ] Consumo direto da Gold **ou** banco relacional com dados virtualizados da Gold

### GitHub e documentação

- [ ] Repositório público no GitHub
- [ ] **README.md** completo (reprodução do ambiente)
- [ ] **MkDocs** publicado (`mkdocs gh-deploy`)
- [ ] Versionamento via **Pull Request** (branch `main` protegida)
- [ ] Todas as tarefas mapeadas em **Issues**
- [ ] Padrão de projeto da aula *Python para Engenharia de Dados*

### Apresentação e entrega

- [ ] Slides (~20 min)
- [ ] Demo ao vivo: jornada do dado até o dashboard
- [ ] Demo de **carga incremental** obrigatória
- [ ] Entrega no Portal AVA: URL GitHub + URL MkDocs
- [ ] **Sem alterações no repositório após 19h do dia da apresentação**

---

## Avaliação

| Critério | Observação |
|----------|------------|
| Trabalho em grupo | Grupos montados em sala |
| Nota individual | Participação em aula + interações no GitHub |
| Ausência na A3 | Nota zero, sem recuperação |
| Funcionamento | Projeto deve rodar na apresentação |

---

## Ferramentas sugeridas pelo professor

| Categoria | Sugestões |
|-----------|-----------|
| Orquestração | Astro CLI, Azure Data Factory |
| Storage cloud | ADLS Gen2 |
| Template projeto | [projeto-ed-satc](https://github.com/jlsilva01/projeto-ed-satc) |
| Diagramas | Excalidraw, Miro, diagrams.net, dbdiagram.io, sqldbm.com |
| Documentação | MkDocs (`serve`, `build`, `gh-deploy`) |

---

## O que NÃO fazer

- Usar cron ou Agendador do Windows
- Commit direto na `main` sem PR
- Deixar SCD 2 e checkpoint para a última semana
- Dashboard desconectado da camada Gold
- Depender só de execução manual sem orquestrador

---

## Próximo documento

→ [02 — Tema e escopo Delivery](./02-tema-e-escopo-delivery.md)
