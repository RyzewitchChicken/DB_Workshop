# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC ## !!!!!!!!!!!!CUIDADO!!!!!!!!!!!!!!!!!!!!!
# MAGIC ## El siguiente codigo elimina todo el CATALOG
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC DROP CATALOG IF EXISTS comercial CASCADE
