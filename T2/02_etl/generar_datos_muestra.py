#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador de datos de muestra - T2 Grupo 4 (Caso 8: Calidad del aire)
--------------------------------------------------------------------
Genera dos CSV con la MISMA estructura de las fuentes reales del SENAMHI
(Plataforma Nacional de Datos Abiertos):

  1. contaminantes_muestra.csv : codigo_estacion, fecha, hora, contaminante, concentracion
     (equivale a "Monitoreo de los contaminantes del aire en Lima Metropolitana")
  2. meteorologia_muestra.csv  : codigo_estacion, fecha, hora, temperatura,
                                 humedad_relativa, precipitacion
     (equivale a "Variables Meteorológicas de las Estaciones automáticas")

Incluye INTENCIONALMENTE defectos de calidad típicos de las fuentes reales
(registros incompletos, duplicados, valores imposibles) para que el ETL
demuestre la aplicación de las reglas de calidad RC-01..RC-05.

Periodo simulado: 7 días (2024-07-01 a 2024-07-07), 10 estaciones, 3 contaminantes.
Uso: python3 generar_datos_muestra.py
"""
import csv
import random
from datetime import date, timedelta

random.seed(42)  # reproducibilidad

ESTACIONES = ["ATE", "SBJ", "CDM", "STA", "VMT", "HCH", "SJL", "SMP", "CRB", "PPD"]
CONTAMINANTES = ["PM10", "PM2.5", "NO2"]
# Promedio base por contaminante (µg/m3) y variación típica
BASE = {"PM10": 65.0, "PM2.5": 28.0, "NO2": 45.0}

FECHA_INI = date(2024, 7, 1)
DIAS = 7

SALIDA_CONT = "datos_muestra/contaminantes_muestra.csv"
SALIDA_MET = "datos_muestra/meteorologia_muestra.csv"


def perfil_horario(hora: int) -> float:
    """Factor multiplicador según la hora: picos de tráfico 7-9h y 18-20h."""
    if 7 <= hora <= 9 or 18 <= hora <= 20:
        return 1.6
    if 0 <= hora <= 4:
        return 0.55
    return 1.0


def main():
    filas_cont = []
    filas_met = []

    for d in range(DIAS):
        f = FECHA_INI + timedelta(days=d)
        fs = f.isoformat()
        for est in ESTACIONES:
            sesgo_est = random.uniform(0.8, 1.25)  # cada estación contamina distinto
            for hora in range(24):
                # --- meteorología (grano estación-hora) ---
                temp = round(random.uniform(16.0, 26.0) + (2.0 if 11 <= hora <= 15 else 0), 1)
                hum = round(random.uniform(62.0, 94.0), 1)
                prec = round(random.choice([0.0] * 18 + [0.2, 0.5, 1.1]), 1)
                filas_met.append([est, fs, hora, temp, hum, prec])
                # --- contaminantes (grano estación-hora-contaminante) ---
                for cont in CONTAMINANTES:
                    conc = BASE[cont] * sesgo_est * perfil_horario(hora)
                    conc = round(random.gauss(conc, conc * 0.15), 2)
                    filas_cont.append([est, fs, hora, cont, conc])

    # ============ DEFECTOS INTENCIONALES (como en la fuente real) ============
    # D1: duplicados exactos (falla RC-03)
    for i in range(15):
        filas_cont.append(list(random.choice(filas_cont)))
    # D2: concentraciones negativas imposibles (falla RC-02)
    for i in range(10):
        fila = list(random.choice(filas_cont))
        fila[4] = round(-random.uniform(1, 20), 2)
        filas_cont.append(fila)
    # D3: nulos en clave (falla RC-01)
    for i in range(8):
        fila = list(random.choice(filas_cont))
        fila[0] = ""  # estación vacía
        filas_cont.append(fila)
    for i in range(5):
        fila = list(random.choice(filas_met))
        fila[1] = ""  # fecha vacía
        filas_met.append(fila)
    # D4: humedad fuera de rango 0-100 (falla RC-04)
    for i in range(6):
        fila = list(random.choice(filas_met))
        fila[4] = round(random.uniform(101, 130), 1)
        filas_met.append(fila)
    # D5: temperatura imposible (falla RC-04)
    for i in range(4):
        fila = list(random.choice(filas_met))
        fila[3] = round(random.uniform(46, 60), 1)
        filas_met.append(fila)
    # D6: estación inexistente (falla RC-05 - integridad referencial)
    for i in range(6):
        fila = list(random.choice(filas_cont))
        fila[0] = "XXX"
        filas_cont.append(fila)
    # D7: huecos de completitud: se eliminan ~5% de horas (falla RC-01 parcial)
    random.shuffle(filas_cont)
    filas_cont = filas_cont[: int(len(filas_cont) * 0.95)]

    random.shuffle(filas_cont)
    random.shuffle(filas_met)

    with open(SALIDA_CONT, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["codigo_estacion", "fecha", "hora", "contaminante", "concentracion"])
        w.writerows(filas_cont)

    with open(SALIDA_MET, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["codigo_estacion", "fecha", "hora", "temperatura",
                    "humedad_relativa", "precipitacion"])
        w.writerows(filas_met)

    print(f"OK: {len(filas_cont)} filas -> {SALIDA_CONT}")
    print(f"OK: {len(filas_met)} filas -> {SALIDA_MET}")


if __name__ == "__main__":
    main()
