"""Bronze Delta → Silver (data quality e padronização)."""

from __future__ import annotations

from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, IntegerType, TimestampType

from entregasatc.config import OLTP_TABLES
from entregasatc.spark_session import create_spark
from entregasatc.storage import layer_uri, sync_to_minio


def _clean_pedidos(df):
    return (
        df.withColumn("status", F.upper(F.trim(F.col("status"))))
        .filter(F.col("valor_total").cast(DoubleType()) > 0)
        .withColumn("data_pedido", F.col("data_pedido").cast(TimestampType()))
        .withColumn("data_entrega", F.col("data_entrega").cast(TimestampType()))
        .dropDuplicates(["id_pedido"])
    )


def _clean_clientes(df):
    return df.withColumn("nome", F.trim(F.col("nome"))).withColumn(
        "email", F.lower(F.trim(F.col("email")))
    )


def _clean_restaurantes(df):
    return df.withColumn("status", F.upper(F.trim(F.col("status")))).withColumn(
        "nome_fantasia", F.trim(F.col("nome_fantasia"))
    )


def _clean_enderecos(df):
    return (
        df.withColumn("cidade", F.initcap(F.trim(F.col("cidade"))))
        .withColumn("bairro", F.initcap(F.trim(F.col("bairro"))))
        .withColumn("logradouro", F.trim(F.col("logradouro")))
    )


def _generic_clean(df):
    return df.dropDuplicates()


CLEANERS = {
    "pedidos": _clean_pedidos,
    "clientes": _clean_clientes,
    "restaurantes": _clean_restaurantes,
    "enderecos_cliente": _clean_enderecos,
}


def run() -> None:
    print("=== Silver: Bronze → Delta (Data Quality) ===")
    spark = create_spark("entregasatc-silver")

    for table in OLTP_TABLES:
        source = layer_uri("bronze", table)
        try:
            df = spark.read.format("delta").load(source)
        except Exception:
            print(f"  [silver] {table}: bronze não encontrado")
            continue

        cleaner = CLEANERS.get(table, _generic_clean)
        silver_df = cleaner(df).withColumn(
            "_silver_processed_at", F.current_timestamp()
        )
        target = layer_uri("silver", table)
        silver_df.write.format("delta").mode("overwrite").save(target)
        print(f"  [silver] {table}: {silver_df.count()} linhas → {target}")

    spark.stop()
    sync_to_minio("silver")
    print("Silver concluída.")


if __name__ == "__main__":
    run()
