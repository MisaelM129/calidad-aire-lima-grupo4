/* =============================================================
   99_limpiar.sql - Limpieza total antes de reinstalar
   Ejecutar PRIMERO, y DESPUÉS ejecutar 00_T2_completo.sql
   ============================================================= */
USE DM_Calidad_Aire_Lima;
GO

/* 1. La tabla de hechos PRIMERO (sus FK bloquean lo demás) */
IF OBJECT_ID('dbo.Fact_Medicion_Calidad_Aire','U') IS NOT NULL DROP TABLE dbo.Fact_Medicion_Calidad_Aire;
GO

/* 2. Dimensiones */
IF OBJECT_ID('dbo.Dim_Tiempo','U') IS NOT NULL DROP TABLE dbo.Dim_Tiempo;
IF OBJECT_ID('dbo.Dim_Estacion','U') IS NOT NULL DROP TABLE dbo.Dim_Estacion;
IF OBJECT_ID('dbo.Dim_Contaminante','U') IS NOT NULL DROP TABLE dbo.Dim_Contaminante;
IF OBJECT_ID('dbo.Dim_Categoria_Calidad','U') IS NOT NULL DROP TABLE dbo.Dim_Categoria_Calidad;
IF OBJECT_ID('dbo.Dim_Condicion_Meteorologica','U') IS NOT NULL DROP TABLE dbo.Dim_Condicion_Meteorologica;
GO

/* 3. Staging */
IF OBJECT_ID('stg.Contaminantes_Crudo','U') IS NOT NULL DROP TABLE stg.Contaminantes_Crudo;
IF OBJECT_ID('stg.Meteorologia_Crudo','U') IS NOT NULL DROP TABLE stg.Meteorologia_Crudo;
IF OBJECT_ID('stg.Bitacora_Carga','U') IS NOT NULL DROP TABLE stg.Bitacora_Carga;
IF OBJECT_ID('stg.Rechazos_Calidad','U') IS NOT NULL DROP TABLE stg.Rechazos_Calidad;
GO

PRINT 'Limpieza completa. Ahora ejecuta 00_T2_completo.sql';
GO
