# Databricks notebook source
# MAGIC %md
# MAGIC
# MAGIC ## Procesamiento de Ventas -> Selecciona datos de Ventas en capa bronce, los limpia y estandariza -> Copia datos a Ventas Plata -> Actualiza datos e ingresa nuevos -> Procesa ventas mediante FK de Cliente y Producto
# MAGIC

# COMMAND ----------

from pyspark.sql import functions as F
df_bronce = spark.table("comercial.bronce.ventas")


# COMMAND ----------

display(df_bronce)

# COMMAND ----------

df_rename = (
    df_bronce
        .withColumnRenamed("producto_id", "ProductoID")
        .withColumnRenamed("venta_id", "VentaID")
        .withColumnRenamed("fecha_venta", "FechaVenta")
        .withColumnRenamed("cliente_id", "ClienteID")
        .withColumnRenamed("cantidad", "Cantidad")
        .withColumnRenamed("fecha_actualizacion", "FechaActualizacion")
        .withColumnRenamed("_archivo", "Archivo")
        .withColumnRenamed("_fecha_ingesta", "FechaIngesta")

)
print("Columnas en plata:", df_rename.columns)

# COMMAND ----------


df_sin_nulos = df_rename.filter(
    F.col("ProductoID").isNotNull() & (F.col("ProductoID") != "") & (F.col("Cantidad") > 0) & F.col("ClienteID").isNotNull() & (F.col("ClienteID") != "")
)

# COMMAND ----------

display(df_sin_nulos)

# COMMAND ----------

df_clean=df_sin_nulos.dropDuplicates(["VentaID"])

# COMMAND ----------

df_clean = (
    df_sin_nulos
        .withColumn("Cantidad", F.col("Cantidad").cast("int"))
        .withColumn("FechaVenta", F.col("FechaVenta").cast("timestamp"))
)
df_clean.createOrReplaceTempView("vw_ventas")
display(df_clean)

# COMMAND ----------



# COMMAND ----------

# MAGIC %sql
# MAGIC MERGE INTO comercial.plata.ventas AS t
# MAGIC USING vw_ventas AS s
# MAGIC ON t.VentaID = s.VentaID
# MAGIC WHEN NOT MATCHED THEN
# MAGIC   INSERT (VentaID, FechaVenta, ClienteID, ProductoID, Cantidad, FechaIngesta)
# MAGIC   VALUES (s.VentaID, s.FechaVenta, s.ClienteID, s.ProductoID, s.Cantidad, s.FechaIngesta);

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from comercial.plata.ventas

# COMMAND ----------

# MAGIC %sql
# MAGIC select v.VentaID,v.FechaVenta,v.ClienteID,v.ProductoID,v.Cantidad,c.Ciudad, p.Precio, v.Cantidad * p.Precio as Monto from comercial.plata.ventas v join comercial.plata.clientesscd2 c on v.ClienteID = c.ClienteID join comercial.plata.productosscd2 p on v.ProductoID = p.ProductoID 
# MAGIC where c.FechaInicio <= v.FechaVenta and (c.FechaFin is null or v.FechaVenta < c.FechaFin) and p.FechaInicio <= v.FechaVenta and (p.FechaFin is null or v.FechaVenta < p.FechaFin)
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TEMPORARY VIEW temp_ventas AS
# MAGIC select v.VentaID,v.FechaVenta,v.ClienteID,v.ProductoID,v.Cantidad,c.Ciudad, p.Precio, v.Cantidad * p.Precio as Monto from comercial.plata.ventas v join comercial.plata.clientesscd2 c on v.ClienteID = c.ClienteID join comercial.plata.productosscd2 p on v.ProductoID = p.ProductoID 
# MAGIC where c.FechaInicio <= v.FechaVenta and (c.FechaFin is null or v.FechaVenta < c.FechaFin) and p.FechaInicio <= v.FechaVenta and (p.FechaFin is null or v.FechaVenta < p.FechaFin)
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC select sum(Monto) from temp_ventas

# COMMAND ----------


