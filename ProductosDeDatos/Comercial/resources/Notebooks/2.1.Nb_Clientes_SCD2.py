# Databricks notebook source
# MAGIC %md
# MAGIC ## Procesamiento SCD2 de Clientes -> Selecciona datos de Clientes en capa bronce, los limpia y estandariza -> Copia datos a Clientes Plata -> Actualiza datos e ingresa nuevos aplicando SCD2
# MAGIC

# COMMAND ----------

from pyspark.sql import functions as F
df_bronce = spark.table("comercial.bronce.clientes")


# COMMAND ----------

display(df_bronce)

# COMMAND ----------

df_rename = (
    df_bronce
        .withColumnRenamed("cliente_id", "ClienteID")
        .withColumnRenamed("nombre", "Nombre")
        .withColumnRenamed("email", "Email")
        .withColumnRenamed("ciudad", "Ciudad")
        .withColumnRenamed("email", "Email")
        .withColumnRenamed("segmento", "Segmento")
        .withColumnRenamed("fecha_actualizacion", "FechaActualizacion")
        .withColumnRenamed("_archivo", "Archivo")
        .withColumnRenamed("_fecha_ingesta", "FechaIngesta")

)
print("Columnas en plata:", df_rename.columns)

# COMMAND ----------


df_sin_nulos = df_rename.filter(
    F.col("ClienteID").isNotNull() & (F.col("ClienteID") != "")
)


# COMMAND ----------

display(df_sin_nulos)

# COMMAND ----------

df_clean = (
    df_sin_nulos
        .withColumn("Nombre", F.initcap(F.trim("Nombre")))
        .withColumn("Ciudad", F.initcap(F.trim("Ciudad")))
        .withColumn("Email", F.lower(F.trim("Email")))
        .withColumn("Email", F.when(F.col("Email").rlike(r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$"), F.col("Email")))
        .withColumn("Segmento", F.initcap(F.trim("Segmento")))
)
df_clean.createOrReplaceTempView("vw_clientes")
display(df_clean)

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace temp view clientes_final as
# MAGIC with last_cleanup as (
# MAGIC     select ClienteID, Nombre, case when Email Like '%@%' then Email else NULL end as Email, Ciudad, Segmento, FechaActualizacion, Archivo, FechaIngesta
# MAGIC     from vw_clientes
# MAGIC )
# MAGIC select * except(n)
# MAGIC from (
# MAGIC   select *, row_number() OVER (PARTITION BY ClienteID, cast(FechaActualizacion as date) ORDER BY FechaActualizacion
# MAGIC  DESC) AS n
# MAGIC   FROM last_cleanup
# MAGIC )
# MAGIC WHERE n = 1; 

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from clientes_final

# COMMAND ----------

#%sql
#insert overwrite comercial.plata.clientesscd2(ClienteID, Nombre, Email, Ciudad, Segmento, FechaActualizacion, FechaIngesta)
#select ClienteID, Nombre, Email, Ciudad, Segmento,FechaActualizacion, FechaIngesta from clientes_final;

# COMMAND ----------

# MAGIC %sql
# MAGIC MERGE INTO comercial.plata.clientesscd2 AS t
# MAGIC USING (
# MAGIC   SELECT ClienteID AS llave, ClienteID,Nombre,Email,Ciudad,Segmento, FechaActualizacion FROM clientes_final WHERE FechaIngesta = (SELECT MAX(FechaIngesta) FROM clientes_final)        
# MAGIC   UNION ALL
# MAGIC   SELECT CAST(NULL AS STRING) AS llave, s.ClienteID, s.Nombre,s.Email, s.Ciudad, s.Segmento,s.FechaActualizacion                                    
# MAGIC   FROM clientes_final AS s JOIN comercial.plata.clientesscd2 AS v ON v.ClienteID = s.ClienteID AND v.EsActual
# MAGIC   WHERE s.FechaIngesta = (SELECT MAX(FechaIngesta) FROM clientes_final) AND (s.Segmento <> v.Segmento OR s.Ciudad <> v.Ciudad)
# MAGIC ) AS s
# MAGIC ON t.ClienteID = s.llave AND t.EsActual
# MAGIC WHEN MATCHED AND (t.Segmento <> s.Segmento OR t.ciudad <> s.ciudad) THEN
# MAGIC   UPDATE SET EsActual = false, FechaFin = s.FechaActualizacion                    
# MAGIC WHEN NOT MATCHED THEN
# MAGIC   INSERT (ClienteID, Nombre, Email, Ciudad, segmento, FechaInicio, FechaFin, EsActual)
# MAGIC   VALUES (s.ClienteID, s.Nombre, s.Email, s.Ciudad,s.segmento, s.FechaActualizacion, NULL, true);                

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from comercial.plata.clientesscd2

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from comercial.plata.clientesscd2
# MAGIC where EsActual=True;

# COMMAND ----------


