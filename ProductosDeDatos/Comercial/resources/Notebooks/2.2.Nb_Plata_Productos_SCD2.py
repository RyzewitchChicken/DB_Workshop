# Databricks notebook source
# MAGIC %md
# MAGIC %md
# MAGIC ## Procesamiento SCD2 de Productos -> Selecciona datos de Productos en capa bronce, los limpia y estandariza -> Copia datos a Productos Plata -> Actualiza datos e ingresa nuevos aplicando SCD2
# MAGIC

# COMMAND ----------

from pyspark.sql import functions as F
df_bronce = spark.table("comercial.bronce.productos")


# COMMAND ----------

df_rename = (
    df_bronce
        .withColumnRenamed("producto_id", "ProductoID")
        .withColumnRenamed("nombre", "Nombre")
        .withColumnRenamed("categoria", "Categoria")
        .withColumnRenamed("precio", "Precio")
        .withColumnRenamed("marca", "Marca")
        .withColumnRenamed("fecha_actualizacion", "FechaActualizacion")
        .withColumnRenamed("_archivo", "Archivo")
        .withColumnRenamed("_fecha_ingesta", "FechaIngesta")

)
print("Columnas en plata:", df_rename.columns)

# COMMAND ----------


df_sin_nulos = df_rename.filter(
    F.col("ProductoID").isNotNull() & (F.col("ProductoID") != "") & (F.col("Precio") > 0)
)


# COMMAND ----------

df_clean = (
    df_sin_nulos
        .withColumn("Nombre", F.initcap(F.trim("Nombre")))
        .withColumn("Categoria", F.initcap(F.trim("Categoria")))
        .withColumn("Precio", F.col("Precio").cast("decimal(12,2)"))
)
df_clean.createOrReplaceTempView("vw_productos")
display(df_clean)

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace temp view productos_final as
# MAGIC with last_cleanup as (
# MAGIC     select *
# MAGIC     from vw_productos
# MAGIC )
# MAGIC select * except(n)
# MAGIC from (
# MAGIC   select *, row_number() OVER (PARTITION BY ProductoID, cast(FechaActualizacion as date) ORDER BY FechaActualizacion
# MAGIC  DESC) AS n
# MAGIC   FROM last_cleanup
# MAGIC )
# MAGIC WHERE n = 1; 

# COMMAND ----------

# MAGIC %sql
# MAGIC MERGE WITH SCHEMA EVOLUTION INTO comercial.plata.productosscd2 AS t
# MAGIC USING (
# MAGIC   SELECT ProductoID AS llave, ProductoID,Nombre,Categoria,Precio, FechaActualizacion FROM productos_final WHERE FechaIngesta = (SELECT MAX(FechaIngesta) FROM productos_final)        
# MAGIC   UNION ALL
# MAGIC   SELECT CAST(NULL AS STRING) AS llave, s.ProductoID, s.Nombre,s.Categoria, s.Precio, s.FechaActualizacion                                    
# MAGIC   FROM productos_final AS s JOIN comercial.plata.productosscd2 AS v ON v.ProductoID = s.ProductoID AND v.EsActual
# MAGIC   WHERE s.FechaIngesta = (SELECT MAX(FechaIngesta) FROM productos_final) AND (s.Categoria <> v.Categoria OR s.Precio <> v.Precio)
# MAGIC ) AS s
# MAGIC ON t.ProductoID = s.llave AND t.EsActual
# MAGIC WHEN MATCHED AND (t.Categoria <> s.Categoria OR t.Precio <> s.Precio) THEN
# MAGIC   UPDATE SET EsActual = false, FechaFin = s.FechaActualizacion                    
# MAGIC WHEN NOT MATCHED THEN
# MAGIC   INSERT (ProductoID, Nombre, Categoria, Precio, FechaInicio, FechaFin, EsActual)
# MAGIC   VALUES (s.ProductoID, s.Nombre, s.Categoria, s.Precio, s.FechaActualizacion, NULL, true);                

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from comercial.plata.productosscd2

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from comercial.plata.productosscd2
# MAGIC where EsActual=True;
