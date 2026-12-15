# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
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
