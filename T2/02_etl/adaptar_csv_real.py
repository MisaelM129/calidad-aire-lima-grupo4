#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Adaptador: CSV real del SENAMHI -> formato largo del ETL
--------------------------------------------------------
El CSV real de "Monitoreo de los contaminantes del aire en Lima
Metropolitana" (datosabiertos.gob.pe) viene en formato ANCHO:
  una fila = una estación + una fecha + una hora,
  con columnas separadas para PM10, PM2.5 y NO2.

El ETL (etl_calidad_aire.py) espera formato LARGO:
  codigo_estacion, fecha, hora, contaminante, concentracion
  (una fila = estación + hora + contaminante).

Este script lee el CSV real, lo "derrite" (melt) a formato largo y lo
deja listo para el ETL. Los valores vacíos del CSV real se omiten
(el ETL los reportaría como rechazos RC-01/RC-02 de todos modos).

Uso:
    python3 adaptar_csv_real.py <csv_real_senamhi> [--desde 2025-09-01] [--hasta 2025-09-07]

Salida: datos_reales/contaminantes_real.csv
Luego, para correr el ETL con datos reales:
    cp datos_reales/contaminantes_real.csv datos_muestra/contaminantes_muestra.csv
    python3 etl_calidad_aire.py
(Ojo: respalda datos_muestra/contaminantes_muestra.csv antes, el script
ofrece hacerlo solo.)
"""
import csv
import os
import sys
import unicodedata
from datetime import date

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SALIDA_DIR = os.path.join(BASE_DIR, "datos_reales")
SALIDA = os.path.join(SALIDA_DIR, "contaminantes_real.csv")

# Estaciones REMCA del T2: nombre normalizado -> código
ESTACIONES_NOMBRE_A_COD = {
    "puente piedra": "PPD", "ppd": "PPD",
    "carabayllo": "CRB", "crb": "CRB",
    "san martin de porres": "SMP", "smp": "SMP",
    "san juan de lurigancho": "SJL", "sjl": "SJL",
    "ate": "ATE", "ceres": "ATE",
    "santa anita": "STA", "sta": "STA",
    "villa maria del triunfo": "VMT", "vmt": "VMT",
    "san borja": "SBJ", "sbj": "SBJ",
    "campo de marte": "CDM", "cdm": "CDM",
    "huachipa": "HCH", "hch": "HCH",
}
CONTAMINANTES = ["PM10", "PM2.5", "NO2"]


def norm(s):
    """minúsculas, sin tildes, sin espacios extra (guiones bajos -> espacios)."""
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("_", " ")
    return " ".join(s.strip().lower().split())


def detectar_columna(cols_norm, candidatos):
    for i, c in enumerate(cols_norm):
        if c in candidatos:
            return i
    return None


def parse_fecha(v):
    v = str(v or "").strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y%m%d", "%Y/%m/%d"):
        try:
            from datetime import datetime
            return datetime.strptime(v, fmt).date()
        except ValueError:
            continue
    return None


def parse_hora(v):
    v = str(v or "").strip().replace("h", "").strip()
    if ":" in v:
        v = v.split(":")[0]
    # Formato SENAMHI real: HHMMSS (p. ej. "50000" = 05:00, "120000" = 12:00)
    if v.isdigit() and len(v) in (5, 6):
        v = v[:-4]
    try:
        h = int(v)
        return h if 0 <= h <= 23 else None
    except (ValueError, TypeError):
        return None


def parse_float(v):
    if v is None:
        return None
    s = str(v).strip()
    if s == "" or s.upper() in {"NA", "N/A", "NULL", "-", "--", "."}:
        return None
    # 1.234,56 (formato latino) vs 1,234.56
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    else:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def leer_csv_real(path):
    # Detectar encoding y separador
    contenido = None
    for enc in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            with open(path, encoding=enc) as fh:
                contenido = fh.read(200000)
            break
        except (UnicodeDecodeError, ValueError):
            continue
    if contenido is None:
        raise RuntimeError("No se pudo leer el archivo con utf-8 ni latin-1")
    lineas = [l for l in contenido.splitlines() if l.strip()][:3]
    sep = ";" if max(l.count(";") for l in lineas) > max(l.count(",") for l in lineas) else ","
    with open(path, newline="", encoding=enc) as fh:
        return list(csv.reader(fh, delimiter=sep)), sep, enc


def main():
    if len(sys.argv) < 2:
        print("Uso: python3 adaptar_csv_real.py <csv_real_senamhi> [--desde AAAA-MM-DD] [--hasta AAAA-MM-DD]")
        sys.exit(1)
    entrada = sys.argv[1]
    desde = hasta = None
    args = sys.argv[2:]
    for i, a in enumerate(args):
        if a == "--desde" and i + 1 < len(args):
            desde = date.fromisoformat(args[i + 1])
        if a == "--hasta" and i + 1 < len(args):
            hasta = date.fromisoformat(args[i + 1])

    filas, sep, enc = leer_csv_real(entrada)
    header = filas[0]
    cols = [norm(c) for c in header]

    i_est = detectar_columna(cols, {"estacion", "station", "nombre", "nombre estacion",
                                   "nombre_estacion", "nombreestacion"})
    i_fec = detectar_columna(cols, {"fecha", "date"})
    i_hor = detectar_columna(cols, {"hora", "hour"})
    i_pm10 = detectar_columna(cols, {"pm10", "pm 10", "pm-10"})
    i_pm25 = detectar_columna(cols, {"pm2.5", "pm 2.5", "pm2 5", "pm25", "pm_2_5", "pm2_5", "pm-2.5"})
    i_no2 = detectar_columna(cols, {"no2", "no 2", "no-2"})

    faltan = [n for n, i in [("estacion", i_est), ("fecha", i_fec), ("hora", i_hor),
                             ("PM10", i_pm10), ("PM2.5", i_pm25), ("NO2", i_no2)] if i is None]
    if faltan:
        print("ERROR: no encontré estas columnas:", ", ".join(faltan))
        print("Columnas del archivo:", header)
        sys.exit(2)

    print(f"Leído: {os.path.basename(entrada)} (sep='{sep}', enc={enc}) -> {len(filas)-1} filas")
    idx_cont = {"PM10": i_pm10, "PM2.5": i_pm25, "NO2": i_no2}

    largas, omitidas_vacias, fechas_fuera, horas_malas, fechas_malas = [], 0, 0, 0, 0
    no_mapeadas = {}
    for n, f in enumerate(filas[1:], start=2):
        def celda(i):
            return f[i] if i < len(f) else ""
        cod = ESTACIONES_NOMBRE_A_COD.get(norm(celda(i_est)))
        if cod is None:
            nombre = str(celda(i_est)).strip()
            if nombre:
                no_mapeadas[nombre] = no_mapeadas.get(nombre, 0) + 1
            continue
        fecha = parse_fecha(celda(i_fec))
        if fecha is None:
            fechas_malas += 1
            continue
        if desde and fecha < desde:
            fechas_fuera += 1
            continue
        if hasta and fecha > hasta:
            fechas_fuera += 1
            continue
        hora = parse_hora(celda(i_hor))
        if hora is None:
            horas_malas += 1
            continue
        for cont, ic in idx_cont.items():
            conc = parse_float(celda(ic))
            if conc is None:
                omitidas_vacias += 1
                continue
            largas.append((cod, fecha.isoformat(), hora, cont, conc))

    os.makedirs(SALIDA_DIR, exist_ok=True)
    with open(SALIDA, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["codigo_estacion", "fecha", "hora", "contaminante", "concentracion"])
        for cod, fec, hor, cont, conc in largas:
            w.writerow([cod, fec, hor, cont, f"{conc:.2f}"])

    print(f"OK: {len(largas)} filas largas -> {os.path.relpath(SALIDA, BASE_DIR)}")
    print(f"  omitidas por valor vacío/NA: {omitidas_vacias}")
    print(f"  fechas fuera de rango: {fechas_fuera} | fechas ilegibles: {fechas_malas} | horas ilegibles: {horas_malas}")
    if no_mapeadas:
        print("  ATENCIÓN: estaciones no mapeadas (filas saltadas):")
        for nombre, c in sorted(no_mapeadas.items(), key=lambda x: -x[1])[:15]:
            print(f"    - {nombre}: {c} filas")
        with open(os.path.join(SALIDA_DIR, "estaciones_no_mapeadas.txt"), "w", encoding="utf-8") as fh:
            for nombre, c in sorted(no_mapeadas.items(), key=lambda x: -x[1]):
                fh.write(f"{nombre}\t{c}\n")
    print("\nPara correr el ETL con estos datos reales:")
    print("  1) cp datos_muestra/contaminantes_muestra.csv /tmp/respaldo_muestra.csv   # respaldo")
    print("  2) cp datos_reales/contaminantes_real.csv datos_muestra/contaminantes_muestra.csv")
    print("  3) python3 etl_calidad_aire.py")


if __name__ == "__main__":
    main()
