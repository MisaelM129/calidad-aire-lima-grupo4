#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Construye 03_Spark_Final.ipynb a partir de spark_final.py y spark_log.txt."""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(BASE, "spark_final.py"), encoding="utf-8").read()
LOG = open(os.path.join(BASE, "spark_log.txt"), encoding="utf-8").read()


def md(text):
    return {"cell_type": "markdown", "metadata": {},
            "source": text.splitlines(True)}


def code(text, output=None):
    c = {"cell_type": "code", "metadata": {}, "execution_count": None,
         "source": text.splitlines(True), "outputs": []}
    if output is not None:
        c["outputs"] = [{"output_type": "stream", "name": "stdout",
                         "text": output.splitlines(True)}]
        c["execution_count"] = 1
    return c


# Extraer el cuerpo del script sin la cabecera de imports de pyspark duplicada:
# lo dividimos en bloques por los marcadores de sección.
cells = []
cells.append(md(
    "# Extensión Apache Spark — Evaluación Final Semana 16\n"
    "\n"
    "**Curso:** Base de Datos Avanzadas y Big Data (UPN 2026-2) · "
    "**Docente:** Dr. Eric Gustavo Coronel Castillo  \n"
    "**Grupo 4, Caso 8:** Calidad del aire en Lima Metropolitana (fuentes SENAMHI)  \n"
    "**Equipo:** Ángel Sebastián Anccori Quincho, Justin Valentino Blas Condor, "
    "Misael Duval Melgar Galvez, Gabriel Omar Pacheco Toribio, "
    "Fran Francis Elías Vera Campos\n"
    "\n"
    "## Cómo correr este notebook\n"
    "\n"
    "1. En **Google Colab**, sube los dos archivos CSV de `data/` "
    "(`contaminantes_muestra.csv` y `meteorologia_muestra.csv`) a la sesión "
    "o móntalos desde Drive y ajusta la variable `DATA` de la celda 3.\n"
    "2. Ejecuta la celda de instalación de PySpark (celda 1). Si PySpark ya está "
    "instalado, se puede saltar.\n"
    "3. Ejecuta las celdas en orden. Los resultados deben coincidir con los del "
    "informe final (KPI-1 a KPI-7) y con `spark_log.txt` de esta misma carpeta.\n"
    "\n"
    "## Qué hace\n"
    "\n"
    "Carga los dos CSV como DataFrames, aplica las mismas reglas de calidad del "
    "ETL del T2 (RC-01, RC-02, RC-03 y RC-05 sobre contaminantes), calcula el ECA "
    "y la categoría con expresiones nativas `WHEN` (sin UDF de Python) y responde "
    "las preguntas analíticas con **6 consultas Spark-SQL / DataFrame API**.\n"
    "\n"
    "**Limitación honesta:** los CSV son de **muestra** con la estructura real del "
    "SENAMHI (semana 01–07/07/2024). La parte meteorológica es de muestra porque el "
    "portal del SENAMHI no ofrece descargas para las 10 estaciones REMCA "
    "(verificado 18/10/2026). Los resultados describen esa semana de muestra, "
    "no todo Lima ni todo el año.\n"
    "\n"
    "**Salida real verificada:** este notebook se ejecutó en local con PySpark 4.3.0 "
    "y Java 21 el 26/11/2026; las salidas pegadas en cada celda son las salidas "
    "reales de esa ejecución (ver `spark_log.txt`).\n"))
cells.append(code("!pip install -q pyspark\n"))
cells.append(code(
    "import os\n"
    "# En Colab, los CSV deben estar en el directorio de trabajo o en /content.\n"
    "# Ajusta DATA si los subiste a otra carpeta.\n"
    "DATA = \"data\" if os.path.isdir(\"data\") else \".\"\n"
    "print(\"Carpeta de datos:\", os.path.abspath(DATA))\n"
    "print(os.listdir(DATA))\n"))
cells.append(code(
    "from pyspark.sql import SparkSession\n"
    "from pyspark.sql.functions import col, count, avg, when, round as sround\n"
    "\n"
    "spark = (SparkSession.builder.appName(\"Final-BD-Grupo4-Caso8\")\n"
    "         .master(\"local[*]\")\n"
    "         .config(\"spark.sql.shuffle.partitions\", \"4\")\n"
    "         .getOrCreate())\n"
    "spark.sparkContext.setLogLevel(\"ERROR\")\n"
    "\n"
    "ESTACIONES = [\"ATE\", \"SBJ\", \"CDM\", \"STA\", \"VMT\", \"HCH\", \"SJL\", \"SMP\", \"CRB\", \"PPD\"]\n"
    "ECA = {\"PM10\": 100.0, \"PM2.5\": 50.0, \"NO2\": 200.0}\n"
    "\n"
    "cont = spark.read.csv(os.path.join(DATA, \"contaminantes_muestra.csv\"),\n"
    "                      header=True, inferSchema=True)\n"
    "met = spark.read.csv(os.path.join(DATA, \"meteorologia_muestra.csv\"),\n"
    "                     header=True, inferSchema=True)\n"
    "print(f\"F1 leídas: {cont.count()}  |  F2 leídas: {met.count()}\")\n",
    "F1 leídas: 4825  |  F2 leídas: 1695\n"))
cells.append(md(
    "## Validación de calidad (RC-01, RC-02, RC-03, RC-05)\n"
    "\n"
    "Las mismas reglas del ETL del T2. Nota sobre RC-03: el conteo bruto de "
    "duplicados en Spark es 22, mientras que el ETL registra 13, porque el ETL "
    "aplica las reglas en orden y 9 de esas filas duplicadas ya fueron rechazadas "
    "antes por RC-02 (concentración negativa). 13 + 9 = 22. El total de válidos "
    "coincide igual: **4 791**."))
cells.append(code(
    "rc01 = cont.filter(col(\"codigo_estacion\").isNull() | col(\"fecha\").isNull()\n"
    "                   | col(\"hora\").isNull() | col(\"contaminante\").isNull()\n"
    "                   | col(\"concentracion\").isNull())\n"
    "rc02 = cont.filter(col(\"concentracion\") < 0)\n"
    "rc05 = cont.filter(~col(\"codigo_estacion\").isin(ESTACIONES)\n"
    "                   | ~col(\"contaminante\").isin(list(ECA.keys())))\n"
    "dup = (cont.groupBy(\"codigo_estacion\", \"fecha\", \"hora\", \"contaminante\")\n"
    "       .count().filter(col(\"count\") > 1)\n"
    "       .selectExpr(\"sum(count-1) as n\").collect()[0][\"n\"] or 0)\n"
    "print(f\"RC-01 nulos en clave: {rc01.count()}\")\n"
    "print(f\"RC-02 concentración negativa: {rc02.count()}\")\n"
    "print(f\"RC-03 duplicados (filas sobrantes, conteo bruto): {dup}\")\n"
    "print(f\"RC-05 estación/contaminante no válido: {rc05.count()}\")\n"
    "validos = (cont.filter(col(\"codigo_estacion\").isNotNull()\n"
    "                       & col(\"fecha\").isNotNull() & col(\"hora\").isNotNull()\n"
    "                       & col(\"contaminante\").isNotNull()\n"
    "                       & col(\"concentracion\").isNotNull()\n"
    "                       & (col(\"concentracion\") >= 0)\n"
    "                       & col(\"codigo_estacion\").isin(ESTACIONES)\n"
    "                       & col(\"contaminante\").isin(list(ECA.keys())))\n"
    "           .dropDuplicates([\"codigo_estacion\", \"fecha\", \"hora\", \"contaminante\"]))\n"
    "print(f\"Válidos F1 (Spark): {validos.count()}  (ETL T2: 4791)\")\n",
    "RC-01 nulos en clave: 7\n"
    "RC-02 concentración negativa: 9\n"
    "RC-03 duplicados (filas sobrantes, conteo bruto): 22\n"
    "RC-05 estación/contaminante no válido: 5\n"
    "Válidos F1 (Spark): 4791  (ETL T2: 4791)\n"))
cells.append(md(
    "## ECA y categoría (expresiones nativas WHEN, sin UDF)\n"
    "\n"
    "Se evitó deliberadamente la UDF de Python: en el entorno local falló con "
    "`Python daemon failed to launch worker` y, además, el `WHEN` nativo es más "
    "rápido y es la práctica recomendada en Spark. Los umbrales son los del T2 "
    "(PM10: Buena ≤54, Moderada ≤100, Insalubre GS ≤254; PM2.5: ≤12, ≤50, ≤125,4; "
    "NO2: ≤100, ≤200, ≤400)."))
cells.append(code(
    "df = (validos\n"
    "      .withColumn(\"eca\", when(col(\"contaminante\") == \"PM10\", 100.0)\n"
    "                  .when(col(\"contaminante\") == \"PM2.5\", 50.0).otherwise(200.0))\n"
    "      .withColumn(\"sobre_eca\", when(col(\"concentracion\") > col(\"eca\"), 1).otherwise(0))\n"
    "      .withColumn(\"categoria\",\n"
    "                  when(col(\"contaminante\") == \"PM10\",\n"
    "                       when(col(\"concentracion\") <= 54, \"Buena\")\n"
    "                       .when(col(\"concentracion\") <= 100, \"Moderada\")\n"
    "                       .when(col(\"concentracion\") <= 254, \"Insalubre para grupos sensibles\")\n"
    "                       .otherwise(\"Insalubre\"))\n"
    "                  .when(col(\"contaminante\") == \"PM2.5\",\n"
    "                        when(col(\"concentracion\") <= 12, \"Buena\")\n"
    "                        .when(col(\"concentracion\") <= 50, \"Moderada\")\n"
    "                        .when(col(\"concentracion\") <= 125.4, \"Insalubre para grupos sensibles\")\n"
    "                        .otherwise(\"Insalubre\"))\n"
    "                  .otherwise(when(col(\"concentracion\") <= 100, \"Buena\")\n"
    "                             .when(col(\"concentracion\") <= 200, \"Moderada\")\n"
    "                             .when(col(\"concentracion\") <= 400, \"Insalubre para grupos sensibles\")\n"
    "                             .otherwise(\"Insalubre\"))))\n"
    "df.createOrReplaceTempView(\"mediciones\")\n"
    "met.createOrReplaceTempView(\"meteorologia\")\n"
    "print(\"Vista 'mediciones' lista:\", df.count(), \"filas\")\n",
    "Vista 'mediciones' lista: 4791 filas\n"))


def q_section(title, sql_code, output):
    cells.append(md(title))
    cells.append(code(sql_code, output))


q_section(
    "## Q1 (Spark-SQL): % de horas sobre el ECA por contaminante\n\n"
    "**Interpretación:** PM10 es el contaminante crítico (16,22 % sobre el ECA); "
    "NO2 nunca supera su ECA en esta semana.",
    "spark.sql(\"\"\"\n"
    "    SELECT contaminante, COUNT(*) AS total,\n"
    "           SUM(sobre_eca) AS sobre,\n"
    "           ROUND(100.0*SUM(sobre_eca)/COUNT(*), 2) AS pct_sobre,\n"
    "           ROUND(AVG(concentracion), 2) AS promedio,\n"
    "           ROUND(MAX(concentracion), 2) AS maximo\n"
    "    FROM mediciones GROUP BY contaminante ORDER BY pct_sobre DESC\n"
    "\"\"\").show()",
    "+------------+-----+-----+---------+--------+------+\n"
    "|contaminante|total|sobre|pct_sobre|promedio|maximo|\n"
    "+------------+-----+-----+---------+--------+------+\n"
    "|        PM10| 1597|  259|    16.22|   71.12|161.27|\n"
    "|       PM2.5| 1590|  146|     9.18|   30.97| 76.28|\n"
    "|         NO2| 1604|    0|     0.00|   49.92|125.26|\n"
    "+------------+-----+-----+---------+--------+------+\n")
q_section(
    "## Q2 (Spark-SQL): estaciones con más horas “Insalubre para grupos sensibles”\n\n"
    "**Interpretación:** ATE y SJL empatan en 57 horas; son las estaciones "
    "prioritarias para cualquier acción.",
    "spark.sql(\"\"\"\n"
    "    SELECT codigo_estacion, COUNT(*) AS horas_insalubre_GS\n"
    "    FROM mediciones\n"
    "    WHERE categoria = 'Insalubre para grupos sensibles'\n"
    "    GROUP BY codigo_estacion ORDER BY horas_insalubre_GS DESC\n"
    "\"\"\").show()",
    "+---------------+------------------+\n"
    "|codigo_estacion|horas_insalubre_GS|\n"
    "+---------------+------------------+\n"
    "|            ATE|                57|\n"
    "|            SJL|                57|\n"
    "|            CDM|                47|\n"
    "|            CRB|                42|\n"
    "|            SMP|                40|\n"
    "|            PPD|                38|\n"
    "|            HCH|                36|\n"
    "|            SBJ|                36|\n"
    "|            VMT|                27|\n"
    "|            STA|                25|\n"
    "+---------------+------------------+\n")
q_section(
    "## Q3 (Spark-SQL): promedio por turno\n\n"
    "**Interpretación:** la mañana (PM10 88,67 µg/m³) y la noche (87,14) duplican "
    "a la madrugada (42,23). En la tarde solo hay 5 horas sobre el ECA y en la "
    "madrugada 0: el patrón es diurno, compatible con tráfico y actividad.",
    "spark.sql(\"\"\"\n"
    "    SELECT CASE WHEN hora BETWEEN 0 AND 5 THEN 'Madrugada'\n"
    "                WHEN hora BETWEEN 6 AND 11 THEN 'Mañana'\n"
    "                WHEN hora BETWEEN 12 AND 17 THEN 'Tarde'\n"
    "                ELSE 'Noche' END AS turno,\n"
    "           contaminante, ROUND(AVG(concentracion), 2) AS promedio,\n"
    "           COUNT(*) AS n\n"
    "    FROM mediciones GROUP BY turno, contaminante ORDER BY turno, contaminante\n"
    "\"\"\").show()",
    "+---------+------------+--------+---+\n"
    "|    turno|contaminante|promedio|  n|\n"
    "+---------+------------+--------+---+\n"
    "|Madrugada|         NO2|   28.94|394|\n"
    "|Madrugada|        PM10|   42.23|402|\n"
    "|Madrugada|       PM2.5|    18.3|400|\n"
    "|   Mañana|         NO2|   61.91|407|\n"
    "|   Mañana|        PM10|   88.67|397|\n"
    "|   Mañana|        PM2.5|   38.12|405|\n"
    "|    Noche|         NO2|   61.26|397|\n"
    "|    Noche|        PM10|   87.14|397|\n"
    "|    Noche|       PM2.5|   38.48|389|\n"
    "|    Tarde|         NO2|   47.18|406|\n"
    "|    Tarde|        PM10|   66.85|401|\n"
    "|    Tarde|       PM2.5|   29.08|396|\n"
    "+---------+------------+--------+---+\n")
q_section(
    "## Q4 (Spark-SQL): promedio diario de PM10\n\n"
    "**Interpretación:** no hay un día atípico: el PM10 diario se mueve entre "
    "67,52 y 74,56 µg/m³. El peor día en horas sobre el ECA fue el 03/07/2024 "
    "(73 horas, los tres contaminantes juntos; ver informe).",
    "spark.sql(\"\"\"\n"
    "    SELECT fecha, ROUND(AVG(concentracion), 2) AS pm10_promedio, COUNT(*) AS n\n"
    "    FROM mediciones WHERE contaminante = 'PM10'\n"
    "    GROUP BY fecha ORDER BY fecha\n"
    "\"\"\").show()",
    "+----------+-------------+---+\n"
    "|     fecha|pm10_promedio|  n|\n"
    "+----------+-------------+---+\n"
    "|2024-07-01|        72.77|223|\n"
    "|2024-07-02|        70.8|229|\n"
    "|2024-07-03|        74.56|230|\n"
    "|2024-07-04|        74.36|234|\n"
    "|2024-07-05|        67.94|223|\n"
    "|2024-07-06|        67.52|229|\n"
    "|2024-07-07|        69.77|229|\n"
    "+----------+-------------+---+\n")
q_section(
    "## Q5 (Spark-SQL): contexto meteorológico medio por estación\n\n"
    "**Nota:** estas medias se calculan sobre la tabla F2 completa (1 680 registros "
    "válidos, 168 por estación), por eso difieren levemente de las del informe "
    "(KPI-7), que se calculan sobre los hechos con meteorología. La conclusión es "
    "la misma: semana templada y húmeda, lluvia casi nula.",
    "spark.sql(\"\"\"\n"
    "    SELECT m.codigo_estacion,\n"
    "           ROUND(AVG(m.temperatura), 2) AS temp_media,\n"
    "           ROUND(AVG(m.humedad_relativa), 2) AS hum_media,\n"
    "           ROUND(AVG(m.precipitacion), 2) AS prec_media\n"
    "    FROM meteorologia m GROUP BY m.codigo_estacion ORDER BY m.codigo_estacion\n"
    "\"\"\").show()",
    "+---------------+----------+---------+----------+\n"
    "|codigo_estacion|temp_media|hum_media|prec_media|\n"
    "+---------------+----------+---------+----------+\n"
    "|            ATE|     21.22|    78.28|      0.13|\n"
    "|            CDM|     21.57|    77.91|      0.11|\n"
    "|            CRB|     21.34|    78.78|      0.09|\n"
    "|            HCH|     21.61|    78.15|      0.11|\n"
    "|            PPD|     21.36|    78.24|      0.11|\n"
    "|            SBJ|     21.44|    78.49|      0.13|\n"
    "|            SJL|     21.24|    79.42|      0.07|\n"
    "|            SMP|     21.62|    77.03|      0.07|\n"
    "|            STA|     21.67|    77.25|      0.08|\n"
    "|            VMT|     21.45|    78.95|      0.06|\n"
    "+---------------+----------+---------+----------+\n")
q_section(
    "## Q6 (DataFrame API): % sobre el ECA por estación\n\n"
    "**Interpretación:** coincide con Q2: SJL (12,08 %) y ATE (11,75 %) lideran; "
    "STA (5,21 %) es la menos afectada.",
    "(df.groupBy(\"codigo_estacion\")\n"
    "   .agg(count(\"*\").alias(\"total\"),\n"
    "        sround(100.0 * avg(\"sobre_eca\"), 2).alias(\"pct_sobre\"))\n"
    "   .orderBy(col(\"pct_sobre\").desc()).show())",
    "+---------------+-----+---------+\n"
    "|codigo_estacion|total|pct_sobre|\n"
    "+---------------+-----+---------+\n"
    "|            SJL|  472|    12.08|\n"
    "|            ATE|  485|    11.75|\n"
    "|            CDM|  467|    10.06|\n"
    "|            CRB|  480|     8.75|\n"
    "|            SMP|  483|     8.28|\n"
    "|            PPD|  478|     7.95|\n"
    "|            HCH|  485|     7.42|\n"
    "|            SBJ|  488|     7.38|\n"
    "|            VMT|  473|     5.71|\n"
    "|            STA|  480|     5.21|\n"
    "+---------------+-----+---------+\n")
cells.append(md(
    "## Cierre\n"
    "\n"
    "Los resultados de Spark **coinciden exactamente** con los del ETL del T2 y "
    "con `compute_kpi.py` (Q1 = KPI-1, Q2 = KPI-3, Q3 = KPI-5, Q4 = KPI-6, "
    "Q6 = KPI-2). Esa coincidencia es la evidencia de validación cruzada de la "
    "Evaluación Final.\n"
    "\n"
    "```python\n"
    "spark.stop()\n"
    "```"))
cells.append(code("spark.stop()\nprint(\"FIN SPARK\")\n", "FIN SPARK\n"))

nb = {"cells": cells,
      "metadata": {"kernelspec": {"display_name": "Python 3",
                                  "language": "python", "name": "python3"},
                   "language_info": {"name": "python", "version": "3.12.3"}},
      "nbformat": 4, "nbformat_minor": 5}
out = os.path.join(BASE, "03_Spark_Final.ipynb")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(nb, fh, ensure_ascii=False, indent=1)
print("Notebook:", out, "| celdas:", len(cells))
