# Apache Spark (PySpark)

Motor de transformação Bronze → Gold.

## Configuração

- **Delta Lake** 3.2 + **Spark** 3.5.1
- **MinIO** via protocolo S3A (`s3a://bronze`, `s3a://gold`, etc.)
- Sessão: `src/entregasatc/spark_session.py`

## Tabelas gerenciadas Delta

Comandos DML suportados: `INSERT`, `UPDATE`, `DELETE`, `MERGE` (usado no SCD2).
