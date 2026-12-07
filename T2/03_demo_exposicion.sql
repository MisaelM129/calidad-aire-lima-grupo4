/* =============================================================
   03_demo_exposicion.sql - Guion de demostración para el T2
   Para SQL Server Management Studio (SSMS)
   Ejecutar cada bloque por separado delante del profesor
   ============================================================= */

/* ---------- 0. Verificación previa: ¿están los datos cargados? ---------- */
IF DB_ID('DM_Calidad_Aire_Lima') IS NULL
BEGIN
    PRINT 'ERROR: No existe la base de datos DM_Calidad_Aire_Lima.';
    PRINT 'Ejecuta primero: 99_limpiar.sql, 01_modelo_dimensional.sql y 02_cargar_datos.sql';
END
ELSE
BEGIN
    PRINT 'Base de datos encontrada. Verificando tablas...';
END
GO

USE DM_Calidad_Aire_Lima;
GO

IF OBJECT_ID('dbo.Fact_Medicion_Calidad_Aire', 'U') IS NULL
BEGIN
    PRINT 'ERROR: Las tablas no existen. Ejecuta primero 01_modelo_dimensional.sql y 02_cargar_datos.sql';
END
ELSE
BEGIN
    DECLARE @filas INT;
    SELECT @filas = COUNT(*) FROM dbo.Fact_Medicion_Calidad_Aire;
    IF @filas = 0
        PRINT 'ADVERTENCIA: Las tablas existen pero están VACÍAS. Ejecuta 02_cargar_datos.sql';
    ELSE
        PRINT CONCAT('OK: El hecho tiene ', @filas, ' filas cargadas. Puedes continuar con la demo.');
END
GO

/* ---------- 1. El modelo existe: tablas del Data Mart ---------- */
SELECT TABLE_SCHEMA, TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_SCHEMA, TABLE_NAME;
GO

/* ---------- 2. Datos cargados: conteo por tabla ---------- */
SELECT 'Dim_Tiempo' AS tabla, COUNT(*) AS filas FROM dbo.Dim_Tiempo
UNION ALL SELECT 'Dim_Estacion', COUNT(*) FROM dbo.Dim_Estacion
UNION ALL SELECT 'Dim_Contaminante', COUNT(*) FROM dbo.Dim_Contaminante
UNION ALL SELECT 'Dim_Categoria_Calidad', COUNT(*) FROM dbo.Dim_Categoria_Calidad
UNION ALL SELECT 'Dim_Condicion_Meteorologica', COUNT(*) FROM dbo.Dim_Condicion_Meteorologica
UNION ALL SELECT 'Fact_Medicion_Calidad_Aire', COUNT(*) FROM dbo.Fact_Medicion_Calidad_Aire;
GO

/* ---------- 3. Trazabilidad: de la fuente al hecho ---------- */
SELECT TOP 20
    e.nombre_estacion, t.fecha, t.hora, c.codigo AS contaminante,
    f.concentracion, cat.categoria, f.temperatura, f.humedad_relativa
FROM dbo.Fact_Medicion_Calidad_Aire f
JOIN dbo.Dim_Tiempo t           ON t.id_tiempo = f.id_tiempo
JOIN dbo.Dim_Estacion e          ON e.id_estacion = f.id_estacion
JOIN dbo.Dim_Contaminante c      ON c.id_contaminante = f.id_contaminante
JOIN dbo.Dim_Categoria_Calidad cat ON cat.id_categoria = f.id_categoria
ORDER BY t.fecha, t.hora, e.codigo_estacion;
GO

/* ---------- 4. Pregunta analítica: promedio por estación y contaminante ---------- */
SELECT e.nombre_estacion, c.codigo AS contaminante,
       ROUND(AVG(f.concentracion), 2) AS promedio_ugm3,
       c.eca_referencia AS eca
FROM dbo.Fact_Medicion_Calidad_Aire f
JOIN dbo.Dim_Estacion e     ON e.id_estacion = f.id_estacion
JOIN dbo.Dim_Contaminante c ON c.id_contaminante = f.id_contaminante
GROUP BY e.nombre_estacion, c.codigo, c.eca_referencia
ORDER BY promedio_ugm3 DESC;
GO
