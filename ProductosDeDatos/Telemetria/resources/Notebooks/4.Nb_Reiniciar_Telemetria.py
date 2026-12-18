# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC ## Borrar
# MAGIC **Reinicio total, Elimina todo el CATALOG**
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC DROP CATALOG IF EXISTS telemetria CASCADE
