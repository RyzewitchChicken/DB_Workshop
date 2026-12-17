# Databricks notebook source
# MAGIC %md
# MAGIC ## Procesa archivos de cada volumen  y copia en sus respectivas tablas

# COMMAND ----------

# MAGIC %sql
# MAGIC COPY INTO comercial.bronce.productos
# MAGIC FROM (SELECT *, _metadata.file_name AS _archivo, current_timestamp() AS _fecha_ingesta
# MAGIC FROM '/Volumes/comercial/landing/archivos/productos/')
# MAGIC FILEFORMAT = CSV
# MAGIC FORMAT_OPTIONS ('header' = 'true', 'mergeSchema' = 'true')
# MAGIC COPY_OPTIONS ('mergeSchema' = 'true');

# COMMAND ----------

# MAGIC %sql
# MAGIC COPY INTO comercial.bronce.ventas
# MAGIC FROM (SELECT *, _metadata.file_name AS _archivo, current_timestamp() AS _fecha_ingesta
# MAGIC   FROM '/Volumes/comercial/landing/archivos/ventas/'
# MAGIC )
# MAGIC FILEFORMAT = CSV
# MAGIC FORMAT_OPTIONS ('header' = 'true')
# MAGIC COPY_OPTIONS ('mergeSchema' = 'true');

# COMMAND ----------

# MAGIC %sql
# MAGIC COPY INTO comercial.bronce.clientes
# MAGIC FROM (SELECT *, _metadata.file_name AS _archivo, current_timestamp() AS _fecha_ingesta
# MAGIC   FROM '/Volumes/comercial/landing/archivos/clientes/'
# MAGIC )
# MAGIC FILEFORMAT = CSV
# MAGIC FORMAT_OPTIONS ('header' = 'true')
# MAGIC COPY_OPTIONS ('mergeSchema' = 'true');

# COMMAND ----------


