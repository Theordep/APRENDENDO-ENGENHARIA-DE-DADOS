"""Exporta camada Gold (Delta) para PostgreSQL schema dashboard (Metabase)."""

from __future__ import annotations

from sqlalchemy import create_engine, text

from entregasatc.config import sqlalchemy_url
from entregasatc.spark_session import create_spark
from entregasatc.storage import gold_uri

GOLD_TABLES = [
    "dim_tempo",
    "dim_cliente",
    "dim_restaurante",
    "dim_entregador",
    "dim_pagamento",
    "fato_pedidos",
]


def run() -> None:
    print("=== Export Gold → PostgreSQL (schema dashboard) ===")
    spark = create_spark("entregasatc-export")
    engine = create_engine(sqlalchemy_url())

    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS dashboard"))
        conn.execute(text("DROP VIEW IF EXISTS dashboard.vw_kpis"))
        conn.execute(text("DROP VIEW IF EXISTS dashboard.vw_fato_analitico"))

    for table in GOLD_TABLES:
        path = gold_uri(table)
        try:
            df = spark.read.format("delta").load(path)
        except Exception as exc:
            print(f"  [export] {table}: ignorado ({exc})")
            continue
        pandas_df = df.toPandas()
        pandas_df.to_sql(
            table,
            engine,
            schema="dashboard",
            if_exists="replace",
            index=False,
            chunksize=1000,
        )
        print(f"  [export] dashboard.{table}: {len(pandas_df)} linhas")

    with engine.begin() as conn:
        conn.execute(text("DROP VIEW IF EXISTS dashboard.vw_kpis"))
        conn.execute(
            text(
                """
                CREATE VIEW dashboard.vw_kpis AS
                SELECT
                    COUNT(*) FILTER (WHERE NOT flag_cancelado) AS pedidos_entregues,
                    ROUND(SUM(valor_total) FILTER (WHERE NOT flag_cancelado)::numeric, 2) AS receita_total,
                    ROUND(AVG(valor_total) FILTER (WHERE NOT flag_cancelado)::numeric, 2) AS ticket_medio,
                    ROUND(AVG(tempo_entrega_min) FILTER (WHERE NOT flag_cancelado)::numeric, 1) AS tempo_medio_entrega,
                    SUM(qtd_itens) FILTER (WHERE NOT flag_cancelado) AS qtd_itens_vendidos,
                    ROUND(AVG(nota_avaliacao)::numeric, 2) AS nota_media
                FROM dashboard.fato_pedidos
                """
            )
        )
        conn.execute(text("DROP VIEW IF EXISTS dashboard.vw_fato_analitico"))
        conn.execute(
            text(
                """
                CREATE VIEW dashboard.vw_fato_analitico AS
                SELECT f.*, t.ano, t.mes, t.nome_mes, c.nome AS cliente, r.nome AS restaurante
                FROM dashboard.fato_pedidos f
                LEFT JOIN dashboard.dim_tempo t ON f.sk_tempo = t.sk_tempo
                LEFT JOIN dashboard.dim_cliente c ON f.sk_cliente = c.sk_cliente AND c.flag_atual
                LEFT JOIN dashboard.dim_restaurante r ON f.sk_restaurante = r.sk_restaurante AND r.flag_atual
                """
            )
        )

    spark.stop()
    print("Export concluído. Metabase: schema dashboard.")


if __name__ == "__main__":
    run()
