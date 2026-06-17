"""Silver → Gold (modelo dimensional Kimball + SCD2 + checkpoint)."""

from __future__ import annotations

from datetime import date

from delta.tables import DeltaTable
from pyspark.sql import DataFrame, SparkSession, Window
from pyspark.sql import functions as F
from pyspark.sql.types import BooleanType, DateType, IntegerType, LongType

from entregasatc.config import (
    CHECKPOINT_DEFAULT_DATE,
    CHECKPOINT_DEFAULT_ID,
    DIAS_PT,
    MESES_PT,
)
from entregasatc.spark_session import create_spark
from entregasatc.storage import gold_uri, layer_uri, sync_to_minio


def _silver(spark: SparkSession, table: str) -> DataFrame:
    return spark.read.format("delta").load(layer_uri("silver", table))


def build_dim_tempo(spark: SparkSession, start: str = "2023-01-01", end: str = "2026-12-31") -> DataFrame:
    mes_map = F.create_map(*[x for kv in MESES_PT.items() for x in (F.lit(kv[0]), F.lit(kv[1]))])
    dia_map = F.create_map(*[x for kv in DIAS_PT.items() for x in (F.lit(kv[0]), F.lit(kv[1]))])
    df = (
        spark.sql(
            f"SELECT sequence(to_date('{start}'), to_date('{end}'), interval 1 day) as datas"
        )
        .withColumn("data", F.explode("datas"))
        .withColumn("sk_tempo", F.date_format("data", "yyyyMMdd").cast(IntegerType()))
        .withColumn("ano", F.year("data"))
        .withColumn("mes", F.month("data"))
        .withColumn("nome_mes", mes_map[F.col("mes")])
        .withColumn("dia", F.dayofmonth("data"))
        .withColumn("numero_dia_semana", F.dayofweek("data"))
        .withColumn("nome_dia_semana", dia_map[((F.col("numero_dia_semana") + 5) % 7)])
        .withColumn("trimestre", F.quarter("data"))
        .withColumn("semestre", F.when(F.col("mes") <= 6, 1).otherwise(2))
    )
    return df.select(
        "sk_tempo",
        "data",
        "ano",
        "mes",
        "nome_mes",
        "dia",
        "nome_dia_semana",
        "numero_dia_semana",
        "trimestre",
        "semestre",
    )


def build_dim_cliente_source(spark: SparkSession) -> DataFrame:
    clientes = _silver(spark, "clientes").select(
        F.col("id_cliente").alias("nk_cliente"), "nome", "email"
    )
    enderecos = (
        _silver(spark, "enderecos_cliente")
        .filter(F.col("principal") == True)  # noqa: E712
        .select(
            F.col("id_cliente").alias("nk_cliente"), "cidade", "bairro", "logradouro"
        )
    )
    return clientes.join(enderecos, "nk_cliente", "left")


def build_dim_restaurante_source(spark: SparkSession) -> DataFrame:
    r = _silver(spark, "restaurantes")
    c = _silver(spark, "categorias_restaurante").select(
        F.col("id_categoria"), F.col("nome").alias("categoria")
    )
    return r.join(c, "id_categoria", "left").select(
        F.col("id_restaurante").alias("nk_restaurante"),
        F.col("nome_fantasia").alias("nome"),
        "categoria",
        F.col("taxa_comissao").cast("double"),
        F.col("status"),
    )


def apply_scd2(
    spark: SparkSession,
    source_df: DataFrame,
    target_path: str,
    sk_name: str,
    key_col: str,
    track_cols: list[str],
) -> None:
    today = date.today()
    staging = (
        source_df.withColumn("dt_inicio", F.lit(today).cast(DateType()))
        .withColumn("dt_fim", F.lit(date(9999, 12, 31)).cast(DateType()))
        .withColumn("flag_atual", F.lit(True).cast(BooleanType()))
    )

    if not DeltaTable.isDeltaTable(spark, target_path):
        final = staging.withColumn(
            sk_name, F.row_number().over(Window.orderBy(key_col)).cast(LongType())
        )
        final.write.format("delta").mode("overwrite").save(target_path)
        print(f"  [gold] SCD2 inicial: {target_path} ({final.count()} linhas)")
        return

    current = spark.read.format("delta").load(target_path).filter("flag_atual = true")
    condition = None
    for col_name in track_cols:
        expr = (
            F.col(f"s.{col_name}").eqNullSafe(F.col(f"c.{col_name}")) == False  # noqa: E712
        )
        condition = expr if condition is None else (condition | expr)

    changes = (
        staging.alias("s")
        .join(current.alias("c"), key_col, "inner")
        .filter(condition)
        .select(F.col(f"s.{key_col}").alias(key_col))
        .distinct()
    )
    change_keys = [r[key_col] for r in changes.collect()]

    if change_keys:
        delta = DeltaTable.forPath(spark, target_path)
        for key in change_keys:
            delta.update(
                condition=f"flag_atual = true AND {key_col} = {key}",
                set={"dt_fim": F.lit(today), "flag_atual": F.lit(False)},
            )
        max_sk = spark.read.format("delta").load(target_path).agg(F.max(sk_name)).collect()[0][0]
        new_rows = (
            staging.filter(F.col(key_col).isin(change_keys))
            .withColumn(sk_name, F.row_number().over(Window.orderBy(key_col)) + F.lit(max_sk or 0))
        )
        new_rows.write.format("delta").mode("append").save(target_path)
        print(f"  [gold] SCD2 alterações: {len(change_keys)} em {target_path}")

    existing_keys = spark.read.format("delta").load(target_path).select(key_col).distinct()
    new_only = staging.join(existing_keys, key_col, "left_anti")
    if new_only.count() > 0:
        max_sk = spark.read.format("delta").load(target_path).agg(F.max(sk_name)).collect()[0][0]
        new_rows = new_only.withColumn(
            sk_name, F.row_number().over(Window.orderBy(key_col)) + F.lit(max_sk or 0)
        )
        new_rows.write.format("delta").mode("append").save(target_path)
        print(f"  [gold] SCD2 novos registros: {new_only.count()} em {target_path}")


def build_dim_entregador(spark: SparkSession) -> DataFrame:
    e = _silver(spark, "entregadores")
    z = _silver(spark, "zonas_entrega").select(F.col("id_zona"), F.col("nome_bairro").alias("zona"))
    return (
        e.join(z, "id_zona", "left")
        .select(
            F.col("id_entregador").alias("nk_entregador"),
            "nome",
            "veiculo",
            "zona",
        )
        .withColumn(
            "sk_entregador",
            F.row_number().over(Window.orderBy("nk_entregador")).cast(IntegerType()),
        )
    )


def build_dim_pagamento(spark: SparkSession) -> DataFrame:
    p = _silver(spark, "pagamentos").select("forma_pagamento", "status_pagamento").distinct()
    return p.withColumn(
        "sk_pagamento",
        F.row_number().over(Window.orderBy("forma_pagamento", "status_pagamento")).cast(
            IntegerType()
        ),
    )


def read_fato_checkpoint(spark: SparkSession) -> tuple[date, int]:
    path = gold_uri("checkpoint_fato_pedidos")
    if not DeltaTable.isDeltaTable(spark, path):
        return CHECKPOINT_DEFAULT_DATE, CHECKPOINT_DEFAULT_ID
    row = spark.read.format("delta").load(path).collect()[0]
    return row["ultima_data_processada"], int(row["ultimo_id_processado"])


def write_fato_checkpoint(spark: SparkSession, ultima_data: date, ultimo_id: int) -> None:
    path = gold_uri("checkpoint_fato_pedidos")
    df = spark.createDataFrame(
        [("fato_pedidos", ultima_data, ultimo_id)],
        "nome_processo string, ultima_data_processada date, ultimo_id_processado long",
    ).withColumn("atualizado_em", F.current_timestamp())
    df.write.format("delta").mode("overwrite").save(path)


def build_fato_pedidos(spark: SparkSession, incremental: bool) -> DataFrame:
    pedidos = _silver(spark, "pedidos")
    if incremental:
        ultima_data, ultimo_id = read_fato_checkpoint(spark)
        pedidos = pedidos.filter(
            (F.col("data_pedido").cast("date") > F.lit(ultima_data))
            | (
                (F.col("data_pedido").cast("date") == F.lit(ultima_data))
                & (F.col("id_pedido") > ultimo_id)
            )
        )

    itens = _silver(spark, "itens_pedido").groupBy("id_pedido").agg(
        F.sum("quantidade").alias("qtd_itens")
    )
    aval = _silver(spark, "avaliacoes").select(
        F.col("id_pedido"), F.col("nota_geral").alias("nota_avaliacao")
    )
    pag = _silver(spark, "pagamentos").select("id_pedido", "forma_pagamento", "status_pagamento")

    dim_tempo = spark.read.format("delta").load(gold_uri("dim_tempo"))
    dim_cliente = (
        spark.read.format("delta")
        .load(gold_uri("dim_cliente"))
        .filter("flag_atual = true")
        .select(F.col("nk_cliente"), F.col("sk_cliente"))
    )
    dim_rest = (
        spark.read.format("delta")
        .load(gold_uri("dim_restaurante"))
        .filter("flag_atual = true")
        .select(F.col("nk_restaurante"), F.col("sk_restaurante"))
    )
    dim_ent = spark.read.format("delta").load(gold_uri("dim_entregador"))
    dim_pag = spark.read.format("delta").load(gold_uri("dim_pagamento"))

    fato = (
        pedidos.alias("p")
        .join(itens.alias("i"), "id_pedido", "left")
        .join(aval.alias("a"), "id_pedido", "left")
        .join(pag.alias("pg"), "id_pedido", "left")
        .join(
            dim_tempo.alias("t"),
            F.date_format("p.data_pedido", "yyyyMMdd").cast(IntegerType()) == F.col("t.sk_tempo"),
            "left",
        )
        .join(dim_cliente.alias("c"), F.col("p.id_cliente") == F.col("c.nk_cliente"), "left")
        .join(dim_rest.alias("r"), F.col("p.id_restaurante") == F.col("r.nk_restaurante"), "left")
        .join(dim_ent.alias("e"), F.col("p.id_entregador") == F.col("e.nk_entregador"), "left")
        .join(
            dim_pag.alias("dp"),
            (F.col("pg.forma_pagamento") == F.col("dp.forma_pagamento"))
            & (F.col("pg.status_pagamento") == F.col("dp.status_pagamento")),
            "left",
        )
        .select(
            F.col("p.id_pedido").alias("nk_pedido"),
            F.col("t.sk_tempo"),
            F.col("c.sk_cliente"),
            F.col("r.sk_restaurante"),
            F.col("e.sk_entregador"),
            F.col("dp.sk_pagamento"),
            F.coalesce(F.col("i.qtd_itens"), F.lit(0)).alias("qtd_itens"),
            F.col("p.valor_itens").cast("double"),
            F.col("p.taxa_entrega").cast("double"),
            F.col("p.desconto").cast("double"),
            F.col("p.valor_total").cast("double"),
            F.col("p.tempo_entrega_min").cast(IntegerType()),
            F.col("a.nota_avaliacao").cast("double"),
            F.when(F.col("p.status") == "CANCELADO", True)
            .otherwise(False)
            .alias("flag_cancelado"),
            F.col("p.data_pedido"),
        )
    )

    if fato.count() > 0:
        max_row = fato.agg(
            F.max(F.col("data_pedido").cast("date")).alias("max_data"),
            F.max("nk_pedido").alias("max_id"),
        ).collect()[0]
        write_fato_checkpoint(spark, max_row["max_data"], int(max_row["max_id"] or 0))

    return fato.withColumn(
        "sk_fato_pedido", F.row_number().over(Window.orderBy("nk_pedido")).cast(LongType())
    ).drop("data_pedido")


def run(incremental: bool = False) -> None:
    print("=== Gold: Silver → Dimensional (Kimball) ===")
    spark = create_spark("entregasatc-gold")

    dim_tempo = build_dim_tempo(spark)
    dim_tempo.write.format("delta").mode("overwrite").save(gold_uri("dim_tempo"))
    print(f"  [gold] dim_tempo: {dim_tempo.count()} linhas")

    apply_scd2(
        spark,
        build_dim_cliente_source(spark),
        gold_uri("dim_cliente"),
        "sk_cliente",
        "nk_cliente",
        ["cidade", "bairro", "logradouro"],
    )
    apply_scd2(
        spark,
        build_dim_restaurante_source(spark),
        gold_uri("dim_restaurante"),
        "sk_restaurante",
        "nk_restaurante",
        ["taxa_comissao", "status", "categoria"],
    )

    dim_ent = build_dim_entregador(spark)
    dim_ent.write.format("delta").mode("overwrite").save(gold_uri("dim_entregador"))
    print(f"  [gold] dim_entregador: {dim_ent.count()} linhas")

    dim_pag = build_dim_pagamento(spark)
    dim_pag.write.format("delta").mode("overwrite").save(gold_uri("dim_pagamento"))
    print(f"  [gold] dim_pagamento: {dim_pag.count()} linhas")

    fato = build_fato_pedidos(spark, incremental=incremental)
    target = gold_uri("fato_pedidos")
    mode = "append" if incremental else "overwrite"
    cnt = fato.count()
    if cnt > 0:
        fato.write.format("delta").mode(mode).save(target)
        print(f"  [gold] fato_pedidos: {cnt} linhas ({mode})")
    else:
        print("  [gold] fato_pedidos: nenhum registro novo")

    spark.stop()
    sync_to_minio("gold")
    print("Gold concluída.")


if __name__ == "__main__":
    import sys

    run(incremental="--incremental" in sys.argv)
