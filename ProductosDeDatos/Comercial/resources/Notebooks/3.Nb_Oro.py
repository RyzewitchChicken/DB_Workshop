# Databricks notebook source
# MAGIC %md
# MAGIC ## Data procesada de Plata. Permite obtener:
# MAGIC - Ventas Diarias
# MAGIC - Ventas por Ciudad
# MAGIC - Ranking de productos
# MAGIC - Top cliente
# MAGIC
# MAGIC ### Procesar para cualquier necesidad de negocio
# MAGIC
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE comercial.oro.ventas_diarias
# MAGIC COMMENT 'Dimensión de clientes final'
# MAGIC TBLPROPERTIES ('capa' = 'oro', 'producto' = 'clientes')
# MAGIC AS
# MAGIC WITH base as (
# MAGIC     select  DISTINCT v.VentaID,v.FechaVenta,v.ClienteID,v.ProductoID,v.Cantidad,c.Ciudad, p.Precio, v.Cantidad * p.Precio as Monto from comercial.plata.ventas v join comercial.plata.clientesscd2 c on v.ClienteID = c.ClienteID join comercial.plata.productosscd2 p on v.ProductoID = p.ProductoID 
# MAGIC     where c.FechaInicio <= v.FechaVenta and (c.FechaFin is null or v.FechaVenta < c.FechaFin) and p.FechaInicio <= v.FechaVenta and (p.FechaFin is null or v.FechaVenta < p.FechaFin)
# MAGIC ),
# MAGIC resumen_diario AS (
# MAGIC     SELECT 
# MAGIC         FechaVenta,
# MAGIC         COUNT(VentaID) AS numero_ventas,
# MAGIC         SUM(Cantidad) AS unidades,
# MAGIC         SUM(Monto) AS monto_total,
# MAGIC         ROUND(SUM(Monto) / COUNT(VentaID), 2) AS ticket_promedio
# MAGIC     FROM base
# MAGIC     GROUP BY FechaVenta
# MAGIC )
# MAGIC SELECT 
# MAGIC     FechaVenta,
# MAGIC     numero_ventas,
# MAGIC     unidades,
# MAGIC     monto_total,
# MAGIC     ticket_promedio,
# MAGIC     SUM(monto_total) OVER (
# MAGIC         ORDER BY FechaVenta ASC 
# MAGIC         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
# MAGIC     ) AS monto_acumulado
# MAGIC FROM resumen_diario
# MAGIC ORDER BY FechaVenta ASC; 

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from comercial.oro.ventas_diarias

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE comercial.oro.ventas_por_ciudad
# MAGIC COMMENT 'Dimensión de ventas por ciudad'
# MAGIC TBLPROPERTIES ('capa' = 'oro', 'producto' = 'clientes')
# MAGIC AS
# MAGIC WITH base AS (
# MAGIC     select  DISTINCT v.VentaID,v.FechaVenta,v.ClienteID,v.ProductoID,v.Cantidad,c.Ciudad, p.Precio, v.Cantidad * p.Precio as Monto from comercial.plata.ventas v join comercial.plata.clientesscd2 c on v.ClienteID = c.ClienteID join comercial.plata.productosscd2 p on v.ProductoID = p.ProductoID 
# MAGIC     where c.FechaInicio <= v.FechaVenta and (c.FechaFin is null or v.FechaVenta < c.FechaFin) and p.FechaInicio <= v.FechaVenta and (p.FechaFin is null or v.FechaVenta < p.FechaFin)
# MAGIC ),
# MAGIC agregado_diario_ciudad AS (
# MAGIC     SELECT 
# MAGIC         FechaVenta,
# MAGIC         Ciudad,
# MAGIC         COUNT(VentaID) AS numero_ventas,
# MAGIC         SUM(Cantidad) AS unidades,
# MAGIC         SUM(Monto) AS monto_total
# MAGIC     FROM base
# MAGIC     GROUP BY FechaVenta, Ciudad
# MAGIC )
# MAGIC SELECT 
# MAGIC     FechaVenta,
# MAGIC     Ciudad,
# MAGIC     numero_ventas,
# MAGIC     unidades,
# MAGIC     monto_total,
# MAGIC     ROUND(monto_total * 100.0 / SUM(monto_total) OVER (PARTITION BY FechaVenta), 2) AS participacion_dia_pct,
# MAGIC     ROUND(monto_total * 100.0 / SUM(monto_total) OVER (), 2) AS participacion_total_pct
# MAGIC FROM agregado_diario_ciudad
# MAGIC ORDER BY FechaVenta ASC, monto_total DESC;

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from comercial.oro.ventas_por_ciudad

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE comercial.oro.ranking_productos
# MAGIC COMMENT 'Dimensión de ranking de productos'
# MAGIC TBLPROPERTIES ('capa' = 'oro', 'producto' = 'clientes')
# MAGIC AS
# MAGIC WITH base AS (
# MAGIC     select  DISTINCT v.VentaID,v.FechaVenta,v.ClienteID,v.ProductoID,v.Cantidad,c.Ciudad, p.Precio, v.Cantidad * p.Precio as Monto, p.Nombre from comercial.plata.ventas v join comercial.plata.clientesscd2 c on v.ClienteID = c.ClienteID join comercial.plata.productosscd2 p on v.ProductoID = p.ProductoID 
# MAGIC     where c.FechaInicio <= v.FechaVenta and (c.FechaFin is null or v.FechaVenta < c.FechaFin) and p.FechaInicio <= v.FechaVenta and (p.FechaFin is null or v.FechaVenta < p.FechaFin)
# MAGIC ),
# MAGIC agregado_producto AS (
# MAGIC     SELECT 
# MAGIC         ProductoID,
# MAGIC         Nombre,
# MAGIC         SUM(Cantidad) AS unidades,
# MAGIC         SUM(Monto) AS monto_total
# MAGIC     FROM base
# MAGIC     GROUP BY ProductoID, Nombre
# MAGIC )
# MAGIC SELECT 
# MAGIC     DENSE_RANK() OVER (ORDER BY monto_total DESC, unidades DESC) AS puesto,
# MAGIC     Nombre,
# MAGIC     unidades,
# MAGIC     monto_total
# MAGIC FROM agregado_producto
# MAGIC ORDER BY puesto ASC;

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from comercial.oro.ranking_productos
# MAGIC

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE comercial.oro.clientes_top
# MAGIC COMMENT 'Dimensión de clientes top por ciudad vigente'
# MAGIC TBLPROPERTIES ('capa' = 'oro', 'producto' = 'clientes')
# MAGIC AS
# MAGIC WITH base AS (
# MAGIC     select  DISTINCT v.VentaID,v.FechaVenta,v.ClienteID,v.ProductoID,v.Cantidad,c.Ciudad, p.Precio, v.Cantidad * p.Precio as Monto, c.EsActual, c.Nombre from comercial.plata.ventas v join comercial.plata.clientesscd2 c on v.ClienteID = c.ClienteID join comercial.plata.productosscd2 p on v.ProductoID = p.ProductoID 
# MAGIC     where c.FechaInicio <= v.FechaVenta and (c.FechaFin is null or v.FechaVenta < c.FechaFin) and p.FechaInicio <= v.FechaVenta and (p.FechaFin is null or v.FechaVenta < p.FechaFin)
# MAGIC ),
# MAGIC ciudad_vigente_cliente AS (
# MAGIC     SELECT DISTINCT
# MAGIC         ClienteID, Nombre,
# MAGIC         Ciudad AS ciudad_vigente
# MAGIC     FROM base
# MAGIC     WHERE EsActual = TRUE
# MAGIC ),
# MAGIC metricas_cliente AS (
# MAGIC     SELECT 
# MAGIC         v.ClienteID,
# MAGIC         v.Nombre,
# MAGIC         c.ciudad_vigente,
# MAGIC         COUNT(v.VentaID) AS compras,
# MAGIC         SUM(v.Cantidad) AS unidades,
# MAGIC         SUM(v.Monto) AS monto_total
# MAGIC     FROM base v
# MAGIC     INNER JOIN ciudad_vigente_cliente c
# MAGIC         ON v.ClienteID = c.ClienteID
# MAGIC     GROUP BY v.ClienteID, v.Nombre, c.ciudad_vigente
# MAGIC )
# MAGIC SELECT 
# MAGIC     ciudad_vigente,
# MAGIC     DENSE_RANK() OVER (
# MAGIC         PARTITION BY ciudad_vigente 
# MAGIC         ORDER BY monto_total DESC, compras DESC
# MAGIC     ) AS puesto,
# MAGIC     ClienteID,
# MAGIC     Nombre,
# MAGIC     compras,
# MAGIC     unidades,
# MAGIC     monto_total
# MAGIC FROM metricas_cliente
# MAGIC ORDER BY ciudad_vigente ASC, puesto ASC;

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from comercial.oro.clientes_top

# COMMAND ----------


