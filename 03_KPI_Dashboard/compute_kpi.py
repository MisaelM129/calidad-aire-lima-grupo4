#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KPI — Evaluación Final Semana 16 | Base de Datos Avanzadas y Big Data
Grupo 4, Caso 8: Calidad del aire en Lima Metropolitana.
Fuente ÚNICA de los números: data/dm_calidad_aire_demo.db (copia de la BD
demo del T2, generada por etl_calidad_aire.py) y los CSV de muestra en data/.
No se inventa ningún número: todo sale de consultas SQL sobre esa BD.
Uso: python3 compute_kpi.py   (escribe kpi_resultados.csv y prints)
"""
import csv
import os
import sqlite3

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "..", "data", "dm_calidad_aire_demo.db")
OUT = os.path.join(BASE, "kpi_resultados.csv")

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row


def q(sql, args=()):
    return [dict(r) for r in con.execute(sql, args)]


def one(sql, args=()):
    r = con.execute(sql, args).fetchone()
    return dict(r) if r else {}


rows_out = []  # (kpi, dimension, valor, unidad, fuente)


def add(kpi, dim, valor, unidad, fuente="Fact_Medicion + dimensiones (BD demo)"):
    rows_out.append({"kpi": kpi, "dimension": dim, "valor": valor,
                     "unidad": unidad, "fuente": fuente})


print("=" * 70)
print("KPI — EVALUACIÓN FINAL SEMANA 16 | GRUPO 4 CASO 8")
print("=" * 70)

# --- 0. Conteos de control (verificación) ---
c = one("SELECT COUNT(*) n FROM Fact_Medicion")
print(f"\n[CONTROL] Fact_Medicion: {c['n']} filas")
add("control_hechos", "total", c["n"], "filas")
for t in ["Dim_Tiempo", "Dim_Estacion", "Dim_Contaminante", "Dim_Categoria",
          "Dim_Condicion", "stg_rechazos"]:
    n = one(f"SELECT COUNT(*) n FROM {t}")["n"]
    print(f"[CONTROL] {t}: {n}")
    add("control_dimension", t, n, "filas")

# --- KPI-1: % de horas sobre el ECA, por contaminante ---
print("\n[KPI-1] % horas sobre ECA por contaminante (conc > ECA)")
for r in q("""
    SELECT dc.codigo AS cont, dc.eca AS eca, COUNT(*) AS total,
           SUM(CASE WHEN f.concentracion > dc.eca THEN 1 ELSE 0 END) AS sobre,
           ROUND(100.0*SUM(CASE WHEN f.concentracion > dc.eca THEN 1 ELSE 0 END)
                 /COUNT(*), 2) AS pct_sobre,
           ROUND(AVG(f.concentracion), 2) AS prom,
           ROUND(MAX(f.concentracion), 2) AS maximo
    FROM Fact_Medicion f JOIN Dim_Contaminante dc
      ON dc.id_contaminante = f.id_contaminante
    GROUP BY dc.codigo, dc.eca ORDER BY pct_sobre DESC"""):
    print(f"  {r['cont']} (ECA {r['eca']}): {r['sobre']}/{r['total']} = "
          f"{r['pct_sobre']}% sobre ECA | prom {r['prom']} | máx {r['maximo']}")
    add("pct_sobre_ECA", r["cont"], r["pct_sobre"], "%")
    add("promedio_concentracion", r["cont"], r["prom"], "µg/m³")
    add("maximo_concentracion", r["cont"], r["maximo"], "µg/m³")
    add("horas_sobre_ECA", r["cont"], r["sobre"], "horas")

# --- KPI-2: % sobre ECA por estación (todos los contaminantes) ---
print("\n[KPI-2] % horas sobre ECA por estación")
for r in q("""
    SELECT e.codigo AS est, COUNT(*) AS total,
           SUM(CASE WHEN f.concentracion > dc.eca THEN 1 ELSE 0 END) AS sobre,
           ROUND(100.0*SUM(CASE WHEN f.concentracion > dc.eca THEN 1 ELSE 0 END)
                 /COUNT(*), 2) AS pct_sobre
    FROM Fact_Medicion f
    JOIN Dim_Estacion e ON e.id_estacion = f.id_estacion
    JOIN Dim_Contaminante dc ON dc.id_contaminante = f.id_contaminante
    GROUP BY e.codigo ORDER BY pct_sobre DESC"""):
    print(f"  {r['est']}: {r['sobre']}/{r['total']} = {r['pct_sobre']}%")
    add("pct_sobre_ECA_estacion", r["est"], r["pct_sobre"], "%")

# --- KPI-3: horas 'Insalubre para grupos sensibles' por estación ---
print("\n[KPI-3] Horas 'Insalubre para grupos sensibles' por estación")
for r in q("""
    SELECT e.codigo AS est, COUNT(*) AS horas
    FROM Fact_Medicion f
    JOIN Dim_Estacion e ON e.id_estacion = f.id_estacion
    JOIN Dim_Categoria c ON c.id_categoria = f.id_categoria
    WHERE c.categoria = 'Insalubre para grupos sensibles'
    GROUP BY e.codigo ORDER BY horas DESC"""):
    print(f"  {r['est']}: {r['horas']} horas")
    add("horas_insalubre_GS", r["est"], r["horas"], "horas")

# --- KPI-4: distribución por categoría y contaminante ---
print("\n[KPI-4] Distribución por categoría (horas) por contaminante")
for r in q("""
    SELECT dc.codigo AS cont, c.categoria AS cat, COUNT(*) AS horas
    FROM Fact_Medicion f
    JOIN Dim_Contaminante dc ON dc.id_contaminante = f.id_contaminante
    JOIN Dim_Categoria c ON c.id_categoria = f.id_categoria
    GROUP BY dc.codigo, c.categoria ORDER BY dc.codigo, horas DESC"""):
    print(f"  {r['cont']} | {r['cat']}: {r['horas']}")
    add("horas_por_categoria", f"{r['cont']} | {r['cat']}", r["horas"], "horas")

# --- KPI-5: promedios por turno ---
print("\n[KPI-5] Concentración promedio por turno y contaminante")
for r in q("""
    SELECT t.turno AS turno, dc.codigo AS cont,
           ROUND(AVG(f.concentracion), 2) AS prom, COUNT(*) AS n
    FROM Fact_Medicion f
    JOIN Dim_Tiempo t ON t.id_tiempo = f.id_tiempo
    JOIN Dim_Contaminante dc ON dc.id_contaminante = f.id_contaminante
    GROUP BY t.turno, dc.codigo ORDER BY t.turno, dc.codigo"""):
    print(f"  {r['turno']} | {r['cont']}: prom {r['prom']} (n={r['n']})")
    add("promedio_por_turno", f"{r['turno']} | {r['cont']}", r["prom"], "µg/m³")

# --- KPI-6: promedios por día ---
print("\n[KPI-6] Concentración promedio por día y contaminante")
for r in q("""
    SELECT t.fecha AS fecha, dc.codigo AS cont,
           ROUND(AVG(f.concentracion), 2) AS prom, COUNT(*) AS n
    FROM Fact_Medicion f
    JOIN Dim_Tiempo t ON t.id_tiempo = f.id_tiempo
    JOIN Dim_Contaminante dc ON dc.id_contaminante = f.id_contaminante
    GROUP BY t.fecha, dc.codigo ORDER BY t.fecha, dc.codigo"""):
    print(f"  {r['fecha']} | {r['cont']}: prom {r['prom']} (n={r['n']})")
    add("promedio_por_dia", f"{r['fecha']} | {r['cont']}", r["prom"], "µg/m³")

# --- KPI-7: contexto meteorológico por estación ---
print("\n[KPI-7] Contexto meteorológico medio por estación (solo hechos con meteo)")
for r in q("""
    SELECT e.codigo AS est,
           ROUND(AVG(f.temperatura), 2) AS temp_media,
           ROUND(AVG(f.humedad), 2) AS hum_media,
           ROUND(AVG(f.precipitacion), 2) AS prec_media,
           COUNT(*) AS n_con_meteo
    FROM Fact_Medicion f
    JOIN Dim_Estacion e ON e.id_estacion = f.id_estacion
    WHERE f.temperatura IS NOT NULL
    GROUP BY e.codigo ORDER BY e.codigo"""):
    print(f"  {r['est']}: {r['temp_media']} °C | {r['hum_media']} % HR | "
          f"{r['prec_media']} mm (n={r['n_con_meteo']})")
    add("temp_media", r["est"], r["temp_media"], "°C")
    add("humedad_media", r["est"], r["hum_media"], "%")
    add("precipitacion_media", r["est"], r["prec_media"], "mm")

# --- KPI-8: rechazos por regla (control de calidad) ---
print("\n[KPI-8] Rechazos por regla (stg_rechazos)")
for r in q("SELECT regla, COUNT(*) AS n FROM stg_rechazos GROUP BY regla ORDER BY regla"):
    print(f"  {r['regla']}: {r['n']}")
    add("rechazos_por_regla", r["regla"], r["n"], "filas")

# --- KPI-9: trazabilidad de ejemplo ---
print("\n[KPI-9] Ejemplo de trazabilidad")
r = one("""
    SELECT e.codigo AS est, t.fecha AS fecha, t.hora AS hora,
           dc.codigo AS cont, f.concentracion AS conc, c.categoria AS cat
    FROM Fact_Medicion f
    JOIN Dim_Estacion e ON e.id_estacion = f.id_estacion
    JOIN Dim_Tiempo t ON t.id_tiempo = f.id_tiempo
    JOIN Dim_Contaminante dc ON dc.id_contaminante = f.id_contaminante
    JOIN Dim_Categoria c ON c.id_categoria = f.id_categoria
    WHERE e.codigo='SMP' AND t.fecha='2024-07-02' AND t.hora=7
      AND dc.codigo='PM10'""")
print(f"  {r['est']} {r['fecha']} {r['hora']:02d}:00 {r['cont']} {r['conc']} µg/m³ -> {r['cat']}")

# --- KPI-10: peor hora / peor día (más horas sobre ECA) ---
print("\n[KPI-10] Peor día (horas sobre ECA) y peor turno")
for r in q("""
    SELECT t.fecha AS fecha,
           SUM(CASE WHEN f.concentracion > dc.eca THEN 1 ELSE 0 END) AS sobre
    FROM Fact_Medicion f
    JOIN Dim_Tiempo t ON t.id_tiempo = f.id_tiempo
    JOIN Dim_Contaminante dc ON dc.id_contaminante = f.id_contaminante
    GROUP BY t.fecha ORDER BY sobre DESC LIMIT 1"""):
    print(f"  Peor día: {r['fecha']} con {r['sobre']} horas sobre ECA")
    add("peor_dia_sobre_ECA", r["fecha"], r["sobre"], "horas")
for r in q("""
    SELECT t.turno AS turno,
           SUM(CASE WHEN f.concentracion > dc.eca THEN 1 ELSE 0 END) AS sobre,
           COUNT(*) AS total
    FROM Fact_Medicion f
    JOIN Dim_Tiempo t ON t.id_tiempo = f.id_tiempo
    JOIN Dim_Contaminante dc ON dc.id_contaminante = f.id_contaminante
    GROUP BY t.turno ORDER BY sobre DESC"""):
    print(f"  Turno {r['turno']}: {r['sobre']}/{r['total']} horas sobre ECA")
    add("horas_sobre_ECA_turno", r["turno"], r["sobre"], "horas")

with open(OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["kpi", "dimension", "valor", "unidad", "fuente"])
    w.writeheader()
    w.writerows(rows_out)
print(f"\nCSV guardado: {OUT} ({len(rows_out)} filas)")
print("FIN")
