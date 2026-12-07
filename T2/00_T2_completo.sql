/* =====================================================================
   PROYECTO INTEGRAL DE INTELIGENCIA DE NEGOCIOS Y ANALÍTICA DE DATOS
   Curso: Base de Datos Avanzadas y Big Data (UPN 2026-2)
   Grupo 4 - Caso 8: Calidad del aire en Lima Metropolitana
   Archivo: 01_modelo_dimensional.sql
   Motor objetivo: SQL Server
   Enfoque: Kimball (bottom-up) - Esquema estrella - Data Mart

   GRANO DE LA TABLA DE HECHOS:
   Una fila = UNA estación + UNA hora + UN contaminante.
   (Ej.: estación "ATE", 2024-07-04 10:00, contaminante "PM2.5")

   DECISIÓN DE DISEÑO (documentada):
   Las variables meteorológicas (temperatura, humedad relativa,
   precipitación) se almacenan como MEDIDAS de contexto en la tabla de
   hechos porque comparten el grano estación-hora. Se repiten por
   contaminante dentro de la misma hora; esto es intencional y está
   documentado, no es un error de modelado: permite correlacionar
   concentración vs. condición meteorológica sin un join adicional.
   La dimensión Dim_Condicion_Meteorologica aporta las bandas
   cualitativas (frío/templado/cálido, etc.) para el análisis.
   ===================================================================== */

USE master;
GO

IF DB_ID('DM_Calidad_Aire_Lima') IS NULL
    CREATE DATABASE DM_Calidad_Aire_Lima;
GO

USE DM_Calidad_Aire_Lima;
GO

/* Limpieza previa: la tabla de hechos se elimina PRIMERO porque sus
   claves foráneas bloquean el DROP de las dimensiones */
IF OBJECT_ID('dbo.Fact_Medicion_Calidad_Aire','U') IS NOT NULL DROP TABLE dbo.Fact_Medicion_Calidad_Aire;
GO

/* ---------------- ESQUEMA STAGING (área de preparación) ---------------- */
IF NOT EXISTS (SELECT * FROM sys.schemas WHERE name = 'stg')
    EXEC('CREATE SCHEMA stg');
GO

/* Staging: datos crudos de contaminantes (fuente 1 - SENAMHI) */
IF OBJECT_ID('stg.Contaminantes_Crudo','U') IS NOT NULL DROP TABLE stg.Contaminantes_Crudo;
CREATE TABLE stg.Contaminantes_Crudo (
    id_carga            INT            NOT NULL,      -- FK lógica a Bitacora_Carga
    codigo_estacion     VARCHAR(10)  NULL,           -- ej. 'ATE'
    fecha               DATE         NULL,
    hora                TINYINT      NULL,           -- 0..23
    contaminante        VARCHAR(10)  NULL,           -- 'PM10','PM2.5','NO2'
    concentracion       DECIMAL(10,2) NULL,          -- µg/m3
    fila_origen         INT          NOT NULL        -- nro. de fila en el CSV
);

/* Staging: datos crudos meteorológicos (fuente 2 - SENAMHI) */
IF OBJECT_ID('stg.Meteorologia_Crudo','U') IS NOT NULL DROP TABLE stg.Meteorologia_Crudo;
CREATE TABLE stg.Meteorologia_Crudo (
    id_carga            INT            NOT NULL,
    codigo_estacion     VARCHAR(10)  NULL,
    fecha               DATE         NULL,
    hora                TINYINT      NULL,
    temperatura         DECIMAL(5,2)  NULL,           -- °C
    humedad_relativa    DECIMAL(5,2)  NULL,           -- %
    precipitacion       DECIMAL(8,2)  NULL,           -- mm
    fila_origen         INT          NOT NULL
);

/* Bitácora de cargas del ETL */
IF OBJECT_ID('stg.Bitacora_Carga','U') IS NOT NULL DROP TABLE stg.Bitacora_Carga;
CREATE TABLE stg.Bitacora_Carga (
    id_carga            INT IDENTITY(1,1) PRIMARY KEY,
    fecha_carga         DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    archivo_origen      VARCHAR(255) NOT NULL,
    filas_leidas        INT NULL,
    filas_rechazadas    INT NULL,
    filas_cargadas      INT NULL,
    estado              VARCHAR(20) NOT NULL,        -- 'OK','OK_CON_RECHAZOS','ERROR'
    observaciones       VARCHAR(500) NULL
);

/* Rechazos de calidad de datos (evidencia de validación) */
IF OBJECT_ID('stg.Rechazos_Calidad','U') IS NOT NULL DROP TABLE stg.Rechazos_Calidad;
CREATE TABLE stg.Rechazos_Calidad (
    id_rechazo          INT IDENTITY(1,1) PRIMARY KEY,
    id_carga            INT NOT NULL,
    tabla_origen        VARCHAR(50) NOT NULL,        -- 'Contaminantes' | 'Meteorologia'
    fila_origen         INT NOT NULL,
    regla_violada       VARCHAR(20) NOT NULL,        -- 'RC-01'...'RC-05'
    descripcion         VARCHAR(300) NOT NULL,
    valor_encontrado    VARCHAR(100) NULL
);
GO

/* ============================ DIMENSIONES ============================ */

/* Dimensión 1: TIEMPO (una fila por cada hora del periodo de análisis) */
IF OBJECT_ID('dbo.Dim_Tiempo','U') IS NOT NULL DROP TABLE dbo.Dim_Tiempo;
CREATE TABLE dbo.Dim_Tiempo (
    id_tiempo       INT PRIMARY KEY,          -- formato AAAAMMDDHH ej. 2024070410
    fecha           DATE NOT NULL,
    hora            TINYINT NOT NULL,         -- 0..23
    dia             TINYINT NOT NULL,
    mes             TINYINT NOT NULL,
    nombre_mes      VARCHAR(20) NOT NULL,
    anio            SMALLINT NOT NULL,
    trimestre       TINYINT NOT NULL,
    dia_semana      TINYINT NOT NULL,         -- 1=lunes..7=domingo
    nombre_dia      VARCHAR(20) NOT NULL,
    es_fin_semana   BIT NOT NULL,             -- 1 = sábado/domingo
    turno_dia       VARCHAR(20) NOT NULL      -- 'Madrugada','Mañana','Tarde','Noche'
);

/* Dimensión 2: ESTACIÓN DE MONITOREO */
IF OBJECT_ID('dbo.Dim_Estacion','U') IS NOT NULL DROP TABLE dbo.Dim_Estacion;
CREATE TABLE dbo.Dim_Estacion (
    id_estacion     INT IDENTITY(1,1) PRIMARY KEY,
    codigo_estacion VARCHAR(10) NOT NULL UNIQUE,  -- 'ATE','SBJ','CDM','STA','VMT','HCH','SJL','SMP','CRB','PPD'
    nombre_estacion VARCHAR(80) NOT NULL,
    distrito        VARCHAR(60) NOT NULL,
    zona            VARCHAR(20) NOT NULL,         -- 'Lima Norte','Lima Centro','Lima Este','Lima Sur'
    latitud         DECIMAL(9,6) NULL,
    longitud        DECIMAL(9,6) NULL
);

/* Dimensión 3: CONTAMINANTE */
IF OBJECT_ID('dbo.Dim_Contaminante','U') IS NOT NULL DROP TABLE dbo.Dim_Contaminante;
CREATE TABLE dbo.Dim_Contaminante (
    id_contaminante INT IDENTITY(1,1) PRIMARY KEY,
    codigo          VARCHAR(10) NOT NULL UNIQUE,  -- 'PM10','PM2.5','NO2'
    nombre          VARCHAR(60) NOT NULL,
    tipo            VARCHAR(20) NOT NULL,         -- 'Particulado' | 'Gaseoso'
    unidad_medida   VARCHAR(10) NOT NULL,         -- 'µg/m3'
    eca_referencia  DECIMAL(10,2) NOT NULL        -- ECA Perú (D.S. 003-2017-MINAM): PM10=100 (24h), PM2.5=50 (24h), NO2=200 (1h)
);

/* Dimensión 4: CATEGORÍA DE CALIDAD DEL AIRE (derivada por umbrales) */
IF OBJECT_ID('dbo.Dim_Categoria_Calidad','U') IS NOT NULL DROP TABLE dbo.Dim_Categoria_Calidad;
CREATE TABLE dbo.Dim_Categoria_Calidad (
    id_categoria    INT IDENTITY(1,1) PRIMARY KEY,
    codigo_contaminante VARCHAR(10) NOT NULL,     -- a qué contaminante aplica el rango
    categoria       VARCHAR(40) NOT NULL,         -- 'Buena','Moderada','Insalubre para grupos sensibles','Insalubre'
    rango_min       DECIMAL(10,2) NOT NULL,       -- µg/m3
    rango_max       DECIMAL(10,2) NULL,           -- NULL = sin tope
    descripcion     VARCHAR(200) NULL
);

/* Dimensión 5: CONDICIÓN METEOROLÓGICA (bandas cualitativas) */
IF OBJECT_ID('dbo.Dim_Condicion_Meteorologica','U') IS NOT NULL DROP TABLE dbo.Dim_Condicion_Meteorologica;
CREATE TABLE dbo.Dim_Condicion_Meteorologica (
    id_condicion        INT IDENTITY(1,1) PRIMARY KEY,
    rango_temperatura   VARCHAR(30) NOT NULL,     -- 'Frío (<18°C)','Templado (18-24°C)','Cálido (>24°C)'
    rango_humedad       VARCHAR(30) NOT NULL,     -- 'Baja (<60%)','Media (60-80%)','Alta (>80%)'
    condicion_lluvia    VARCHAR(30) NOT NULL,     -- 'Sin lluvia','Lluvia ligera','Lluvia'
    descripcion         VARCHAR(200) NULL
);
GO

/* ========================= TABLA DE HECHOS ========================= */

IF OBJECT_ID('dbo.Fact_Medicion_Calidad_Aire','U') IS NOT NULL DROP TABLE dbo.Fact_Medicion_Calidad_Aire;
CREATE TABLE dbo.Fact_Medicion_Calidad_Aire (
    -- Claves foráneas (dimensiones)
    id_tiempo               INT NOT NULL,
    id_estacion             INT NOT NULL,
    id_contaminante         INT NOT NULL,
    id_categoria            INT NOT NULL,
    id_condicion            INT NOT NULL,

    -- Medidas del contaminante
    concentracion           DECIMAL(10,2) NOT NULL,   -- µg/m3 (medida principal, aditiva en promedios)

    -- Medidas de contexto meteorológico (grano estación-hora; se repiten por contaminante - ver nota de diseño)
    temperatura             DECIMAL(5,2)  NULL,       -- °C
    humedad_relativa        DECIMAL(5,2)  NULL,       -- %
    precipitacion           DECIMAL(8,2)  NULL,       -- mm

    -- Trazabilidad
    id_carga                INT NOT NULL,

    CONSTRAINT PK_Fact_Medicion PRIMARY KEY (id_tiempo, id_estacion, id_contaminante),
    CONSTRAINT FK_Fact_Tiempo      FOREIGN KEY (id_tiempo)       REFERENCES dbo.Dim_Tiempo(id_tiempo),
    CONSTRAINT FK_Fact_Estacion    FOREIGN KEY (id_estacion)     REFERENCES dbo.Dim_Estacion(id_estacion),
    CONSTRAINT FK_Fact_Contaminante FOREIGN KEY (id_contaminante) REFERENCES dbo.Dim_Contaminante(id_contaminante),
    CONSTRAINT FK_Fact_Categoria   FOREIGN KEY (id_categoria)    REFERENCES dbo.Dim_Categoria_Calidad(id_categoria),
    CONSTRAINT FK_Fact_Condicion   FOREIGN KEY (id_condicion)    REFERENCES dbo.Dim_Condicion_Meteorologica(id_condicion),
    CONSTRAINT CK_Fact_Concentracion_NoNegativa CHECK (concentracion >= 0)
);
GO

/* Índices para consultas analíticas típicas (por tiempo y estación) */
CREATE NONCLUSTERED INDEX IX_Fact_Tiempo_Estacion
    ON dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion);
CREATE NONCLUSTERED INDEX IX_Fact_Contaminante
    ON dbo.Fact_Medicion_Calidad_Aire (id_contaminante);
GO

/* ============ CARGA INICIAL DE DIMENSIONES (datos maestros) ============ */

/* Estaciones de la red REMCA - Lima Metropolitana (SENAMHI) */
INSERT INTO dbo.Dim_Estacion (codigo_estacion, nombre_estacion, distrito, zona, latitud, longitud) VALUES
('ATE','Ate','Ate','Lima Este',-12.0260,-76.9260),
('SBJ','San Borja','San Borja','Lima Centro',-12.0960,-77.0050),
('CDM','Campo de Marte','Jesús María','Lima Centro',-12.0720,-77.0460),
('STA','Santa Anita','Santa Anita','Lima Este',-12.0440,-76.9710),
('VMT','Villa María del Triunfo','Villa María del Triunfo','Lima Sur',-12.1650,-76.9430),
('HCH','Huachipa','Lurigancho','Lima Este',-11.9900,-76.9300),
('SJL','San Juan de Lurigancho','San Juan de Lurigancho','Lima Este',-12.0000,-77.0000),
('SMP','San Martín de Porres','San Martín de Porres','Lima Norte',-11.9900,-77.0600),
('CRB','Carabayllo','Carabayllo','Lima Norte',-11.8700,-77.0300),
('PPD','Puente Piedra','Puente Piedra','Lima Norte',-11.8600,-77.0700);
GO

/* Contaminantes con su ECA de referencia (D.S. N° 003-2017-MINAM) */
INSERT INTO dbo.Dim_Contaminante (codigo, nombre, tipo, unidad_medida, eca_referencia) VALUES
('PM10','Material particulado menor a 10 micras','Particulado','µg/m3',100.00),
('PM2.5','Material particulado menor a 2.5 micras','Particulado','µg/m3',50.00),
('NO2','Dióxido de nitrógeno','Gaseoso','µg/m3',200.00);
GO

/* Categorías de calidad del aire por contaminante (umbrales basados en ECA/ICA-EPA) */
INSERT INTO dbo.Dim_Categoria_Calidad (codigo_contaminante, categoria, rango_min, rango_max, descripcion) VALUES
-- PM10 (ECA 24h = 100 µg/m3)
('PM10','Buena',0,54,'Concentración baja, sin riesgo significativo'),
('PM10','Moderada',54.01,100,'Aceptable; precaución en grupos sensibles'),
('PM10','Insalubre para grupos sensibles',100.01,254,'Supera el ECA; riesgo para grupos sensibles'),
('PM10','Insalubre',254.01,NULL,'Riesgo para la salud general'),
-- PM2.5 (ECA 24h = 50 µg/m3)
('PM2.5','Buena',0,12,'Concentración baja, sin riesgo significativo'),
('PM2.5','Moderada',12.01,50,'Aceptable; precaución en grupos sensibles'),
('PM2.5','Insalubre para grupos sensibles',50.01,125.4,'Supera el ECA; riesgo para grupos sensibles'),
('PM2.5','Insalubre',125.41,NULL,'Riesgo para la salud general'),
-- NO2 (ECA 1h = 200 µg/m3)
('NO2','Buena',0,100,'Concentración baja, sin riesgo significativo'),
('NO2','Moderada',100.01,200,'Aceptable; precaución en grupos sensibles'),
('NO2','Insalubre para grupos sensibles',200.01,400,'Supera el ECA horario'),
('NO2','Insalubre',400.01,NULL,'Riesgo para la salud general');
GO

/* Bandas de condición meteorológica (combinaciones usadas en el ETL) */
INSERT INTO dbo.Dim_Condicion_Meteorologica (rango_temperatura, rango_humedad, condicion_lluvia, descripcion) VALUES
('Frío (<18°C)','Alta (>80%)','Sin lluvia','Noches/madrugadas húmedas típicas de Lima'),
('Frío (<18°C)','Media (60-80%)','Sin lluvia','Madrugada seca'),
('Templado (18-24°C)','Media (60-80%)','Sin lluvia','Condición típica diurna'),
('Templado (18-24°C)','Alta (>80%)','Sin lluvia','Mañana húmeda'),
('Cálido (>24°C)','Baja (<60%)','Sin lluvia','Tarde cálida y seca'),
('Cálido (>24°C)','Media (60-80%)','Sin lluvia','Mediodía templado'),
('Templado (18-24°C)','Alta (>80%)','Lluvia ligera','Garúa típica'),
('Frío (<18°C)','Alta (>80%)','Lluvia','Lluvia nocturna'),
('No registrado','No registrado','No registrado','Sin datos meteorológicos para esa hora');
GO

/* ============ CONSULTAS DE VERIFICACIÓN (evidencia T2) ============ */
-- 1. Conteo de dimensiones cargadas
-- SELECT 'Dim_Estacion' AS tabla, COUNT(*) AS filas FROM dbo.Dim_Estacion
-- UNION ALL SELECT 'Dim_Contaminante', COUNT(*) FROM dbo.Dim_Contaminante
-- UNION ALL SELECT 'Dim_Categoria_Calidad', COUNT(*) FROM dbo.Dim_Categoria_Calidad
-- UNION ALL SELECT 'Dim_Condicion_Meteorologica', COUNT(*) FROM dbo.Dim_Condicion_Meteorologica;
-- 2. Trazabilidad fuente -> hecho (ejemplo)
-- SELECT e.nombre_estacion, t.fecha, t.hora, c.codigo AS contaminante,
--        f.concentracion, f.temperatura, f.humedad_relativa
-- FROM dbo.Fact_Medicion_Calidad_Aire f
-- JOIN dbo.Dim_Tiempo t ON t.id_tiempo = f.id_tiempo
-- JOIN dbo.Dim_Estacion e ON e.id_estacion = f.id_estacion
-- JOIN dbo.Dim_Contaminante c ON c.id_contaminante = f.id_contaminante
-- ORDER BY t.fecha, t.hora, e.codigo_estacion;

/* ================= 02: CARGA DE DATOS ================= */

/* ---------- Dim_Tiempo: 1 dia x 24 horas = 24 filas ---------- */
/* Columnas: id_tiempo(AAAAMMDDHH), fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana(1=lun), nombre_dia, es_fin_semana, turno_dia */
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090100,'2025-09-01',0,1,9,'septiembre',2025,3,1,'lunes',0,'Madrugada');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090101,'2025-09-01',1,1,9,'septiembre',2025,3,1,'lunes',0,'Madrugada');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090102,'2025-09-01',2,1,9,'septiembre',2025,3,1,'lunes',0,'Madrugada');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090103,'2025-09-01',3,1,9,'septiembre',2025,3,1,'lunes',0,'Madrugada');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090104,'2025-09-01',4,1,9,'septiembre',2025,3,1,'lunes',0,'Madrugada');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090105,'2025-09-01',5,1,9,'septiembre',2025,3,1,'lunes',0,'Madrugada');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090106,'2025-09-01',6,1,9,'septiembre',2025,3,1,'lunes',0,'Mañana');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090107,'2025-09-01',7,1,9,'septiembre',2025,3,1,'lunes',0,'Mañana');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090108,'2025-09-01',8,1,9,'septiembre',2025,3,1,'lunes',0,'Mañana');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090109,'2025-09-01',9,1,9,'septiembre',2025,3,1,'lunes',0,'Mañana');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090110,'2025-09-01',10,1,9,'septiembre',2025,3,1,'lunes',0,'Mañana');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090111,'2025-09-01',11,1,9,'septiembre',2025,3,1,'lunes',0,'Mañana');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090112,'2025-09-01',12,1,9,'septiembre',2025,3,1,'lunes',0,'Tarde');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090113,'2025-09-01',13,1,9,'septiembre',2025,3,1,'lunes',0,'Tarde');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090114,'2025-09-01',14,1,9,'septiembre',2025,3,1,'lunes',0,'Tarde');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090115,'2025-09-01',15,1,9,'septiembre',2025,3,1,'lunes',0,'Tarde');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090116,'2025-09-01',16,1,9,'septiembre',2025,3,1,'lunes',0,'Tarde');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090117,'2025-09-01',17,1,9,'septiembre',2025,3,1,'lunes',0,'Tarde');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090118,'2025-09-01',18,1,9,'septiembre',2025,3,1,'lunes',0,'Noche');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090119,'2025-09-01',19,1,9,'septiembre',2025,3,1,'lunes',0,'Noche');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090120,'2025-09-01',20,1,9,'septiembre',2025,3,1,'lunes',0,'Noche');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090121,'2025-09-01',21,1,9,'septiembre',2025,3,1,'lunes',0,'Noche');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090122,'2025-09-01',22,1,9,'septiembre',2025,3,1,'lunes',0,'Noche');
INSERT INTO dbo.Dim_Tiempo (id_tiempo, fecha, hora, dia, mes, nombre_mes, anio, trimestre, dia_semana, nombre_dia, es_fin_semana, turno_dia) VALUES (2025090123,'2025-09-01',23,1,9,'septiembre',2025,3,1,'lunes',0,'Noche');
GO

/* ---------- Fact_Medicion_Calidad_Aire: 4 estaciones x 1 dia x 24h x 3 cont. = 288 filas ---------- */
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090100,1,1,2,2,54.38,16.42,78.88,0.00,1); -- ATE 00:00 PM10=54.38
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090100,1,2,6,2,25.12,16.42,78.88,0.00,1); -- ATE 00:00 PM2.5=25.12
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090100,1,3,9,2,44.6,16.42,78.88,0.00,1); -- ATE 00:00 NO2=44.6
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090100,2,1,2,2,62.04,16.42,78.88,0.00,1); -- San Borja 00:00 PM10=62.04
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090100,2,2,6,2,31.13,16.42,78.88,0.00,1); -- San Borja 00:00 PM2.5=31.13
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090100,2,3,9,2,35.85,16.42,78.88,0.00,1); -- San Borja 00:00 NO2=35.85
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090100,3,1,2,2,57.18,16.42,78.88,0.00,1); -- Campo de Marte 00:00 PM10=57.18
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090100,3,2,6,2,23.39,16.42,78.88,0.00,1); -- Campo de Marte 00:00 PM2.5=23.39
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090100,3,3,9,2,37.62,16.42,78.88,0.00,1); -- Campo de Marte 00:00 NO2=37.62
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090100,4,1,2,2,58.77,16.42,78.88,0.00,1); -- Santa Anita 00:00 PM10=58.77
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090100,4,2,6,2,23.36,16.42,78.88,0.00,1); -- Santa Anita 00:00 PM2.5=23.36
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090100,4,3,9,2,37.36,16.42,78.88,0.00,1); -- Santa Anita 00:00 NO2=37.36
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090101,1,1,1,1,53.33,16.45,82.97,0.00,1); -- ATE 01:00 PM10=53.33
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090101,1,2,6,1,28.41,16.45,82.97,0.00,1); -- ATE 01:00 PM2.5=28.41
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090101,1,3,9,1,45.58,16.45,82.97,0.00,1); -- ATE 01:00 NO2=45.58
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090101,2,1,1,1,49.25,16.45,82.97,0.00,1); -- San Borja 01:00 PM10=49.25
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090101,2,2,6,1,30.35,16.45,82.97,0.00,1); -- San Borja 01:00 PM2.5=30.35
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090101,2,3,9,1,44.08,16.45,82.97,0.00,1); -- San Borja 01:00 NO2=44.08
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090101,3,1,2,1,55.62,16.45,82.97,0.00,1); -- Campo de Marte 01:00 PM10=55.62
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090101,3,2,6,1,24.52,16.45,82.97,0.00,1); -- Campo de Marte 01:00 PM2.5=24.52
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090101,3,3,9,1,47.57,16.45,82.97,0.00,1); -- Campo de Marte 01:00 NO2=47.57
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090101,4,1,2,1,55.55,16.45,82.97,0.00,1); -- Santa Anita 01:00 PM10=55.55
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090101,4,2,6,1,23.95,16.45,82.97,0.00,1); -- Santa Anita 01:00 PM2.5=23.95
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090101,4,3,9,1,35.98,16.45,82.97,0.00,1); -- Santa Anita 01:00 NO2=35.98
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090102,1,1,2,1,64.53,17.04,82.14,0.00,1); -- ATE 02:00 PM10=64.53
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090102,1,2,6,1,29.67,17.04,82.14,0.00,1); -- ATE 02:00 PM2.5=29.67
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090102,1,3,9,1,41.9,17.04,82.14,0.00,1); -- ATE 02:00 NO2=41.9
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090102,2,1,2,1,67.69,17.04,82.14,0.00,1); -- San Borja 02:00 PM10=67.69
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090102,2,2,6,1,26.52,17.04,82.14,0.00,1); -- San Borja 02:00 PM2.5=26.52
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090102,2,3,9,1,42.11,17.04,82.14,0.00,1); -- San Borja 02:00 NO2=42.11
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090102,3,1,2,1,64.95,17.04,82.14,0.00,1); -- Campo de Marte 02:00 PM10=64.95
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090102,3,2,6,1,28.67,17.04,82.14,0.00,1); -- Campo de Marte 02:00 PM2.5=28.67
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090102,3,3,9,1,46.28,17.04,82.14,0.00,1); -- Campo de Marte 02:00 NO2=46.28
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090102,4,1,2,1,60.14,17.04,82.14,0.00,1); -- Santa Anita 02:00 PM10=60.14
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090102,4,2,6,1,29.44,17.04,82.14,0.00,1); -- Santa Anita 02:00 PM2.5=29.44
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090102,4,3,9,1,35.3,17.04,82.14,0.00,1); -- Santa Anita 02:00 NO2=35.3
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090103,1,1,1,1,50.65,15.18,83.72,0.00,1); -- ATE 03:00 PM10=50.65
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090103,1,2,6,1,25.21,15.18,83.72,0.00,1); -- ATE 03:00 PM2.5=25.21
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090103,1,3,9,1,36.04,15.18,83.72,0.00,1); -- ATE 03:00 NO2=36.04
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090103,2,1,2,1,54.43,15.18,83.72,0.00,1); -- San Borja 03:00 PM10=54.43
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090103,2,2,6,1,28.83,15.18,83.72,0.00,1); -- San Borja 03:00 PM2.5=28.83
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090103,2,3,9,1,39.59,15.18,83.72,0.00,1); -- San Borja 03:00 NO2=39.59
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090103,3,1,2,1,56.19,15.18,83.72,0.00,1); -- Campo de Marte 03:00 PM10=56.19
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090103,3,2,6,1,25.0,15.18,83.72,0.00,1); -- Campo de Marte 03:00 PM2.5=25.0
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090103,3,3,9,1,38.27,15.18,83.72,0.00,1); -- Campo de Marte 03:00 NO2=38.27
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090103,4,1,2,1,67.0,15.18,83.72,0.00,1); -- Santa Anita 03:00 PM10=67.0
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090103,4,2,6,1,28.94,15.18,83.72,0.00,1); -- Santa Anita 03:00 PM2.5=28.94
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090103,4,3,9,1,42.88,15.18,83.72,0.00,1); -- Santa Anita 03:00 NO2=42.88
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090104,1,1,1,1,52.25,15.01,87.61,0.00,1); -- ATE 04:00 PM10=52.25
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090104,1,2,6,1,26.53,15.01,87.61,0.00,1); -- ATE 04:00 PM2.5=26.53
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090104,1,3,9,1,48.0,15.01,87.61,0.00,1); -- ATE 04:00 NO2=48.0
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090104,2,1,2,1,61.34,15.01,87.61,0.00,1); -- San Borja 04:00 PM10=61.34
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090104,2,2,6,1,28.12,15.01,87.61,0.00,1); -- San Borja 04:00 PM2.5=28.12
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090104,2,3,9,1,43.9,15.01,87.61,0.00,1); -- San Borja 04:00 NO2=43.9
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090104,3,1,2,1,65.21,15.01,87.61,0.00,1); -- Campo de Marte 04:00 PM10=65.21
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090104,3,2,6,1,30.09,15.01,87.61,0.00,1); -- Campo de Marte 04:00 PM2.5=30.09
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090104,3,3,9,1,37.76,15.01,87.61,0.00,1); -- Campo de Marte 04:00 NO2=37.76
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090104,4,1,1,1,49.74,15.01,87.61,0.00,1); -- Santa Anita 04:00 PM10=49.74
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090104,4,2,6,1,25.95,15.01,87.61,0.00,1); -- Santa Anita 04:00 PM2.5=25.95
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090104,4,3,9,1,38.28,15.01,87.61,0.00,1); -- Santa Anita 04:00 NO2=38.28
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090105,1,1,2,1,65.85,15.13,89.06,0.00,1); -- ATE 05:00 PM10=65.85
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090105,1,2,6,1,25.94,15.13,89.06,0.00,1); -- ATE 05:00 PM2.5=25.94
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090105,1,3,9,1,43.5,15.13,89.06,0.00,1); -- ATE 05:00 NO2=43.5
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090105,2,1,2,1,56.68,15.13,89.06,0.00,1); -- San Borja 05:00 PM10=56.68
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090105,2,2,6,1,31.33,15.13,89.06,0.00,1); -- San Borja 05:00 PM2.5=31.33
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090105,2,3,9,1,40.86,15.13,89.06,0.00,1); -- San Borja 05:00 NO2=40.86
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090105,3,1,2,1,54.18,15.13,89.06,0.00,1); -- Campo de Marte 05:00 PM10=54.18
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090105,3,2,6,1,25.33,15.13,89.06,0.00,1); -- Campo de Marte 05:00 PM2.5=25.33
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090105,3,3,9,1,42.24,15.13,89.06,0.00,1); -- Campo de Marte 05:00 NO2=42.24
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090105,4,1,2,1,54.14,15.13,89.06,0.00,1); -- Santa Anita 05:00 PM10=54.14
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090105,4,2,6,1,28.37,15.13,89.06,0.00,1); -- Santa Anita 05:00 PM2.5=28.37
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090105,4,3,9,1,46.77,15.13,89.06,0.00,1); -- Santa Anita 05:00 NO2=46.77
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090106,1,1,2,2,92.21,16.8,79.59,0.00,1); -- ATE 06:00 PM10=92.21
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090106,1,2,6,2,37.47,16.8,79.59,0.00,1); -- ATE 06:00 PM2.5=37.47
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090106,1,3,9,2,48.58,16.8,79.59,0.00,1); -- ATE 06:00 NO2=48.58
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090106,2,1,2,2,67.69,16.8,79.59,0.00,1); -- San Borja 06:00 PM10=67.69
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090106,2,2,6,2,32.61,16.8,79.59,0.00,1); -- San Borja 06:00 PM2.5=32.61
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090106,2,3,9,2,58.35,16.8,79.59,0.00,1); -- San Borja 06:00 NO2=58.35
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090106,3,1,2,2,86.91,16.8,79.59,0.00,1); -- Campo de Marte 06:00 PM10=86.91
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090106,3,2,6,2,36.41,16.8,79.59,0.00,1); -- Campo de Marte 06:00 PM2.5=36.41
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090106,3,3,9,2,48.08,16.8,79.59,0.00,1); -- Campo de Marte 06:00 NO2=48.08
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090106,4,1,2,2,76.32,16.8,79.59,0.00,1); -- Santa Anita 06:00 PM10=76.32
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090106,4,2,6,2,43.38,16.8,79.59,0.00,1); -- Santa Anita 06:00 PM2.5=43.38
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090106,4,3,9,2,56.56,16.8,79.59,0.00,1); -- Santa Anita 06:00 NO2=56.56
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090107,1,1,2,1,78.38,17.94,82.22,0.00,1); -- ATE 07:00 PM10=78.38
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090107,1,2,6,1,46.99,17.94,82.22,0.00,1); -- ATE 07:00 PM2.5=46.99
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090107,1,3,9,1,69.66,17.94,82.22,0.00,1); -- ATE 07:00 NO2=69.66
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090107,2,1,2,1,94.3,17.94,82.22,0.00,1); -- San Borja 07:00 PM10=94.3
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090107,2,2,6,1,40.52,17.94,82.22,0.00,1); -- San Borja 07:00 PM2.5=40.52
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090107,2,3,9,1,68.79,17.94,82.22,0.00,1); -- San Borja 07:00 NO2=68.79
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090107,3,1,2,1,81.41,17.94,82.22,0.00,1); -- Campo de Marte 07:00 PM10=81.41
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090107,3,2,6,1,42.92,17.94,82.22,0.00,1); -- Campo de Marte 07:00 PM2.5=42.92
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090107,3,3,9,1,64.78,17.94,82.22,0.00,1); -- Campo de Marte 07:00 NO2=64.78
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090107,4,1,3,1,106.92,17.94,82.22,0.00,1); -- Santa Anita 07:00 PM10=106.92
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090107,4,2,6,1,49.21,17.94,82.22,0.00,1); -- Santa Anita 07:00 PM2.5=49.21
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090107,4,3,9,1,60.71,17.94,82.22,0.00,1); -- Santa Anita 07:00 NO2=60.71
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090108,1,1,3,2,105.68,17.0,78.83,0.00,1); -- ATE 08:00 PM10=105.68
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090108,1,2,6,2,49.13,17.0,78.83,0.00,1); -- ATE 08:00 PM2.5=49.13
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090108,1,3,9,2,61.46,17.0,78.83,0.00,1); -- ATE 08:00 NO2=61.46
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090108,2,1,2,2,97.39,17.0,78.83,0.00,1); -- San Borja 08:00 PM10=97.39
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090108,2,2,6,2,45.4,17.0,78.83,0.00,1); -- San Borja 08:00 PM2.5=45.4
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090108,2,3,9,2,58.35,17.0,78.83,0.00,1); -- San Borja 08:00 NO2=58.35
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090108,3,1,3,2,101.13,17.0,78.83,0.00,1); -- Campo de Marte 08:00 PM10=101.13
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090108,3,2,6,2,44.41,17.0,78.83,0.00,1); -- Campo de Marte 08:00 PM2.5=44.41
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090108,3,3,9,2,71.73,17.0,78.83,0.00,1); -- Campo de Marte 08:00 NO2=71.73
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090108,4,1,2,2,94.1,17.0,78.83,0.00,1); -- Santa Anita 08:00 PM10=94.1
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090108,4,2,6,2,36.73,17.0,78.83,0.00,1); -- Santa Anita 08:00 PM2.5=36.73
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090108,4,3,9,2,62.01,17.0,78.83,0.00,1); -- Santa Anita 08:00 NO2=62.01
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090109,1,1,3,1,104.65,16.04,86.94,0.00,1); -- ATE 09:00 PM10=104.65
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090109,1,2,6,1,48.58,16.04,86.94,0.00,1); -- ATE 09:00 PM2.5=48.58
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090109,1,3,9,1,61.66,16.04,86.94,0.00,1); -- ATE 09:00 NO2=61.66
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090109,2,1,2,1,79.78,16.04,86.94,0.00,1); -- San Borja 09:00 PM10=79.78
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090109,2,2,6,1,49.24,16.04,86.94,0.00,1); -- San Borja 09:00 PM2.5=49.24
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090109,2,3,9,1,75.33,16.04,86.94,0.00,1); -- San Borja 09:00 NO2=75.33
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090109,3,1,2,1,80.62,16.04,86.94,0.00,1); -- Campo de Marte 09:00 PM10=80.62
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090109,3,2,6,1,43.65,16.04,86.94,0.00,1); -- Campo de Marte 09:00 PM2.5=43.65
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090109,3,3,9,1,56.56,16.04,86.94,0.00,1); -- Campo de Marte 09:00 NO2=56.56
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090109,4,1,3,1,101.07,16.04,86.94,0.00,1); -- Santa Anita 09:00 PM10=101.07
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090109,4,2,6,1,47.64,16.04,86.94,0.00,1); -- Santa Anita 09:00 PM2.5=47.64
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090109,4,3,9,1,57.83,16.04,86.94,0.00,1); -- Santa Anita 09:00 NO2=57.83
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090110,1,1,2,2,73.31,17.83,79.97,0.00,1); -- ATE 10:00 PM10=73.31
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090110,1,2,6,2,41.87,17.83,79.97,0.00,1); -- ATE 10:00 PM2.5=41.87
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090110,1,3,9,2,54.63,17.83,79.97,0.00,1); -- ATE 10:00 NO2=54.63
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090110,2,1,2,2,71.94,17.83,79.97,0.00,1); -- San Borja 10:00 PM10=71.94
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090110,2,2,6,2,37.83,17.83,79.97,0.00,1); -- San Borja 10:00 PM2.5=37.83
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090110,2,3,9,2,60.22,17.83,79.97,0.00,1); -- San Borja 10:00 NO2=60.22
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090110,3,1,2,2,71.66,17.83,79.97,0.00,1); -- Campo de Marte 10:00 PM10=71.66
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090110,3,2,6,2,35.07,17.83,79.97,0.00,1); -- Campo de Marte 10:00 PM2.5=35.07
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090110,3,3,9,2,65.05,17.83,79.97,0.00,1); -- Campo de Marte 10:00 NO2=65.05
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090110,4,1,2,2,83.24,17.83,79.97,0.00,1); -- Santa Anita 10:00 PM10=83.24
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090110,4,2,6,2,36.6,17.83,79.97,0.00,1); -- Santa Anita 10:00 PM2.5=36.6
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090110,4,3,9,2,56.35,17.83,79.97,0.00,1); -- Santa Anita 10:00 NO2=56.35
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090111,1,1,2,2,55.58,17.99,77.02,0.00,1); -- ATE 11:00 PM10=55.58
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090111,1,2,6,2,28.4,17.99,77.02,0.00,1); -- ATE 11:00 PM2.5=28.4
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090111,1,3,9,2,37.78,17.99,77.02,0.00,1); -- ATE 11:00 NO2=37.78
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090111,2,1,1,2,53.33,17.99,77.02,0.00,1); -- San Borja 11:00 PM10=53.33
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090111,2,2,6,2,23.76,17.99,77.02,0.00,1); -- San Borja 11:00 PM2.5=23.76
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090111,2,3,9,2,43.18,17.99,77.02,0.00,1); -- San Borja 11:00 NO2=43.18
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090111,3,1,1,2,53.5,17.99,77.02,0.00,1); -- Campo de Marte 11:00 PM10=53.5
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090111,3,2,6,2,31.25,17.99,77.02,0.00,1); -- Campo de Marte 11:00 PM2.5=31.25
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090111,3,3,9,2,46.25,17.99,77.02,0.00,1); -- Campo de Marte 11:00 NO2=46.25
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090111,4,1,1,2,50.48,17.99,77.02,0.00,1); -- Santa Anita 11:00 PM10=50.48
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090111,4,2,6,2,25.26,17.99,77.02,0.00,1); -- Santa Anita 11:00 PM2.5=25.26
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090111,4,3,9,2,43.69,17.99,77.02,0.00,1); -- Santa Anita 11:00 NO2=43.69
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090112,1,1,2,3,66.97,19.05,73.95,0.00,1); -- ATE 12:00 PM10=66.97
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090112,1,2,6,3,28.25,19.05,73.95,0.00,1); -- ATE 12:00 PM2.5=28.25
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090112,1,3,9,3,41.04,19.05,73.95,0.00,1); -- ATE 12:00 NO2=41.04
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090112,2,1,2,3,64.1,19.05,73.95,0.00,1); -- San Borja 12:00 PM10=64.1
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090112,2,2,6,3,30.37,19.05,73.95,0.00,1); -- San Borja 12:00 PM2.5=30.37
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090112,2,3,9,3,37.24,19.05,73.95,0.00,1); -- San Borja 12:00 NO2=37.24
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090112,3,1,1,3,50.98,19.05,73.95,0.00,1); -- Campo de Marte 12:00 PM10=50.98
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090112,3,2,6,3,26.99,19.05,73.95,0.00,1); -- Campo de Marte 12:00 PM2.5=26.99
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090112,3,3,9,3,40.38,19.05,73.95,0.00,1); -- Campo de Marte 12:00 NO2=40.38
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090112,4,1,2,3,58.04,19.05,73.95,0.00,1); -- Santa Anita 12:00 PM10=58.04
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090112,4,2,6,3,29.66,19.05,73.95,0.00,1); -- Santa Anita 12:00 PM2.5=29.66
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090112,4,3,9,3,43.75,19.05,73.95,0.00,1); -- Santa Anita 12:00 NO2=43.75
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090113,1,1,2,3,56.81,21.47,68.35,0.00,1); -- ATE 13:00 PM10=56.81
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090113,1,2,6,3,26.17,21.47,68.35,0.00,1); -- ATE 13:00 PM2.5=26.17
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090113,1,3,9,3,46.28,21.47,68.35,0.00,1); -- ATE 13:00 NO2=46.28
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090113,2,1,1,3,53.87,21.47,68.35,0.00,1); -- San Borja 13:00 PM10=53.87
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090113,2,2,6,3,24.83,21.47,68.35,0.00,1); -- San Borja 13:00 PM2.5=24.83
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090113,2,3,9,3,40.72,21.47,68.35,0.00,1); -- San Borja 13:00 NO2=40.72
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090113,3,1,2,3,57.18,21.47,68.35,0.00,1); -- Campo de Marte 13:00 PM10=57.18
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090113,3,2,6,3,25.62,21.47,68.35,0.00,1); -- Campo de Marte 13:00 PM2.5=25.62
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090113,3,3,9,3,38.04,21.47,68.35,0.00,1); -- Campo de Marte 13:00 NO2=38.04
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090113,4,1,2,3,66.74,21.47,68.35,0.00,1); -- Santa Anita 13:00 PM10=66.74
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090113,4,2,6,3,27.1,21.47,68.35,0.00,1); -- Santa Anita 13:00 PM2.5=27.1
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090113,4,3,9,3,46.28,21.47,68.35,0.00,1); -- Santa Anita 13:00 NO2=46.28
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090114,1,1,2,3,68.19,21.48,67.95,0.00,1); -- ATE 14:00 PM10=68.19
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090114,1,2,6,3,30.62,21.48,67.95,0.00,1); -- ATE 14:00 PM2.5=30.62
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090114,1,3,9,3,47.73,21.48,67.95,0.00,1); -- ATE 14:00 NO2=47.73
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090114,2,1,2,3,66.8,21.48,67.95,0.00,1); -- San Borja 14:00 PM10=66.8
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090114,2,2,6,3,30.74,21.48,67.95,0.00,1); -- San Borja 14:00 PM2.5=30.74
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090114,2,3,9,3,36.92,21.48,67.95,0.00,1); -- San Borja 14:00 NO2=36.92
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090114,3,1,2,3,58.39,21.48,67.95,0.00,1); -- Campo de Marte 14:00 PM10=58.39
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090114,3,2,6,3,25.04,21.48,67.95,0.00,1); -- Campo de Marte 14:00 PM2.5=25.04
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090114,3,3,9,3,40.08,21.48,67.95,0.00,1); -- Campo de Marte 14:00 NO2=40.08
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090114,4,1,1,3,50.25,21.48,67.95,0.00,1); -- Santa Anita 14:00 PM10=50.25
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090114,4,2,6,3,26.52,21.48,67.95,0.00,1); -- Santa Anita 14:00 PM2.5=26.52
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090114,4,3,9,3,47.95,21.48,67.95,0.00,1); -- Santa Anita 14:00 NO2=47.95
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090115,1,1,2,3,57.81,21.78,73.16,0.00,1); -- ATE 15:00 PM10=57.81
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090115,1,2,6,3,26.92,21.78,73.16,0.00,1); -- ATE 15:00 PM2.5=26.92
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090115,1,3,9,3,47.57,21.78,73.16,0.00,1); -- ATE 15:00 NO2=47.57
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090115,2,1,2,3,68.12,21.78,73.16,0.00,1); -- San Borja 15:00 PM10=68.12
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090115,2,2,6,3,28.11,21.78,73.16,0.00,1); -- San Borja 15:00 PM2.5=28.11
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090115,2,3,9,3,44.35,21.78,73.16,0.00,1); -- San Borja 15:00 NO2=44.35
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090115,3,1,1,3,52.08,21.78,73.16,0.00,1); -- Campo de Marte 15:00 PM10=52.08
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090115,3,2,6,3,25.78,21.78,73.16,0.00,1); -- Campo de Marte 15:00 PM2.5=25.78
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090115,3,3,9,3,47.72,21.78,73.16,0.00,1); -- Campo de Marte 15:00 NO2=47.72
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090115,4,1,2,3,60.18,21.78,73.16,0.00,1); -- Santa Anita 15:00 PM10=60.18
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090115,4,2,6,3,27.99,21.78,73.16,0.00,1); -- Santa Anita 15:00 PM2.5=27.99
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090115,4,3,9,3,44.75,21.78,73.16,0.00,1); -- Santa Anita 15:00 NO2=44.75
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090116,1,1,2,3,58.72,22.24,70.55,0.00,1); -- ATE 16:00 PM10=58.72
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090116,1,2,6,3,30.77,22.24,70.55,0.00,1); -- ATE 16:00 PM2.5=30.77
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090116,1,3,9,3,36.8,22.24,70.55,0.00,1); -- ATE 16:00 NO2=36.8
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090116,2,1,2,3,67.46,22.24,70.55,0.00,1); -- San Borja 16:00 PM10=67.46
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090116,2,2,6,3,23.84,22.24,70.55,0.00,1); -- San Borja 16:00 PM2.5=23.84
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090116,2,3,9,3,37.18,22.24,70.55,0.00,1); -- San Borja 16:00 NO2=37.18
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090116,3,1,2,3,60.48,22.24,70.55,0.00,1); -- Campo de Marte 16:00 PM10=60.48
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090116,3,2,6,3,29.18,22.24,70.55,0.00,1); -- Campo de Marte 16:00 PM2.5=29.18
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090116,3,3,9,3,37.85,22.24,70.55,0.00,1); -- Campo de Marte 16:00 NO2=37.85
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090116,4,1,1,3,51.42,22.24,70.55,0.00,1); -- Santa Anita 16:00 PM10=51.42
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090116,4,2,6,3,31.11,22.24,70.55,0.00,1); -- Santa Anita 16:00 PM2.5=31.11
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090116,4,3,9,3,38.0,22.24,70.55,0.00,1); -- Santa Anita 16:00 NO2=38.0
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090117,1,1,2,3,77.29,23.81,67.37,0.00,1); -- ATE 17:00 PM10=77.29
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090117,1,2,6,3,38.37,23.81,67.37,0.00,1); -- ATE 17:00 PM2.5=38.37
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090117,1,3,9,3,56.44,23.81,67.37,0.00,1); -- ATE 17:00 NO2=56.44
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090117,2,1,2,3,90.59,23.81,67.37,0.00,1); -- San Borja 17:00 PM10=90.59
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090117,2,2,6,3,33.76,23.81,67.37,0.00,1); -- San Borja 17:00 PM2.5=33.76
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090117,2,3,9,3,59.97,23.81,67.37,0.00,1); -- San Borja 17:00 NO2=59.97
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090117,3,1,2,3,72.63,23.81,67.37,0.00,1); -- Campo de Marte 17:00 PM10=72.63
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090117,3,2,6,3,36.09,23.81,67.37,0.00,1); -- Campo de Marte 17:00 PM2.5=36.09
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090117,3,3,9,3,59.16,23.81,67.37,0.00,1); -- Campo de Marte 17:00 NO2=59.16
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090117,4,1,2,3,74.21,23.81,67.37,0.00,1); -- Santa Anita 17:00 PM10=74.21
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090117,4,2,6,3,35.12,23.81,67.37,0.00,1); -- Santa Anita 17:00 PM2.5=35.12
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090117,4,3,9,3,60.62,23.81,67.37,0.00,1); -- Santa Anita 17:00 NO2=60.62
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090118,1,1,3,3,108.28,23.27,67.27,0.00,1); -- ATE 18:00 PM10=108.28
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090118,1,2,7,3,50.92,23.27,67.27,0.00,1); -- ATE 18:00 PM2.5=50.92
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090118,1,3,9,3,56.65,23.27,67.27,0.00,1); -- ATE 18:00 NO2=56.65
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090118,2,1,2,3,84.49,23.27,67.27,0.00,1); -- San Borja 18:00 PM10=84.49
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090118,2,2,6,3,40.5,23.27,67.27,0.00,1); -- San Borja 18:00 PM2.5=40.5
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090118,2,3,9,3,75.04,23.27,67.27,0.00,1); -- San Borja 18:00 NO2=75.04
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090118,3,1,3,3,104.71,23.27,67.27,0.00,1); -- Campo de Marte 18:00 PM10=104.71
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090118,3,2,6,3,49.25,23.27,67.27,0.00,1); -- Campo de Marte 18:00 PM2.5=49.25
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090118,3,3,9,3,62.98,23.27,67.27,0.00,1); -- Campo de Marte 18:00 NO2=62.98
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090118,4,1,2,3,82.81,23.27,67.27,0.00,1); -- Santa Anita 18:00 PM10=82.81
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090118,4,2,6,3,48.61,23.27,67.27,0.00,1); -- Santa Anita 18:00 PM2.5=48.61
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090118,4,3,9,3,70.12,23.27,67.27,0.00,1); -- Santa Anita 18:00 NO2=70.12
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090119,1,1,2,1,97.84,16.34,86.75,0.00,1); -- ATE 19:00 PM10=97.84
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090119,1,2,6,1,36.83,16.34,86.75,0.00,1); -- ATE 19:00 PM2.5=36.83
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090119,1,3,9,1,72.55,16.34,86.75,0.00,1); -- ATE 19:00 NO2=72.55
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090119,2,1,2,1,87.1,16.34,86.75,0.00,1); -- San Borja 19:00 PM10=87.1
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090119,2,2,6,1,46.18,16.34,86.75,0.00,1); -- San Borja 19:00 PM2.5=46.18
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090119,2,3,9,1,75.16,16.34,86.75,0.00,1); -- San Borja 19:00 NO2=75.16
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090119,3,1,2,1,82.1,16.34,86.75,0.00,1); -- Campo de Marte 19:00 PM10=82.1
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090119,3,2,6,1,38.37,16.34,86.75,0.00,1); -- Campo de Marte 19:00 PM2.5=38.37
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090119,3,3,9,1,57.37,16.34,86.75,0.00,1); -- Campo de Marte 19:00 NO2=57.37
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090119,4,1,2,1,94.79,16.34,86.75,0.00,1); -- Santa Anita 19:00 PM10=94.79
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090119,4,2,6,1,40.6,16.34,86.75,0.00,1); -- Santa Anita 19:00 PM2.5=40.6
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090119,4,3,9,1,68.01,16.34,86.75,0.00,1); -- Santa Anita 19:00 NO2=68.01
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090120,1,1,2,2,97.24,16.65,79.8,0.00,1); -- ATE 20:00 PM10=97.24
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090120,1,2,6,2,40.48,16.65,79.8,0.00,1); -- ATE 20:00 PM2.5=40.48
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090120,1,3,9,2,65.53,16.65,79.8,0.00,1); -- ATE 20:00 NO2=65.53
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090120,2,1,3,2,105.46,16.65,79.8,0.00,1); -- San Borja 20:00 PM10=105.46
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090120,2,2,6,2,48.78,16.65,79.8,0.00,1); -- San Borja 20:00 PM2.5=48.78
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090120,2,3,9,2,57.05,16.65,79.8,0.00,1); -- San Borja 20:00 NO2=57.05
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090120,3,1,2,2,90.86,16.65,79.8,0.00,1); -- Campo de Marte 20:00 PM10=90.86
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090120,3,2,6,2,40.66,16.65,79.8,0.00,1); -- Campo de Marte 20:00 PM2.5=40.66
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090120,3,3,9,2,55.16,16.65,79.8,0.00,1); -- Campo de Marte 20:00 NO2=55.16
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090120,4,1,3,2,101.39,16.65,79.8,0.00,1); -- Santa Anita 20:00 PM10=101.39
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090120,4,2,6,2,45.8,16.65,79.8,0.00,1); -- Santa Anita 20:00 PM2.5=45.8
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090120,4,3,9,2,60.68,16.65,79.8,0.00,1); -- Santa Anita 20:00 NO2=60.68
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090121,1,1,2,1,90.99,16.72,82.43,0.00,1); -- ATE 21:00 PM10=90.99
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090121,1,2,6,1,36.86,16.72,82.43,0.00,1); -- ATE 21:00 PM2.5=36.86
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090121,1,3,9,1,56.69,16.72,82.43,0.00,1); -- ATE 21:00 NO2=56.69
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090121,2,1,3,1,104.78,16.72,82.43,0.00,1); -- San Borja 21:00 PM10=104.78
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090121,2,2,6,1,49.61,16.72,82.43,0.00,1); -- San Borja 21:00 PM2.5=49.61
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090121,2,3,9,1,66.75,16.72,82.43,0.00,1); -- San Borja 21:00 NO2=66.75
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090121,3,1,3,1,103.31,16.72,82.43,0.00,1); -- Campo de Marte 21:00 PM10=103.31
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090121,3,2,6,1,45.02,16.72,82.43,0.00,1); -- Campo de Marte 21:00 PM2.5=45.02
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090121,3,3,9,1,58.25,16.72,82.43,0.00,1); -- Campo de Marte 21:00 NO2=58.25
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090121,4,1,2,1,81.89,16.72,82.43,0.00,1); -- Santa Anita 21:00 PM10=81.89
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090121,4,2,6,1,41.11,16.72,82.43,0.00,1); -- Santa Anita 21:00 PM2.5=41.11
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090121,4,3,9,1,74.3,16.72,82.43,0.00,1); -- Santa Anita 21:00 NO2=74.3
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090122,1,1,2,1,89.67,16.89,84.53,0.00,1); -- ATE 22:00 PM10=89.67
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090122,1,2,6,1,33.83,16.89,84.53,0.00,1); -- ATE 22:00 PM2.5=33.83
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090122,1,3,9,1,51.47,16.89,84.53,0.00,1); -- ATE 22:00 NO2=51.47
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090122,2,1,2,1,69.12,16.89,84.53,0.00,1); -- San Borja 22:00 PM10=69.12
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090122,2,2,6,1,40.75,16.89,84.53,0.00,1); -- San Borja 22:00 PM2.5=40.75
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090122,2,3,9,1,63.03,16.89,84.53,0.00,1); -- San Borja 22:00 NO2=63.03
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090122,3,1,2,1,76.96,16.89,84.53,0.00,1); -- Campo de Marte 22:00 PM10=76.96
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090122,3,2,6,1,38.82,16.89,84.53,0.00,1); -- Campo de Marte 22:00 PM2.5=38.82
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090122,3,3,9,1,49.74,16.89,84.53,0.00,1); -- Campo de Marte 22:00 NO2=49.74
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090122,4,1,2,1,90.47,16.89,84.53,0.00,1); -- Santa Anita 22:00 PM10=90.47
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090122,4,2,6,1,41.78,16.89,84.53,0.00,1); -- Santa Anita 22:00 PM2.5=41.78
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090122,4,3,9,1,64.7,16.89,84.53,0.00,1); -- Santa Anita 22:00 NO2=64.7
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090123,1,1,1,1,49.6,16.93,84.61,0.00,1); -- ATE 23:00 PM10=49.6
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090123,1,2,6,1,29.73,16.93,84.61,0.00,1); -- ATE 23:00 PM2.5=29.73
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090123,1,3,9,1,39.15,16.93,84.61,0.00,1); -- ATE 23:00 NO2=39.15
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090123,2,1,2,1,66.88,16.93,84.61,0.00,1); -- San Borja 23:00 PM10=66.88
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090123,2,2,6,1,30.32,16.93,84.61,0.00,1); -- San Borja 23:00 PM2.5=30.32
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090123,2,3,9,1,46.31,16.93,84.61,0.00,1); -- San Borja 23:00 NO2=46.31
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090123,3,1,2,1,64.59,16.93,84.61,0.00,1); -- Campo de Marte 23:00 PM10=64.59
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090123,3,2,6,1,25.51,16.93,84.61,0.00,1); -- Campo de Marte 23:00 PM2.5=25.51
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090123,3,3,9,1,45.28,16.93,84.61,0.00,1); -- Campo de Marte 23:00 NO2=45.28
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090123,4,1,1,1,51.19,16.93,84.61,0.00,1); -- Santa Anita 23:00 PM10=51.19
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090123,4,2,6,1,30.95,16.93,84.61,0.00,1); -- Santa Anita 23:00 PM2.5=30.95
INSERT INTO dbo.Fact_Medicion_Calidad_Aire (id_tiempo, id_estacion, id_contaminante, id_categoria, id_condicion, concentracion, temperatura, humedad_relativa, precipitacion, id_carga) VALUES (2025090123,4,3,9,1,46.24,16.93,84.61,0.00,1); -- Santa Anita 23:00 NO2=46.24
GO

/* Total: 288 mediciones cargadas */

/* ================= 03: RESULTADO EN PANTALLA ================= */
PRINT '=========== TABLAS DEL DATA MART ===========';
SELECT TABLE_SCHEMA AS esquema, TABLE_NAME AS tabla
FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE='BASE TABLE'
ORDER BY TABLE_SCHEMA, TABLE_NAME;

PRINT '=========== FILAS CARGADAS ===========';
SELECT 'Dim_Tiempo' AS tabla, COUNT(*) AS filas FROM dbo.Dim_Tiempo
UNION ALL SELECT 'Dim_Estacion', COUNT(*) FROM dbo.Dim_Estacion
UNION ALL SELECT 'Dim_Contaminante', COUNT(*) FROM dbo.Dim_Contaminante
UNION ALL SELECT 'Dim_Categoria_Calidad', COUNT(*) FROM dbo.Dim_Categoria_Calidad
UNION ALL SELECT 'Dim_Condicion_Meteorologica', COUNT(*) FROM dbo.Dim_Condicion_Meteorologica
UNION ALL SELECT 'Fact_Medicion_Calidad_Aire', COUNT(*) FROM dbo.Fact_Medicion_Calidad_Aire;

PRINT '=========== MUESTRA DE MEDICIONES ===========';
SELECT TOP 15 e.nombre_estacion, t.fecha, t.hora, c.codigo AS contaminante,
       f.concentracion, cat.categoria, f.temperatura, f.humedad_relativa
FROM dbo.Fact_Medicion_Calidad_Aire f
JOIN dbo.Dim_Tiempo t ON t.id_tiempo=f.id_tiempo
JOIN dbo.Dim_Estacion e ON e.id_estacion=f.id_estacion
JOIN dbo.Dim_Contaminante c ON c.id_contaminante=f.id_contaminante
JOIN dbo.Dim_Categoria_Calidad cat ON cat.id_categoria=f.id_categoria
ORDER BY t.fecha, t.hora, e.codigo_estacion;
GO
