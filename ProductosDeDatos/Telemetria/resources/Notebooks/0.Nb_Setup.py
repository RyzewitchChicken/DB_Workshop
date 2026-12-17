# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC ## Configuracion
# MAGIC ### Crea CATALOG Telemetria, Schemas de capa Bronce/Plata/Oro
# MAGIC ### Volumen de llegada de archivos
# MAGIC ### Volumen de guardado de checkpoints
# MAGIC ### Crea tablas plata de lecturas almacenadas en bronce

# COMMAND ----------

# MAGIC
# MAGIC %sql
# MAGIC CREATE CATALOG IF NOT EXISTS telemetria
# MAGIC   COMMENT 'Fuentes externas al lakehouse: archivos que entregan otros sistemas';
# MAGIC CREATE SCHEMA IF NOT EXISTS telemetria.landing
# MAGIC   COMMENT 'Schema de llegada de archivos';
# MAGIC CREATE SCHEMA IF NOT EXISTS telemetria.bronce
# MAGIC   COMMENT 'Capa bronce';
# MAGIC CREATE SCHEMA IF NOT EXISTS telemetria.plata
# MAGIC   COMMENT 'Capa Plata';
# MAGIC CREATE SCHEMA IF NOT EXISTS telemetria.oro
# MAGIC   COMMENT 'Capa oro';      
# MAGIC CREATE VOLUME IF NOT EXISTS telemetria.landing.archivos
# MAGIC   COMMENT 'Zona de llegada de los archivos del sistema origen';
# MAGIC CREATE VOLUME IF NOT EXISTS telemetria.bronce.checkpoints
# MAGIC   COMMENT 'Zona de llegada de los archivos leídos';  

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS telemetria.plata.lecturas (
# MAGIC   LecturaID              STRING NOT NULL COMMENT 'Identificador de lecturas',
# MAGIC   DispositivoID           STRING    COMMENT 'Identificador del dispositivo',
# MAGIC   FechaLectura            TIMESTAMP    COMMENT 'Fecha de la lectura del dispositivo',
# MAGIC   Temperatura           DOUBLE    COMMENT 'Temperatura medida',
# MAGIC   Humedad             DOUBLE    COMMENT 'Humedad medida',
# MAGIC   FechaIngesta         DATE      COMMENT 'fecha de ingesta en bronce'
# MAGIC
# MAGIC )
# MAGIC CLUSTER BY AUTO
# MAGIC COMMENT 'Datos de Ventas limpios, validados y sin duplicados (uno por número de identificación)'
# MAGIC TBLPROPERTIES (
# MAGIC   'delta.autoOptimize.optimizeWrite' = 'true',
# MAGIC   'delta.autoOptimize.autoCompact'   = 'true',
# MAGIC   'delta.enableChangeDataFeed'       = 'true',
# MAGIC   'clusterByAuto'                    = 'true'
# MAGIC );

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE VOLUME IF NOT EXISTS telemetria.plata.checkpoints;
