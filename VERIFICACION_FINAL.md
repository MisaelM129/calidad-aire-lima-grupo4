# VERIFICACIÓN FINAL — Evaluación Final Semana 16, Grupo 4, Caso 8

Fecha de verificación: 26/11/2026.
Método: conteo directo y ejecución real de código sobre los archivos entregados.
No se modificó ningún original del T2; se trabajó sobre copias en
`final-base-datos-semana16/data/` y en la carpeta `T2/` del ZIP.
Regla: si un número no se pudo verificar, se dice explícitamente (ver §5).

## 1. Conteos de carga (ETL del T2, BD demo)

| Número | Valor | Dónde se verificó |
|---|---|---|
| F1 contaminantes, filas leídas | 4 825 | `data/contaminantes_muestra.csv` (4 826 líneas incl. cabecera); log ETL |
| F2 meteorología, filas leídas | 1 695 | `data/meteorologia_muestra.csv` (1 696 líneas incl. cabecera); log ETL |
| Total leído | 6 520 | 4 825 + 1 695; `stg_bitacora` id_carga 1 |
| Válidas en Fact_Medicion | 4 791 | `SELECT COUNT(*) FROM Fact_Medicion` en la BD demo = 4 791 |
| Válidas F2 (meteo) | 1 680 | Log ETL: “Válidas: 4791 mediciones, 1680 registros meteo” (1 695 − 15) |
| Rechazadas, total | 49 (0,75 %) | `stg_rechazos` = 49; 6 520 − 49 = 6 471 válidas en staging |
| RC-01 | 12 (7 F1 + 5 F2) | `stg_rechazos GROUP BY regla` |
| RC-02 | 9 (todos F1) | `stg_rechazos GROUP BY regla` |
| RC-03 | 13 (todos F1) | `stg_rechazos GROUP BY regla` |
| RC-04 | 10 (todos F2) | `stg_rechazos GROUP BY regla` |
| RC-05 | 5 (todos F1) | `stg_rechazos GROUP BY regla` |
| Dim_Tiempo | 168 | BD demo (7 días × 24 h, 2024-07-01 a 2024-07-07) |
| Dim_Estacion | 10 | BD demo: ATE, SBJ, CDM, STA, VMT, HCH, SJL, SMP, CRB, PPD |
| Dim_Contaminante | 3 | BD demo: PM10 ECA 100, PM2.5 ECA 50, NO2 ECA 200 µg/m³ |
| Dim_Categoria | 12 | BD demo (4 categorías × 3 contaminantes) |
| Dim_Condicion | 9 | BD demo (8 bandas + “No registrado”) |
| Ejemplo de trazabilidad | SMP, 2024-07-02 07:00, PM10 103,54 → Insalubre para grupos sensibles | Fila en Fact_Medicion; verificado por `compute_kpi.py` (KPI-9) y por Spark |

## 2. Discrepancias conocidas (explicadas, no ocultas)

| Discrepancia | Explicación verificada |
|---|---|
| Notebook 02 del T2 muestra 4 791/34 | Su código aplica solo RC-01, RC-02, RC-03 y RC-05 sobre F1: 7+9+13+5 = 34. No incluye RC-04 ni F2. Total del proyecto: 34 + 15 = 49. |
| Notebook 01 decía 288 mediciones | Inconsistencia documentada en VERIFICACION.md §11.1 del T2. El total verificado es 4 791. |
| Notebook 02 fijaba id_categoria=2, id_condicion=2, 16,5 °C, 78 % | Valores fijos en la celda 9 del notebook. El cruce real vive en `etl_calidad_aire.py` (`categoria_para()` / `condicion_para()`); la BD demo ya usa el cruce real. |
| Spark RC-03 bruto = 22, ETL RC-03 = 13 | El ETL aplica las reglas en orden: 9 filas duplicadas ya habían sido rechazadas por RC-02 (negativas). 13 + 9 = 22. Los válidos coinciden: 4 791. |
| Q5 Spark (meteo) vs KPI-7 (informe) difieren levemente | Q5 calcula medias sobre F2 completa (1 680 registros, 168 por estación); KPI-7, sobre los hechos con meteorología (~480 por estación). Ej.: ATE temp. 21,22 °C (Q5) vs 21,05 °C (KPI-7). La conclusión es la misma. |

## 3. KPI (compute_kpi.py sobre la BD demo → kpi_resultados.csv, 120 filas)

| KPI | Valor verificado |
|---|---|
| % horas sobre ECA — PM10 | 16,22 % (259/1 597; prom. 71,12; máx. 161,27) |
| % horas sobre ECA — PM2.5 | 9,18 % (146/1 590; prom. 30,97; máx. 76,28) |
| % horas sobre ECA — NO2 | 0,00 % (0/1 604; prom. 49,92; máx. 125,26) |
| % horas sobre ECA — total | 8,45 % (405/4 791) |
| Horas “Insalubre para grupos sensibles” | ATE 57, SJL 57, CDM 47, CRB 42, SMP 40, PPD 38, SBJ 36, HCH 36, VMT 27, STA 25 |
| % sobre ECA por estación | SJL 12,08 %, ATE 11,75 %, CDM 10,06 %, CRB 8,75 %, SMP 8,28 %, PPD 7,95 %, HCH 7,42 %, SBJ 7,38 %, VMT 5,71 %, STA 5,21 % |
| Categorías (horas) | PM10: Buena 463, Moderada 875, Insalubre GS 259, Insalubre 0. PM2.5: Buena 27, Moderada 1 417, Insalubre GS 146, Insalubre 0. NO2: Buena 1 580, Moderada 24, Insalubre GS 0, Insalubre 0 |
| Promedio por turno (PM10) | Madrugada 42,23; Mañana 88,67; Tarde 66,85; Noche 87,14 µg/m³ |
| Promedio por turno (PM2.5) | Madrugada 18,30; Mañana 38,12; Tarde 29,08; Noche 38,48 µg/m³ |
| Promedio por turno (NO2) | Madrugada 28,94; Mañana 61,91; Tarde 47,18; Noche 61,26 µg/m³ |
| Horas sobre ECA por turno | Mañana 211/1 209; Noche 189/1 183; Tarde 5/1 203; Madrugada 0/1 196 |
| PM10 promedio diario | 01/07: 72,77; 02/07: 70,80; 03/07: 74,56; 04/07: 74,36; 05/07: 67,94; 06/07: 67,52; 07/07: 69,77 µg/m³ |
| Peor día (horas sobre ECA) | 2024-07-03, con 73 horas |
| Meteo media por estación (KPI-7) | Temp. 21,05–21,61 °C; humedad 77,00–79,50 %; precipitación 0,05–0,13 mm |

## 4. Spark (PySpark 4.3.0, Java 21, ejecutado en local el 26/11/2026)

- Salidas reales en `02_Spark/spark_log.txt`; el notebook `03_Spark_Final.ipynb`
  (22 celdas, validado con nbformat) lleva esas salidas pegadas.
- Q1 = KPI-1, Q2 = KPI-3, Q3 = KPI-5, Q4 = KPI-6, Q6 = KPI-2: **coincidencia exacta**
  con el ETL y con `compute_kpi.py`.
- Q5 (meteo sobre F2 completa): temp. 21,22–21,67 °C; humedad 77,03–79,42 %;
  precipitación 0,06–0,13 mm (ver §2, diferencia con KPI-7 explicada).
- Incidencia al ejecutar: la primera versión usaba una UDF de Python para el ECA y
  la categoría y falló con `Python daemon failed to launch worker`. Se cambió a
  expresiones nativas `WHEN`; el resultado es idéntico y la ejecución completó
  con éxito. Documentado en el informe (§10.1) y en el notebook.

## 5. Lo que NO se pudo verificar / no se afirma

- **CSV real de contaminantes aplicado a los KPI:** el CSV real existe (65,33 MB,
  datosabiertos.gob.pe, verificado 18/10/2026) y el adaptador existe
  (`adaptar_csv_real.py`, probado 18/10/2026), pero los KPI de esta versión final
  se calcularon sobre los CSV de muestra. No se afirma que los KPI sean los del
  CSV real.
- **Meteorología oficial para las 10 REMCA:** no existe descarga (verificado
  18/10/2026). La meteo es de muestra; no se usa para afirmar causas.
- **Carga en SQL Server en el laboratorio:** el DDL está entregado, pero la carga
  no se probó en el servidor del laboratorio en esta versión final.
- **Dashboard en Power BI:** no realizado; el dashboard entregado es HTML estático.
- **Latitud/longitud de las estaciones:** no cargadas en la demo (NULL en el DDL).

## 6. Archivos verificados (apertura / validez)

| Archivo | Comprobación |
|---|---|
| Informe .docx (24 págs. en PDF) | python-docx: 203 párrafos, 15 tablas, 5 imágenes; PDF generado con LibreOffice (24 págs.) |
| Informe .pdf | pdfinfo: 24 págs., 551 KB, PDF 1.7 |
| 03_Spark_Final.ipynb | nbformat.validate: válido, 22 celdas |
| spark_final.py / spark_log.txt | Ejecución real exitosa, salida “FIN SPARK”, exit 0 |
| compute_kpi.py / kpi_resultados.csv | Ejecución real, 120 filas |
| dashboard.html | 277 KB, autocontenido (5 gráficos en base64) |
| PPT_Final_Grupo4.pptx | python-pptx: 15 láminas, todas con notas del orador |
| Guion_Demo_Final.docx / .md | Generados a partir del mismo .md |
| ZIP final | Verificado con `unzip -l` (ver README.md) |
