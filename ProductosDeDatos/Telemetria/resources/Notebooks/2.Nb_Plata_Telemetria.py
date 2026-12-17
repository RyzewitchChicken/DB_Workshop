# Databricks notebook source
# MAGIC %md
# MAGIC %md
# MAGIC
# MAGIC ## Procesamiento Capa Plata -> Selecciona datos en capa bronce, los limpia y estandariza -> Copia datos y aplica a cada batch en Bronce Foreachbatch -> Descarta datos duplicados e ingresa nuevos -> Filtra por Temperatura con datos nulos y fuera del rango -40 a 80 °C -> Procesa datos y calcula Alertas cuando temperatura > 30°
# MAGIC

# COMMAND ----------

from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType
def procesar_microbatch(batch_df: DataFrame, batch_id: int) -> None:
    if batch_df.isEmpty():
        print(f"Batch {batch_id}: sin registros nuevos.")
        return
    clean_df=(batch_df.withColumn("dispositivo_id",F.lower(F.trim(F.col("dispositivo_id"))))
              .withColumn("fecha_lectura",F.to_timestamp("fecha_lectura"))
              .withColumn("temperatura",F.col("temperatura").cast("double"))
              .withColumn("humedad",F.col("humedad").cast("double")).filter(
                    F.col("temperatura").isNotNull()
                    & F.col("temperatura").between(-40.0, 80.0)).dropDuplicates(["lectura_id"])           
              )
    clean_df.createOrReplaceTempView("vista_silver_lecturas")
    spark.sql(f"""
            MERGE INTO telemetria.plata.lecturas AS target
            USING vista_silver_lecturas AS source
            ON target.LecturaID = source.lectura_id
            WHEN NOT MATCHED THEN
                INSERT (
                    LecturaID,
                    DispositivoID,
                    FechaLectura,
                    Temperatura,
                    Humedad,
                    FechaIngesta
                )
                VALUES (
                    source.lectura_id,
                    source.dispositivo_id,
                    source.fecha_lectura,
                    source.temperatura,
                    source.humedad,
                    source._fecha_ingesta
                )
        """)    
    print(f"Batch {batch_id}: {batch_df.count()} filas recibidas desde {"telemetria.bronce.lecturas"}.")

(
    spark.readStream.table("telemetria.bronce.lecturas")
    .writeStream.foreachBatch(procesar_microbatch)
    .option("checkpointLocation", "/Volumes/telemetria/plata/checkpoints")
    .trigger(availableNow=True)
    .start()
    .awaitTermination()
)

# COMMAND ----------

# MAGIC %sql
# MAGIC select  *, case when Temperatura > 30 then "Alerta" else "Normal" end as EstadoTermico from telemetria.plata.lecturas

# COMMAND ----------

# MAGIC %sql
# MAGIC with df as (
# MAGIC select  *, case when Temperatura > 30 then "Alerta" else "Normal" end as EstadoTermico from telemetria.plata.lecturas
# MAGIC )
# MAGIC select  * from df where EstadoTermico ="Alerta"
# MAGIC

# COMMAND ----------


