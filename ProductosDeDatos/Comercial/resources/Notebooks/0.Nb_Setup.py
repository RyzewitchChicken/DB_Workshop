# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC ## Configuracion
# MAGIC ### Crea CATALOG Comercial, Schemas de capa Bronce/Plata/Oro
# MAGIC ### Volumen de llegada de archivos para Clientes/Producots/Ventas
# MAGIC ### Crea tablas bronce para cada estructura de negocio y tablas plata SCD2

# COMMAND ----------

# MAGIC
# MAGIC %sql
# MAGIC CREATE CATALOG IF NOT EXISTS comercial
# MAGIC   COMMENT 'Fuentes externas al lakehouse: archivos que entregan otros sistemas';
# MAGIC CREATE SCHEMA IF NOT EXISTS comercial.landing
# MAGIC   COMMENT 'Schema de llegada de archivos';
# MAGIC CREATE SCHEMA IF NOT EXISTS comercial.bronce
# MAGIC   COMMENT 'Capa bronce';
# MAGIC CREATE SCHEMA IF NOT EXISTS comercial.plata
# MAGIC   COMMENT 'Capa Plata';
# MAGIC CREATE SCHEMA IF NOT EXISTS comercial.oro
# MAGIC   COMMENT 'Capa oro';      
# MAGIC CREATE VOLUME IF NOT EXISTS comercial.landing.archivos
# MAGIC   COMMENT 'Zona de llegada de los archivos del sistema origen';

# COMMAND ----------

#Volume Folders
dbutils.fs.mkdirs("/Volumes//comercial/landing/archivos/clientes")
dbutils.fs.mkdirs("/Volumes//comercial/landing/archivos/productos")
dbutils.fs.mkdirs("/Volumes//comercial/landing/archivos/ventas")

# COMMAND ----------

# MAGIC %sql
# MAGIC Create table comercial.bronce.ventas;
# MAGIC Create table comercial.bronce.clientes;
# MAGIC Create table comercial.bronce.productos;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS comercial.plata.ventas (
# MAGIC   VentaID              STRING NOT NULL COMMENT 'Identificador de ventas',
# MAGIC   FechaVenta           DATE    COMMENT 'Fecha de la venta realizada',
# MAGIC   ClienteID            STRING    COMMENT 'Identificador del cliente',
# MAGIC   ProductoID           STRING    COMMENT 'Identificador del producto',
# MAGIC   Cantidad             INT    COMMENT 'Cantidad de ventas',
# MAGIC   FechaIngesta         DATE      COMMENT 'fecha de ingesta en bronce',
# MAGIC   FechaProceso        DATE      COMMENT 'fecha de procesamiento en plata'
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
# MAGIC CREATE TABLE IF NOT EXISTS comercial.plata.productosSCD2 (
# MAGIC   ProductoID              STRING NOT NULL COMMENT 'Identificador del producto',
# MAGIC   Nombre           STRING    COMMENT 'Nombre del producto',
# MAGIC   Categoria            STRING    COMMENT 'Categoria del producto',
# MAGIC   Precio           INT    COMMENT 'Precio del producto',
# MAGIC   FechaActualizacion             DATE    COMMENT 'Fecha de actualizacion',
# MAGIC   Marca           STRING    COMMENT 'Marca del producto',
# MAGIC   FechaIngesta         DATE      COMMENT 'fecha de ingesta en bronce',
# MAGIC   FechaInicio         DATE      COMMENT 'fecha de procesamiento en plata',
# MAGIC   FechaFin            DATE      COMMENT 'fecha de nueva actualizacion',
# MAGIC   EsActual           BOOLEAN    COMMENT 'Indica si es el registro actualizado o no'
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
# MAGIC CREATE TABLE IF NOT EXISTS comercial.plata.clientesSCD2 (
# MAGIC   ClienteID              STRING NOT NULL COMMENT 'Identificador del cliente',
# MAGIC   Nombre           STRING    COMMENT 'Nombre del cliente',
# MAGIC   Email            STRING    COMMENT 'Email del cliente',
# MAGIC   Ciudad           STRING    COMMENT 'Ciudad del cliente',
# MAGIC   Segmento           STRING    COMMENT 'Segmento del cliente',
# MAGIC   FechaActualizacion   DATE    COMMENT 'Fecha de actualizacion',
# MAGIC   FechaIngesta         DATE      COMMENT 'fecha de ingesta en bronce',
# MAGIC   FechaInicio         DATE      COMMENT 'fecha de procesamiento en plata',
# MAGIC   FechaFin            DATE      COMMENT 'fecha de nueva actualizacion',
# MAGIC   EsActual           BOOLEAN    COMMENT 'Indica si es el registro actualizado o no'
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

#%sql
#DROP CATALOG comercial CASCADE;
