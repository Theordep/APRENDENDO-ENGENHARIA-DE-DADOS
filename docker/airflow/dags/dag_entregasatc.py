"""DAG do pipeline EntregaSATC — Medalhão completo."""

from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT = "/opt/entregasatc"
DATA = "/opt/entregasatc-data"
ENV = (
    f"export PYTHONPATH={PROJECT}/src && "
    f"export PROJECT_ROOT={PROJECT} && "
    f"export DATA_ROOT={DATA} && "
    f"export MINIO_ENDPOINT=http://minio:9000 && "
    f"export POSTGRES_HOST=postgres && "
    f"export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 && "
    f"export SPARK_LOCAL_DIRS={DATA}/.tmp/spark && "
    f"export SPARK_WAREHOUSE={DATA}/.tmp/warehouse && "
    f"mkdir -p {DATA}/.tmp/spark {DATA}/.tmp/warehouse"
)

default_args = {
    "owner": "entregasatc",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="pipeline_entregasatc",
    default_args=default_args,
    description="Landing → Bronze → Silver → Gold → Export",
    schedule_interval="@daily",
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=["entregasatc", "medalhao"],
) as dag:
    landing = BashOperator(
        task_id="landing",
        bash_command=f"{ENV} && cd {PROJECT} && python scripts/run_pipeline.py --step landing",
    )
    bronze = BashOperator(
        task_id="bronze",
        bash_command=f"{ENV} && cd {PROJECT} && python scripts/run_pipeline.py --step bronze",
    )
    silver = BashOperator(
        task_id="silver",
        bash_command=f"{ENV} && cd {PROJECT} && python scripts/run_pipeline.py --step silver",
    )
    gold = BashOperator(
        task_id="gold",
        bash_command=f"{ENV} && cd {PROJECT} && python scripts/run_pipeline.py --step gold",
    )
    export = BashOperator(
        task_id="export_dashboard",
        bash_command=f"{ENV} && cd {PROJECT} && python scripts/run_pipeline.py --step export",
    )

    landing >> bronze >> silver >> gold >> export
