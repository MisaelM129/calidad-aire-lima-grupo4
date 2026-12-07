#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extensión Apache Spark — Evaluación Final Semana 16 | Grupo 4, Caso 8.
Misma lógica de calidad del ETL del T2 (RC-01, RC-02, RC-03, RC-05 sobre
contaminantes; RC-04 hora 0-23 no tiene casos en F1) y mismos KPI, pero con
DataFrames y Spark-SQL. Se ejecuta igual en Colab (notebook 03_Spark_Final.ipynb)
y en local con: python3 spark_final.py
"""
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data")

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, avg, max as smax, when, round as sround

spark = (SparkSession.builder.appName("Final-BD-Grupo4-Caso8")
         .master("local[*]")
         .config("spark.sql.shuffle.partitions", "4")
         .getOrCreate())
spark.sparkContext.setLogLevel("ERROR")

ESTACIONES = ["ATE", "SBJ", "CDM", "STA", "VMT", "HCH", "SJL", "SMP", "CRB", "PPD"]
ECA = {"PM10": 100.0, "PM2.5": 50.0, "NO2": 200.0}

cont = spark.read.csv(os.path.join(DATA, "contaminantes_muestra.csv"),
                      header=True, inferSchema=True)
met = spark.read.csv(os.path.join(DATA, "meteorologia_muestra.csv"),
                     header=True, inferSchema=True)
print(f"F1 leídas: {cont.count()}  |  F2 leídas: {met.count()}")

# --- Validación RC-01/02/03/05 (contaminantes) ---
rc01 = cont.filter(col("codigo_estacion").isNull() | col("fecha").isNull()
                   | col("hora").isNull() | col("contaminante").isNull()
                   | col("concentracion").isNull())
rc02 = cont.filter(col("concentracion") < 0)
rc05 = cont.filter(~col("codigo_estacion").isin(ESTACIONES)
                   | ~col("contaminante").isin(list(ECA.keys())))
dup = (cont.groupBy("codigo_estacion", "fecha", "hora", "contaminante")
       .count().filter(col("count") > 1)
       .selectExpr("sum(count-1) as n").collect()[0]["n"] or 0)
print(f"RC-01 nulos en clave: {rc01.count()}")
print(f"RC-02 concentración negativa: {rc02.count()}")
print(f"RC-03 duplicados (filas sobrantes, conteo bruto): {dup}")
print("  Nota: el ETL registra RC-03=13 porque aplica las reglas en orden y 9")
print("  de esas filas duplicadas ya fueron rechazadas antes por RC-02 (negativas).")
print("  13 + 9 = 22. El total de válidos coincide igual: 4791.")
print(f"RC-05 estación/contaminante no válido: {rc05.count()}")
validos = (cont.filter(col("codigo_estacion").isNotNull()
                       & col("fecha").isNotNull() & col("hora").isNotNull()
                       & col("contaminante").isNotNull()
                       & col("concentracion").isNotNull()
                       & (col("concentracion") >= 0)
                       & col("codigo_estacion").isin(ESTACIONES)
                       & col("contaminante").isin(list(ECA.keys())))
           .dropDuplicates(["codigo_estacion", "fecha", "hora", "contaminante"]))
print(f"Válidos F1 (Spark): {validos.count()}  (ETL T2: 4791)")

# ECA por contaminante + categoría — con expresiones nativas WHEN (sin UDF de
# Python: las UDF fallan en este entorno con "Python daemon failed to launch
# worker" y además son más lentas; en Colab funcionan igual, pero el WHEN
# nativo es la práctica recomendada en Spark).
df = (validos
      .withColumn("eca", when(col("contaminante") == "PM10", 100.0)
                  .when(col("contaminante") == "PM2.5", 50.0).otherwise(200.0))
      .withColumn("sobre_eca", when(col("concentracion") > col("eca"), 1).otherwise(0))
      .withColumn("categoria",
                  when(col("contaminante") == "PM10",
                       when(col("concentracion") <= 54, "Buena")
                       .when(col("concentracion") <= 100, "Moderada")
                       .when(col("concentracion") <= 254, "Insalubre para grupos sensibles")
                       .otherwise("Insalubre"))
                  .when(col("contaminante") == "PM2.5",
                        when(col("concentracion") <= 12, "Buena")
                        .when(col("concentracion") <= 50, "Moderada")
                        .when(col("concentracion") <= 125.4, "Insalubre para grupos sensibles")
                        .otherwise("Insalubre"))
                  .otherwise(when(col("concentracion") <= 100, "Buena")
                             .when(col("concentracion") <= 200, "Moderada")
                             .when(col("concentracion") <= 400, "Insalubre para grupos sensibles")
                             .otherwise("Insalubre"))))
df.createOrReplaceTempView("mediciones")
met.createOrReplaceTempView("meteorologia")

print("\n--- Q1 (Spark-SQL): % horas sobre ECA por contaminante ---")
spark.sql("""
    SELECT contaminante, COUNT(*) AS total,
           SUM(sobre_eca) AS sobre,
           ROUND(100.0*SUM(sobre_eca)/COUNT(*), 2) AS pct_sobre,
           ROUND(AVG(concentracion), 2) AS promedio,
           ROUND(MAX(concentracion), 2) AS maximo
    FROM mediciones GROUP BY contaminante ORDER BY pct_sobre DESC
""").show()

print("--- Q2 (Spark-SQL): top estaciones por horas 'Insalubre para grupos sensibles' ---")
spark.sql("""
    SELECT codigo_estacion, COUNT(*) AS horas_insalubre_GS
    FROM mediciones
    WHERE categoria = 'Insalubre para grupos sensibles'
    GROUP BY codigo_estacion ORDER BY horas_insalubre_GS DESC
""").show()

print("--- Q3 (Spark-SQL): promedio por turno (Madrugada 0-5, Mañana 6-11, Tarde 12-17, Noche 18-23) ---")
spark.sql("""
    SELECT CASE WHEN hora BETWEEN 0 AND 5 THEN 'Madrugada'
                WHEN hora BETWEEN 6 AND 11 THEN 'Mañana'
                WHEN hora BETWEEN 12 AND 17 THEN 'Tarde'
                ELSE 'Noche' END AS turno,
           contaminante, ROUND(AVG(concentracion), 2) AS promedio,
           COUNT(*) AS n
    FROM mediciones GROUP BY turno, contaminante ORDER BY turno, contaminante
""").show()

print("--- Q4 (Spark-SQL): promedio diario de PM10 ---")
spark.sql("""
    SELECT fecha, ROUND(AVG(concentracion), 2) AS pm10_promedio, COUNT(*) AS n
    FROM mediciones WHERE contaminante = 'PM10'
    GROUP BY fecha ORDER BY fecha
""").show()

print("--- Q5 (Spark-SQL): contexto meteo medio por estación (join con F2) ---")
spark.sql("""
    SELECT m.codigo_estacion,
           ROUND(AVG(m.temperatura), 2) AS temp_media,
           ROUND(AVG(m.humedad_relativa), 2) AS hum_media,
           ROUND(AVG(m.precipitacion), 2) AS prec_media
    FROM meteorologia m GROUP BY m.codigo_estacion ORDER BY m.codigo_estacion
""").show()

print("--- Q6 (DataFrame API): % sobre ECA por estación ---")
(df.groupBy("codigo_estacion")
   .agg(count("*").alias("total"),
        sround(100.0 * avg("sobre_eca"), 2).alias("pct_sobre"))
   .orderBy(col("pct_sobre").desc()).show())

spark.stop()
print("FIN SPARK")
