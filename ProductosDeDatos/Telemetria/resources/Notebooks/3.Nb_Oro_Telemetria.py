# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC ## Data procesada de Plata. Permite obtener:
# MAGIC - Ultima lectura de cada dipositivo
# MAGIC - Tendencias
# MAGIC - Resumen en bloques de 10 minutos para cada sensor
# MAGIC
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC
# MAGIC CREATE OR REPLACE TABLE telemetria.oro.ultima_lectura_dispositivo
# MAGIC AS
# MAGIC WITH last_read AS (
# MAGIC     SELECT
# MAGIC         LecturaID,
# MAGIC         DispositivoID,
# MAGIC         FechaLectura,
# MAGIC         Temperatura,
# MAGIC         Humedad,
# MAGIC         FechaIngesta,
# MAGIC         CASE
# MAGIC             WHEN Temperatura > 30.0 THEN 'Alerta'
# MAGIC             ELSE 'Normal'
# MAGIC         END AS EstadoTermico,
# MAGIC         ROW_NUMBER() OVER (
# MAGIC             PARTITION BY DispositivoID
# MAGIC             ORDER BY
# MAGIC                 FechaLectura DESC,
# MAGIC                 FechaIngesta DESC,
# MAGIC                 LecturaID DESC
# MAGIC         ) AS r
# MAGIC     FROM telemetria.plata.lecturas
# MAGIC )
# MAGIC SELECT
# MAGIC  *
# MAGIC FROM last_read
# MAGIC WHERE r = 1;

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from telemetria.oro.ultima_lectura_dispositivo

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE telemetria.oro.tendencia_lecturas 
# MAGIC AS
# MAGIC SELECT
# MAGIC     LecturaID,
# MAGIC     DispositivoID,
# MAGIC     FechaLectura,
# MAGIC     Temperatura,
# MAGIC     Humedad,
# MAGIC     FechaIngesta,
# MAGIC     LAG(Temperatura, 1) OVER (
# MAGIC         PARTITION BY DispositivoID
# MAGIC         ORDER BY FechaLectura ASC, FechaIngesta ASC, LecturaID ASC
# MAGIC     ) AS TemperaturaAnterior,
# MAGIC     ROUND(
# MAGIC         Temperatura - LAG(Temperatura, 1) OVER (
# MAGIC             PARTITION BY DispositivoID
# MAGIC             ORDER BY FechaLectura ASC, FechaIngesta ASC, LecturaID ASC
# MAGIC         ),
# MAGIC         2
# MAGIC     ) AS CambioTemperatura,
# MAGIC     ROUND(
# MAGIC         AVG(Temperatura) OVER (
# MAGIC             PARTITION BY DispositivoID
# MAGIC             ORDER BY FechaLectura ASC, FechaIngesta ASC, LecturaID ASC
# MAGIC             ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
# MAGIC         ),
# MAGIC         2
# MAGIC     ) AS MediaUltimasLecturas
# MAGIC FROM telemetria.plata.lecturas;

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from telemetria.oro.tendencia_lecturas

# COMMAND ----------

# MAGIC %sql
# MAGIC
# MAGIC CREATE OR REPLACE TABLE telemetria.oro.resumen_10_minutos 
# MAGIC AS
# MAGIC SELECT
# MAGIC     DispositivoID,
# MAGIC     window(CAST(FechaLectura AS TIMESTAMP), '10 minutes').start AS InicioBloque10Min,
# MAGIC     window(CAST(FechaLectura AS TIMESTAMP), '10 minutes').end AS FinBloque10Min,
# MAGIC     COUNT(*) AS TotalLecturas,
# MAGIC     ROUND(AVG(Temperatura), 2) AS TemperaturaPromedio,
# MAGIC     MAX(Temperatura) AS TemperaturaMaxima,
# MAGIC     SUM(CASE WHEN Temperatura > 30.0 THEN 1 ELSE 0 END) AS LecturasAlerta
# MAGIC FROM telemetria.plata.lecturas
# MAGIC GROUP BY
# MAGIC     DispositivoID,
# MAGIC     window(CAST(FechaLectura AS TIMESTAMP), '10 minutes')
# MAGIC ORDER BY
# MAGIC     DispositivoID,
# MAGIC     InicioBloque10Min;

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from telemetria.oro.resumen_10_minutos;

# COMMAND ----------


