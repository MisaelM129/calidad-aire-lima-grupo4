# T2 – Grupo 4 | Caso 8: Calidad del aire en Lima Metropolitana

**Curso:** Base de Datos Avanzadas y Big Data (UPN 2026-2)
**Docente:** Dr. Eric Gustavo Coronel Castillo
**Integrantes:** Justin Valentino Blas Condor, Fran, Angel
**Hito:** Evaluación T2 – Semana 10 (informe de avance + exposición, domingo 25/10/2026)

> El T2 es un hito de **validación**: cubre problema, fuentes, modelo dimensional y ETL.
> Indicadores/KPI, OLAP, dashboard y Spark corresponden a la Evaluación Final (semana 16).

## Estructura

```
t2-base-datos-grupo4/
├── Informe_T2_Grupo4_Calidad_Aire.docx   # Informe de avance (13 secciones)
├── 01_modelo_dimensional.sql              # DDL T-SQL para SQL Server (esquema estrella)
├── 02_etl/
│   ├── etl_calidad_aire.py               # ETL: extracción → staging → validación → carga
│   ├── generar_datos_muestra.py          # Genera CSV de muestra con la estructura SENAMHI
│   ├── datos_muestra/                    # CSV de muestra (contaminantes + meteorología)
│   └── dm_calidad_aire_demo.db           # BD demo (SQLite) generada por el ETL
├── 03_evidencias/
│   ├── evidencia_ejecucion_etl.log       # Log completo de la ejecución del ETL
│   └── rechazos_calidad_muestra.csv      # Muestra de filas rechazadas por regla
└── build_informe.py                      # Script que genera el .docx (no entregar)
```

## Cómo ejecutar la demostración del ETL

Requisitos: Python 3 con `pandas` (solo para regenerar datos; el ETL usa librería estándar).

```bash
cd 02_etl
python3 generar_datos_muestra.py   # 1) genera los CSV de muestra
python3 etl_calidad_aire.py        # 2) ejecuta el ETL completo
```

El ETL aplica 5 reglas de calidad (RC-01 a RC-05), registra los rechazos y deja
la bitácora en `03_evidencias/`. En el laboratorio el destino es SQL Server
(ver `01_modelo_dimensional.sql`); la demo usa SQLite con el mismo modelo lógico.

## Modelo dimensional (resumen)

- **Hecho:** `Fact_Medicion_Calidad_Aire` — grano: 1 estación + 1 hora + 1 contaminante.
  Medida principal: `concentracion` (µg/m³). Medidas de contexto: temperatura, humedad, precipitación.
- **Dimensiones (5):** `Dim_Tiempo`, `Dim_Estacion` (10 estaciones REMCA), `Dim_Contaminante`
  (PM10, PM2.5, NO2 con su ECA), `Dim_Categoria_Calidad` (Buena/Moderada/Insalubre…),
  `Dim_Condicion_Meteorologica` (bandas de temp/humedad/lluvia).
- **Enfoque:** Kimball, esquema estrella.

## Fuentes oficiales

1. SENAMHI – *Monitoreo de los contaminantes del aire en Lima Metropolitana* (datosabiertos.gob.pe)
2. SENAMHI – Descarga de datos meteorológicos (https://www.senamhi.gob.pe/site/descarga-datos/, servicio público sin registro; verificado 2026-10-18 que **no** incluye las 10 estaciones REMCA de calidad del aire de Lima Metropolitana — por eso la parte meteorológica de la demo usa datos de muestra generados con la misma estructura; documentado como limitación en el informe)

## Pendiente del equipo (antes de la exposición)

- [x] Descargar el CSV real de contaminantes del SENAMHI y validar la estructura (ver 02_etl/LEEME_DATOS_REALES.md; script `adaptar_csv_real.py`).
- [x] Fuente 2 meteorológica verificada (2026-10-18): el portal de SENAMHI no ofrece descargas para las 10 estaciones REMCA → se usan datos de muestra con la misma estructura (decisión documentada).
- [ ] Completar apellidos de Fran y Angel en la portada del informe.
- [ ] Probar el ETL contra SQL Server en el laboratorio (cambiar la conexión).
- [ ] Repartir las secciones del informe para la sustentación (cada integrante debe
      explicar las decisiones técnicas).
