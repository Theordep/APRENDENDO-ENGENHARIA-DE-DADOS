"""Configurações centralizadas do pipeline."""

from __future__ import annotations

import os
from datetime import date

PROJECT_ROOT = os.getenv(
    "PROJECT_ROOT",
    "/mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS",
)

# Spark / scripts
os.environ.setdefault("PROJECT_ROOT", PROJECT_ROOT)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://entregasatc:entregasatc_dev@localhost:5433/entregasatc",
)

MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "http://localhost:9090")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "minioadmin")

# Host docker: postgres / minio — host WSL: localhost
def _db_host() -> str:
    return os.getenv("POSTGRES_HOST", "localhost")


def _db_port() -> str:
    return os.getenv("POSTGRES_PORT", "5432")


def jdbc_url() -> str:
    host = _db_host()
    port = _db_port()
    return (
        f"jdbc:postgresql://{host}:{port}/entregasatc?user=entregasatc&password=entregasatc_dev"
    )


def sqlalchemy_url() -> str:
    host = _db_host()
    port = _db_port()
    return f"postgresql://entregasatc:entregasatc_dev@{host}:{port}/entregasatc"


BUCKETS = {
    "landing": "landing-zone",
    "bronze": "bronze",
    "silver": "silver",
    "gold": "gold",
}

OLTP_TABLES = [
    "categorias_restaurante",
    "zonas_entrega",
    "cupons",
    "restaurantes",
    "cardapio",
    "clientes",
    "enderecos_cliente",
    "entregadores",
    "pedidos",
    "itens_pedido",
    "pagamentos",
    "avaliacoes",
]

INCREMENTAL_TABLES = ["pedidos", "itens_pedido", "pagamentos", "avaliacoes"]

SPARK_PACKAGES = (
    "io.delta:delta-spark_2.12:3.2.0,"
    "org.apache.hadoop:hadoop-aws:3.3.4,"
    "com.amazonaws:aws-java-sdk-bundle:1.12.262"
)

CHECKPOINT_DEFAULT_DATE = date(2020, 1, 1)
CHECKPOINT_DEFAULT_ID = 0

MESES_PT = {
    1: "janeiro",
    2: "fevereiro",
    3: "marco",
    4: "abril",
    5: "maio",
    6: "junho",
    7: "julho",
    8: "agosto",
    9: "setembro",
    10: "outubro",
    11: "novembro",
    12: "dezembro",
}

DIAS_PT = {
    0: "segunda-feira",
    1: "terca-feira",
    2: "quarta-feira",
    3: "quinta-feira",
    4: "sexta-feira",
    5: "sabado",
    6: "domingo",
}
