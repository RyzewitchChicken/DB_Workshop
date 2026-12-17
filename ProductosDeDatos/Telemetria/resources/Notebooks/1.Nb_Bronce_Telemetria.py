# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC ## Procesa archivos con esquema definido. Guarda cada ingesta en checkpoints - Evita sobrelectura de archivos previos

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType
lecturas_schema = StructType([
StructField('lectura_id',StringType(),nullable=True),
StructField('dispositivo_id',StringType(),nullable=True),
StructField('fecha_lectura',StringType(),nullable=True),
StructField('temperatura',StringType(),nullable=True),
StructField('humedad',StringType(),nullable=True)
])
(spark.readStream.format("csv").option("header", "true").schema(lecturas_schema)
.load("/Volumes/telemetria/landing/archivos/")
.withColumn("_archivo", F.col("_metadata.file_name"))
.withColumn("_fecha_ingesta", F.current_timestamp())
.writeStream
.option("checkpointLocation", "/Volumes/telemetria/bronce/checkpoints/bronce_lecturas")
.trigger(availableNow=True)
.toTable("telemetria.bronce.lecturas")
.awaitTermination())

# COMMAND ----------


