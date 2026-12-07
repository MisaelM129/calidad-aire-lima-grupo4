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
