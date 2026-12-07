# Guion de demostración y defensa — Evaluación Final Semana 16
## Grupo 4, Caso 8: Calidad del aire en Lima Metropolitana

**Curso:** Base de Datos Avanzadas y Big Data (UPN 2026-2) · **Docente:** Dr. Eric Gustavo Coronel Castillo
**Equipo:** Ángel Sebastián Anccori Quincho, Justin Valentino Blas Condor, Misael Duval Melgar Galvez,
Gabriel Omar Pacheco Toribio, Fran Francis Elías Vera Campos
**Regla de la guía 9.2:** la demostración se hace sobre la solución implementada, no solo sobre
diapositivas. Cada integrante debe poder ser consultado sobre cualquier componente del proyecto.

> Antes de empezar: verificar que están los archivos del ZIP (informe, notebook Spark, KPI,
> dashboard.html, PPT) y que la BD demo (`data/dm_calidad_aire_demo.db`) no se ha modificado.
> Si algo falla en vivo, no improvisar números: mostrar el log o el informe y seguir.

## Orden de la presentación (PPT + demo)

| # | Parte | Quién | Qué muestra (en vivo) | Tiempo |
|---|-------|-------|-----------------------|--------|
| 1 | Portada y problema | Justin / Ángel | PPT láminas 1–2 | 2 min |
| 2 | T2 consolidado y corregido | Justin | Informe §14; VERIFICACION_FINAL.md | 2 min |
| 3 | Arquitectura y Data Warehouse | Misael | PPT láminas 3–4; `01_modelo_dimensional.sql` (copia T2/) | 3 min |
| 4 | ETL en vivo | Justin | Terminal: `python3 etl_calidad_aire.py` + log | 4 min |
| 5 | KPI y dashboard | Gabriel | `dashboard.html` en el navegador; Figuras 1, 2 y 4 | 4 min |
| 6 | Spark en vivo | Fran | Notebook `03_Spark_Final.ipynb` (Q1 y Q2) o `spark_final.py` | 4 min |
| 7 | Hallazgos, limitaciones y cierre | Todos / Misael | PPT láminas 11–12 | 3 min |
| 8 | Defensa (preguntas) | Todos | PPT lámina 13 | resto |

## Paso a paso de la demo

### Paso 1 — ETL (Justin)
```bash
cd data   # o T2/02_etl en la copia del T2
python3 etl_calidad_aire.py
```
Qué debe salir (leerlo en voz alta del log):
- `F1 contaminantes: 4825 filas leídas` · `F2 meteorología: 1695 filas leídas`
- `Válidas: 4791 mediciones de contaminantes, 1680 registros meteo`
- `Rechazadas: 49 filas` · `RC-01: 12 · RC-02: 9 · RC-03: 13 · RC-04: 10 · RC-05: 5`
- `Fact_Medicion: 4791 filas`

Consulta de trazabilidad (SQLite, en la BD demo):
```sql
SELECT e.codigo, t.fecha, t.hora, dc.codigo, f.concentracion, c.categoria
FROM Fact_Medicion f
JOIN Dim_Estacion e ON e.id_estacion = f.id_estacion
JOIN Dim_Tiempo t ON t.id_tiempo = f.id_tiempo
JOIN Dim_Contaminante dc ON dc.id_contaminante = f.id_contaminante
JOIN Dim_Categoria c ON c.id_categoria = f.id_categoria
WHERE e.codigo='SMP' AND t.fecha='2024-07-02' AND t.hora=7 AND dc.codigo='PM10';
-- Resultado: SMP | 2024-07-02 | 7 | PM10 | 103.54 | Insalubre para grupos sensibles
```

### Paso 2 — KPI y dashboard (Gabriel)
1. Abrir `03_KPI_Dashboard/dashboard.html` (doble clic, sin servidor).
2. Leer las tarjetas: 8,45 % sobre el ECA · PM10 16,22 % · ATE y SJL 57 h · NO2 0 %.
3. Figura 1 (PA1), Figura 2 (PA2), Figura 4 (PA3), tabla meteo (PA4).
4. Mostrar la nota de advertencia (datos de muestra, semana 01–07/07/2024) y decirla en voz alta.

### Paso 3 — Spark (Fran)
En Google Colab, subir `contaminantes_muestra.csv` y `meteorologia_muestra.csv` y correr
`03_Spark_Final.ipynb` en orden. O en local:
```bash
cd 02_Spark
python3 spark_final.py
```
Mostrar Q1 y Q2 y decir en voz alta que coinciden con el ETL:
- Q1: PM10 16,22 % · PM2.5 9,18 % · NO2 0,00 %
- Q2: ATE 57 · SJL 57 · CDM 47 · CRB 42 · SMP 40

### Paso 4 — Cierre (Justin)
Repetir los 3 números clave: **8,45 % de las horas sobre el ECA; PM10 16,22 %;
ATE y SJL con 57 horas “Insalubre para grupos sensibles”**. Agradecer y quedar atentos a las preguntas.

## Defensa — preguntas probables y respuestas cortas

1. **¿Por qué SQLite y no SQL Server en la demo?**
   Mismo modelo lógico; la demo corre sin depender del servidor del laboratorio.
   El DDL de SQL Server está entregado (`01_modelo_dimensional.sql`).
2. **¿Por qué la meteorología es de muestra?**
   El portal del SENAMHI no ofrece descargas para las 10 estaciones REMCA
   (verificado 18/10/2026). No se inventaron datos de otra estación.
3. **¿Por qué 49 rechazos si el notebook del T2 decía 34?**
   El Notebook 02 solo aplicaba RC-01, RC-02, RC-03 y RC-05 sobre F1 (34).
   El total del proyecto es 49: 34 en F1 + 15 en F2 (RC-01: 5, RC-04: 10).
4. **¿Por qué en Spark RC-03 da 22 y en el ETL 13?**
   El conteo bruto de duplicados en Spark es 22; el ETL aplica las reglas en orden
   y 9 de esas filas ya habían sido rechazadas por RC-02 (negativas). 13 + 9 = 22.
   Los válidos coinciden: 4 791.
5. **¿Por qué Kimball / esquema estrella?**
   Consultas analíticas más simples y rápidas; las dimensiones no necesitan
   normalizarse para este análisis.
6. **¿Por qué no hay dashboard en Power BI?**
   Quedó como trabajo futuro (recomendación R3). El dashboard HTML responde las
   preguntas analíticas y sus gráficos son los del informe.
7. **¿Se puede afirmar que el tráfico causa las superaciones?**
   No. No hay datos de tráfico en las fuentes. El patrón diurno (mañana 211 h,
   noche 189 h) es compatible con el tráfico, no una prueba de causalidad.
8. **¿Los datos son reales?**
   La estructura es la real del SENAMHI y el CSV real de contaminantes existe
   (65,33 MB). La demo usa CSV de muestra de la semana 01–07/07/2024; la meteo
   es de muestra. Está advertido en el informe, el dashboard y este guion.
9. **¿Qué harían con más tiempo?**
   Cargar el CSV real con `adaptar_csv_real.py` (4 semanas), probar la carga en
   SQL Server y hacer el dashboard en Power BI (R1, R3, R4).

## Registro de cambios desde el T2 (resumen)

| # | Cambio | Estado |
|---|--------|--------|
| C1 | Notebook 01 decía 288 mediciones → total real 4 791 | Corregido |
| C2 | Discrepancia 34 vs 49 rechazos explicada (RC-04 y F2) | Explicado |
| C3 | Carga fija del Notebook 02 → cruce real `categoria_para()` / `condicion_para()` | Corregido |
| C4 | KPI-1 a KPI-10 calculados y verificados por dos vías | Nuevo |
| C5 | Dashboard HTML autocontenido con 5 gráficos reales | Nuevo |
| C6 | Extensión Spark: notebook + script, 6 consultas, salidas reales | Nuevo |
| C7 | Hallazgos (5), escenarios (4), registro de cambios | Nuevo |
| C8 | Metadatos, seguridad y privacidad documentados | Nuevo |
| C9 | Carga en SQL Server en el laboratorio | Pendiente (R4) |
| C10 | Dashboard en Power BI | Pendiente (R3) |

## Si algo falla en vivo

- **El ETL no corre:** mostrar el log ya guardado (`03_evidencias/evidencia_ejecucion_etl.log`
  en la copia T2/) y el informe §7.2 con los mismos números.
- **Spark no arranca en Colab:** mostrar `spark_log.txt` (salidas reales) y el notebook
  con las salidas ya pegadas.
- **El dashboard no abre:** usar las Figuras 1–5 del informe / PPT láminas 6–8.
- **Pregunta sin respuesta:** decirlo, remitir al informe o a VERIFICACION_FINAL.md.
  No inventar números.
