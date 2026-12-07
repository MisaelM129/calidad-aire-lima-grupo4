# Evaluación Final — Semana 16 | Base de Datos Avanzadas y Big Data

**UPN 2026-2 · Grupo 4, Caso 8: Calidad del aire en Lima Metropolitana (SENAMHI)**
**Docente:** Dr. Eric Gustavo Coronel Castillo
**Equipo:** Ángel Sebastián Anccori Quincho · Justin Valentino Blas Condor ·
Misael Duval Melgar Galvez · Gabriel Omar Pacheco Toribio ·
Fran Francis Elías Vera Campos

## Resultados clave (verificados, semana 01–07/07/2024, datos de muestra)

- 6 520 filas leídas (4 825 contaminantes + 1 695 meteorología) · 4 791 válidas · 49 rechazadas (0,75 %)
- **8,45 %** de las horas supera el ECA (405/4 791)
- **PM10: 16,22 %** sobre el ECA · PM2.5: 9,18 % · NO2: 0 %
- **ATE y SJL: 57 horas** “Insalubre para grupos sensibles” cada una
- Mañana 211 h + noche 189 h sobre el ECA; tarde 5 h; madrugada 0 h

## Contenido

| Carpeta / archivo | Qué es |
|---|---|
| `01_Informe_Final/Informe_Final_Grupo4_Calidad_Aire.docx` | Informe final (fuente editable, 24 págs.) |
| `01_Informe_Final/Informe_Final_Grupo4_Calidad_Aire.pdf` | Informe final en PDF |
| `01_Informe_Final/build_report.py` | Script que genera el informe |
| `02_Spark/03_Spark_Final.ipynb` | Notebook Spark, Colab-ready (22 celdas, salidas reales) |
| `02_Spark/spark_final.py` | Script PySpark equivalente al notebook |
| `02_Spark/spark_log.txt` | Salida real de la ejecución (PySpark 4.3.0, 26/11/2026) |
| `02_Spark/build_notebook.py` | Script que construye el notebook |
| `03_KPI_Dashboard/compute_kpi.py` | Cálculo de KPI desde la BD demo |
| `03_KPI_Dashboard/kpi_resultados.csv` | Resultados de KPI (120 filas) |
| `03_KPI_Dashboard/make_charts.py` | Genera los 5 gráficos |
| `03_KPI_Dashboard/charts/` | 5 gráficos PNG (datos reales) |
| `03_KPI_Dashboard/make_dashboard.py` | Genera el dashboard |
| `03_KPI_Dashboard/dashboard.html` | Dashboard autocontenido (abrir en el navegador) |
| `04_PPT/PPT_Final_Grupo4.pptx` | Presentación final, 15 láminas, con notas del orador |
| `04_PPT/build_ppt.py` | Script que genera la PPT |
| `05_Demo/Guion_Demo_Final.md` y `.docx` | Guion de demo/defensa + registro de cambios |
| `data/` | CSV de muestra, BD demo y ETL del T2 (copias) |
| `T2/` | Copia completa del T2 usado (informe, notebooks, SQL, ETL, CSV, BD demo, log, VERIFICACION.md) |
| `VERIFICACION_FINAL.md` | Verificación de cada número y lo que no se pudo verificar |
| `Evaluacion-Final-Base-de-Datos-Grupo4.zip` | ZIP con todo lo anterior |

## Cómo reproducir

```bash
# 1. ETL — usar la copia del T2, que conserva sus rutas originales
#    (debe dar: leídas 6 520, válidas 4 791 + 1 680, rechazadas 49)
cd T2/02_etl && python3 etl_calidad_aire.py && cd ../..
# 2. KPI
python3 03_KPI_Dashboard/compute_kpi.py
# 3. Gráficos y dashboard
python3 03_KPI_Dashboard/make_charts.py
python3 03_KPI_Dashboard/make_dashboard.py
# 4. Spark (requiere Java y PySpark; en Colab, usar el notebook)
python3 02_Spark/spark_final.py
```

## Advertencia

Datos de **muestra** con la estructura real del SENAMHI (semana 01–07/07/2024).
La meteorología es de muestra: el portal del SENAMHI no ofrece descargas para
las 10 estaciones REMCA (verificado 18/10/2026). Los resultados no son mediciones
oficiales en tiempo real ni representan todo Lima ni todo el año.

**No se subió nada a Blackboard.** La entrega es este ZIP, para que el equipo lo
revise y lo suba por su cuenta.
