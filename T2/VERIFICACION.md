# VERIFICACIÓN — Informe T2 Grupo 4, Caso 8 (Guía UPN, Semana 10)

Informe: `Informe_T2_Grupo4_Caso8_Guia_UPN_Semana10.docx`
Fecha de verificación: 25/10/2026 (después de la exposición del 25/10).
Método: conteo directo de los archivos, sin inventar ningún número. No se tocaron los notebooks ni los SQL originales.

## Números verificados y dónde se comprobaron

| Número en el informe | Valor | Dónde se verificó |
|---|---|---|
| F1 contaminantes, filas leídas | 4 825 | `02_etl/datos_muestra/contaminantes_muestra.csv` — conteo directo de filas de datos (cabecera excluida); también en `03_evidencias/evidencia_ejecucion_etl.log` |
| F2 meteorología, filas leídas | 1 695 | `02_etl/datos_muestra/meteorologia_muestra.csv` — conteo directo; también en el log ETL |
| Total leído | 6 520 | 4 825 + 1 695; bitácora `stg_bitacora` (id_carga 1): leídas 6 520 |
| Válidas cargadas en Fact_Medicion | 4 791 | `02_etl/dm_calidad_aire_demo.db` — `SELECT COUNT(*) FROM Fact_Medicion` = 4 791; bitácora: cargadas 4 791 |
| Rechazadas, total del proyecto | 49 | `stg_rechazos` en la BD demo: 49 filas; log ETL: rechazadas 49 (0,75 %); 6 520 − 49 = 6 471 válidas en staging (4 791 F1 + 1 680 F2) |
| RC-01 total | 12 | `stg_rechazos GROUP BY regla`: RC-01 = 12 (7 en F1 + 5 en F2) |
| RC-02 total | 9 | `stg_rechazos`: RC-02 = 9, todos en F1 |
| RC-03 total | 13 | `stg_rechazos`: RC-03 = 13, todos en F1 |
| RC-04 total | 10 | `stg_rechazos`: RC-04 = 10, todos en F2 |
| RC-05 total | 5 | `stg_rechazos`: RC-05 = 5, todos en F1 |
| Notebook 02 en pantalla: Válidas / Rechazadas | 4 791 / 34 | Código del notebook `02_ETL_Carga.ipynb`, celda 4: aplica solo RC-01, RC-02, RC-03 y RC-05 sobre F1. 7 + 9 + 13 + 5 = 34. RC-04 NO existe en ese código. |
| F2 rechazadas (script completo) | 15 | `stg_rechazos` por tabla_origen: Meteorologia RC-01 5 + RC-04 10 = 15; script `etl_calidad_aire.py` valida RC-04 sobre F2. 34 + 15 = 49. |
| Dim_Tiempo | 168 | BD demo: 168 (7 días × 24 h, 2024-07-01 a 2024-07-07) |
| Dim_Estacion | 10 | BD demo: 10 — ATE, SBJ, CDM, STA, VMT, HCH, SJL, SMP, CRB, PPD |
| Dim_Contaminante | 3 | BD demo: 3 — PM10 ECA 100, PM2.5 ECA 50, NO2 ECA 200 µg/m³ |
| Dim_Categoria | 12 | BD demo: 12 (4 categorías × 3 contaminantes) |
| Dim_Condicion | 9 | BD demo: 9 (8 bandas + 'No registrado') |
| Horas 'Insalubre para grupos sensibles' | ATE 57, SJL 57, CDM 47, CRB 42, SMP 40 | Consulta directa a la BD demo (Fact_Medicion JOIN Dim_Estacion JOIN Dim_Categoria); siguen PPD 38, SBJ 36, HCH 36, VMT 27, STA 25 |
| Ejemplo de trazabilidad | SMP, 2024-07-02 07:00, PM10 103,54 µg/m³ → Insalubre para grupos sensibles | Fila presente en Fact_Medicion (BD demo); 103,54 > ECA PM10 100 |
| Notebook 01, celdas | 11 | `01_Modelo_Dimensional.ipynb` — 11 celdas; celda de resumen dice 288 mediciones (inconsistencia documentada, sec. 11.1) |
| Notebook 02, celdas | 12 | `02_ETL_Carga.ipynb` — 12 celdas |
| Carga fija en notebook 02 | id_categoria=2, id_condicion=2, 16,5 °C, 78 % | Código de la celda 9 del notebook 02 (INSERT con valores 2, 2, 16.5, 78.0); el cruce real vive en `etl_calidad_aire.py` (`categoria_para()` / `condicion_para()`) |
| F2 meteorología válida | 1 680 | Log ETL: "Válidas: 4791 mediciones de contaminantes, 1680 registros meteo" (1 695 − 15) |

## Lo que NO se pudo verificar / no se afirma

- Precio o disponibilidad de ningún producto: no aplica a este informe.
- CSV reales del SENAMHI: pendientes. La demo usa datos de muestra con la estructura real de la fuente; la fuente meteorológica del SENAMHI no cubre las estaciones REMCA (verificado 18/10/2026, documentado en el informe, sec. 5.2 y 11).
- KPI / OLAP / dashboard Power BI / Spark: NO verificados porque NO están hechos; se listan solo como trabajo pendiente para la Evaluación Final (Semana 16).
- Envío del T2 en Blackboard: el T2 de Base de Datos se expuso en clase el 25/10/2026 y, según lo verificado en Blackboard, no requiere subir archivos; este informe es el documento de avance para la exposición, no una entrega en línea.

## Archivos originales intactos

No se modificaron `01_Modelo_Dimensional.ipynb`, `02_ETL_Carga.ipynb`, ningún `.sql` ni la BD demo. Las correcciones de las 3 inconsistencias viven solo en `correcciones-3-inconsistencias/` (copias anotadas para la T3).
