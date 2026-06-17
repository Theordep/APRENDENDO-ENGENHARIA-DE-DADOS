# Orquestração — Airflow

DAG: `docker/airflow/dags/dag_entregasatc.py`

## Tarefas encadeadas

```
landing → bronze → silver → gold → export_dashboard
```

## Acesso

- URL: http://localhost:8080
- Login inicial: ver logs do container `airflow standalone` (usuário/senha gerados)

## Subir

```bash
dcompose up -d airflow
```

Agendamento: `@daily` (sem cron do Linux no host).
