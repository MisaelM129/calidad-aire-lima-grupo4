#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ETL - Calidad del aire en Lima Metropolitana | T2 Grupo 4 (Caso 8)
------------------------------------------------------------------
Flujo: EXTRACCIÓN (CSV) -> STAGING -> VALIDACIÓN (RC-01..RC-05)
       -> TRANSFORMACIÓN -> CARGA (dimensiones + hechos) -> BITÁCORA

Fuentes:
  F1: contaminantes_muestra.csv  (estructura SENAMHI: estación, fecha, hora,
      contaminante, concentración µg/m3)
  F2: meteorologia_muestra.csv   (estructura SENAMHI: estación, fecha, hora,
      temperatura °C, humedad %, precipitación mm)

Reglas de calidad:
  RC-01: Sin nulos en claves (código estación, fecha, hora, contaminante).
  RC-02: Concentración >= 0 (valor físico imposible si es negativo).
  RC-03: Sin duplicados en (estación, fecha, hora, contaminante).
  RC-04: Rangos físicos válidos: temperatura -10..45 °C, humedad 0..100 %,
         precipitación >= 0, hora 0..23.
  RC-05: Integridad referencial: la estación debe existir en Dim_Estacion.

Destino: en el laboratorio se apunta a SQL Server (ver 01_modelo_dimensional.sql).
Para la demostración del T2 se usa SQLite con el MISMO modelo lógico;
el esquema y las reglas no cambian.

Uso:
    python3 generar_datos_muestra.py   # 1) genera los CSV de muestra
    python3 etl_calidad_aire.py        # 2) ejecuta el ETL completo
"""
import csv
import os
import sqlite3
import sys
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_CONT = os.path.join(BASE_DIR, "datos_muestra", "contaminantes_muestra.csv")
CSV_MET = os.path.join(BASE_DIR, "datos_muestra", "meteorologia_muestra.csv")
DB_PATH = os.path.join(BASE_DIR, "dm_calidad_aire_demo.db")
EVIDENCIA_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "03_evidencias"))

# Dimensiones maestras (idénticas a 01_modelo_dimensional.sql)
ESTACIONES = {
    "ATE": ("Ate", "Ate", "Lima Este"),
    "SBJ": ("San Borja", "San Borja", "Lima Centro"),
    "CDM": ("Campo de Marte", "Jesús María", "Lima Centro"),
    "STA": ("Santa Anita", "Santa Anita", "Lima Este"),
    "VMT": ("Villa María del Triunfo", "Villa María del Triunfo", "Lima Sur"),
    "HCH": ("Huachipa", "Lurigancho", "Lima Este"),
    "SJL": ("San Juan de Lurigancho", "San Juan de Lurigancho", "Lima Este"),
    "SMP": ("San Martín de Porres", "San Martín de Porres", "Lima Norte"),
    "CRB": ("Carabayllo", "Carabayllo", "Lima Norte"),
    "PPD": ("Puente Piedra", "Puente Piedra", "Lima Norte"),
}
CONTAMINANTES = {
    "PM10": ("Material particulado menor a 10 micras", "Particulado", 100.0),
    "PM2.5": ("Material particulado menor a 2.5 micras", "Particulado", 50.0),
    "NO2": ("Dióxido de nitrógeno", "Gaseoso", 200.0),
}
# (contaminante, categoría, min, max)
CATEGORIAS = [
    ("PM10", "Buena", 0, 54), ("PM10", "Moderada", 54.01, 100),
    ("PM10", "Insalubre para grupos sensibles", 100.01, 254),
    ("PM10", "Insalubre", 254.01, None),
    ("PM2.5", "Buena", 0, 12), ("PM2.5", "Moderada", 12.01, 50),
    ("PM2.5", "Insalubre para grupos sensibles", 50.01, 125.4),
    ("PM2.5", "Insalubre", 125.41, None),
    ("NO2", "Buena", 0, 100), ("NO2", "Moderada", 100.01, 200),
    ("NO2", "Insalubre para grupos sensibles", 200.01, 400),
    ("NO2", "Insalubre", 400.01, None),
]

log_lineas = []


def log(msg):
    linea = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
    print(linea, flush=True)
    log_lineas.append(linea)


def leer_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def crear_esquema(con):
    cur = con.cursor()
    cur.executescript("""
    DROP TABLE IF EXISTS stg_contaminantes;
    DROP TABLE IF EXISTS stg_meteorologia;
    DROP TABLE IF EXISTS stg_rechazos;
    DROP TABLE IF EXISTS stg_bitacora;
    DROP TABLE IF EXISTS Fact_Medicion;
    DROP TABLE IF EXISTS Dim_Tiempo;
    DROP TABLE IF EXISTS Dim_Estacion;
    DROP TABLE IF EXISTS Dim_Contaminante;
    DROP TABLE IF EXISTS Dim_Categoria;
    DROP TABLE IF EXISTS Dim_Condicion;

    CREATE TABLE stg_contaminantes(
        id_carga INTEGER, codigo_estacion TEXT, fecha TEXT, hora INTEGER,
        contaminante TEXT, concentracion REAL, fila_origen INTEGER);
    CREATE TABLE stg_meteorologia(
        id_carga INTEGER, codigo_estacion TEXT, fecha TEXT, hora INTEGER,
        temperatura REAL, humedad REAL, precipitacion REAL, fila_origen INTEGER);
    CREATE TABLE stg_rechazos(
        id INTEGER PRIMARY KEY AUTOINCREMENT, id_carga INTEGER,
        tabla_origen TEXT, fila_origen INTEGER, regla TEXT,
        descripcion TEXT, valor TEXT);
    CREATE TABLE stg_bitacora(
        id_carga INTEGER PRIMARY KEY AUTOINCREMENT, fecha_carga TEXT,
        archivo TEXT, leidas INTEGER, rechazadas INTEGER,
        cargadas INTEGER, estado TEXT, observaciones TEXT);

    CREATE TABLE Dim_Tiempo(
        id_tiempo INTEGER PRIMARY KEY, fecha TEXT, hora INTEGER,
        dia INTEGER, mes INTEGER, anio INTEGER, dia_semana INTEGER,
        es_fin_semana INTEGER, turno TEXT);
    CREATE TABLE Dim_Estacion(
        id_estacion INTEGER PRIMARY KEY AUTOINCREMENT, codigo TEXT UNIQUE,
        nombre TEXT, distrito TEXT, zona TEXT);
    CREATE TABLE Dim_Contaminante(
        id_contaminante INTEGER PRIMARY KEY AUTOINCREMENT, codigo TEXT UNIQUE,
        nombre TEXT, tipo TEXT, eca REAL);
    CREATE TABLE Dim_Categoria(
        id_categoria INTEGER PRIMARY KEY AUTOINCREMENT,
        contaminante TEXT, categoria TEXT, rango_min REAL, rango_max REAL);
    CREATE TABLE Dim_Condicion(
        id_condicion INTEGER PRIMARY KEY AUTOINCREMENT,
        rango_temp TEXT, rango_hum TEXT, lluvia TEXT);
    CREATE TABLE Fact_Medicion(
        id_tiempo INTEGER, id_estacion INTEGER, id_contaminante INTEGER,
        id_categoria INTEGER, id_condicion INTEGER,
        concentracion REAL, temperatura REAL, humedad REAL, precipitacion REAL,
        id_carga INTEGER,
        PRIMARY KEY (id_tiempo, id_estacion, id_contaminante),
        FOREIGN KEY (id_tiempo) REFERENCES Dim_Tiempo(id_tiempo),
        FOREIGN KEY (id_estacion) REFERENCES Dim_Estacion(id_estacion),
        FOREIGN KEY (id_contaminante) REFERENCES Dim_Contaminante(id_contaminante));
    """)
    # Maestros
    for cod, (nom, dist, zona) in ESTACIONES.items():
        cur.execute("INSERT INTO Dim_Estacion(codigo,nombre,distrito,zona) VALUES(?,?,?,?)",
                    (cod, nom, dist, zona))
    for cod, (nom, tipo, eca) in CONTAMINANTES.items():
        cur.execute("INSERT INTO Dim_Contaminante(codigo,nombre,tipo,eca) VALUES(?,?,?,?)",
                    (cod, nom, tipo, eca))
    for cont, cat, rmin, rmax in CATEGORIAS:
        cur.execute("INSERT INTO Dim_Categoria(contaminante,categoria,rango_min,rango_max)"
                    " VALUES(?,?,?,?)", (cont, cat, rmin, rmax))
    condiciones = [
        ("Frío (<18°C)", "Alta (>80%)", "Sin lluvia"),
        ("Frío (<18°C)", "Media (60-80%)", "Sin lluvia"),
        ("Templado (18-24°C)", "Media (60-80%)", "Sin lluvia"),
        ("Templado (18-24°C)", "Alta (>80%)", "Sin lluvia"),
        ("Cálido (>24°C)", "Baja (<60%)", "Sin lluvia"),
        ("Cálido (>24°C)", "Media (60-80%)", "Sin lluvia"),
        ("Templado (18-24°C)", "Alta (>80%)", "Lluvia ligera"),
        ("Frío (<18°C)", "Alta (>80%)", "Lluvia"),
        ("No registrado", "No registrado", "No registrado"),
    ]
    for c in condiciones:
        cur.execute("INSERT INTO Dim_Condicion(rango_temp,rango_hum,lluvia) VALUES(?,?,?)", c)
    con.commit()


def rechazar(con, id_carga, tabla, fila, regla, desc, valor):
    con.execute("INSERT INTO stg_rechazos(id_carga,tabla_origen,fila_origen,regla,descripcion,valor)"
                " VALUES(?,?,?,?,?,?)",
                (id_carga, tabla, fila, regla, desc, str(valor)[:100]))


def a_float(v):
    try:
        return float(str(v).strip().replace(",", "."))
    except (ValueError, AttributeError):
        return None


def a_int(v):
    try:
        return int(str(v).strip())
    except (ValueError, AttributeError):
        return None


def validar_contaminantes(con, id_carga, filas):
    """Aplica RC-01, RC-02, RC-03, RC-05. Devuelve filas válidas."""
    validas, vistos = [], set()
    for i, r in enumerate(filas, start=2):  # fila 1 = cabecera
        cod = (r.get("codigo_estacion") or "").strip().upper()
        fec = (r.get("fecha") or "").strip()
        hor = a_int(r.get("hora"))
        cont = (r.get("contaminante") or "").strip()
        conc = a_float(r.get("concentracion"))
        # RC-01: claves sin nulos
        if not cod or not fec or hor is None or not cont or conc is None:
            rechazar(con, id_carga, "Contaminantes", i, "RC-01",
                     "Nulo en clave (estación/fecha/hora/contaminante/concentración)", r)
            continue
        # RC-02: concentración no negativa
        if conc < 0:
            rechazar(con, id_carga, "Contaminantes", i, "RC-02",
                     "Concentración negativa (físicamente imposible)", conc)
            continue
        # RC-04: hora válida
        if not (0 <= hor <= 23):
            rechazar(con, id_carga, "Contaminantes", i, "RC-04",
                     "Hora fuera de rango 0-23", hor)
            continue
        # RC-05: estación existe
        if cod not in ESTACIONES:
            rechazar(con, id_carga, "Contaminantes", i, "RC-05",
                     "Código de estación no existe en Dim_Estacion", cod)
            continue
        if cont not in CONTAMINANTES:
            rechazar(con, id_carga, "Contaminantes", i, "RC-05",
                     "Contaminante no reconocido", cont)
            continue
        # RC-03: duplicados
        clave = (cod, fec, hor, cont)
        if clave in vistos:
            rechazar(con, id_carga, "Contaminantes", i, "RC-03",
                     "Duplicado en (estación, fecha, hora, contaminante)", clave)
            continue
        vistos.add(clave)
        validas.append((cod, fec, hor, cont, conc, i))
    return validas


def validar_meteorologia(con, id_carga, filas):
    validas, vistos = [], set()
    for i, r in enumerate(filas, start=2):
        cod = (r.get("codigo_estacion") or "").strip().upper()
        fec = (r.get("fecha") or "").strip()
        hor = a_int(r.get("hora"))
        temp = a_float(r.get("temperatura"))
        hum = a_float(r.get("humedad_relativa"))
        prec = a_float(r.get("precipitacion"))
        if not cod or not fec or hor is None:
            rechazar(con, id_carga, "Meteorologia", i, "RC-01",
                     "Nulo en clave (estación/fecha/hora)", r)
            continue
        if not (0 <= hor <= 23):
            rechazar(con, id_carga, "Meteorologia", i, "RC-04",
                     "Hora fuera de rango 0-23", hor)
            continue
        if temp is not None and not (-10 <= temp <= 45):
            rechazar(con, id_carga, "Meteorologia", i, "RC-04",
                     "Temperatura fuera de rango físico (-10..45 °C)", temp)
            continue
        if hum is not None and not (0 <= hum <= 100):
            rechazar(con, id_carga, "Meteorologia", i, "RC-04",
                     "Humedad relativa fuera de rango (0..100 %)", hum)
            continue
        if prec is not None and prec < 0:
            rechazar(con, id_carga, "Meteorologia", i, "RC-04",
                     "Precipitación negativa", prec)
            continue
        if cod not in ESTACIONES:
            rechazar(con, id_carga, "Meteorologia", i, "RC-05",
                     "Código de estación no existe en Dim_Estacion", cod)
            continue
        clave = (cod, fec, hor)
        if clave in vistos:
            rechazar(con, id_carga, "Meteorologia", i, "RC-03",
                     "Duplicado en (estación, fecha, hora)", clave)
            continue
        vistos.add(clave)
        validas.append((cod, fec, hor, temp, hum, prec if prec is not None else 0.0))
    return validas


def turno(h):
    if 0 <= h <= 5:
        return "Madrugada"
    if 6 <= h <= 11:
        return "Mañana"
    if 12 <= h <= 17:
        return "Tarde"
    return "Noche"


def id_tiempo(fecha, hora):
    return int(fecha.replace("-", "") + f"{hora:02d}")


def categoria_para(con, contaminante, conc):
    cur = con.execute("SELECT id_categoria FROM Dim_Categoria WHERE contaminante=? "
                      "AND ? >= rango_min AND (rango_max IS NULL OR ? <= rango_max)",
                      (contaminante, conc, conc))
    row = cur.fetchone()
    return row[0] if row else None


def condicion_para(con, temp, hum, prec):
    if temp is None or hum is None:
        rt, rh, ll = "No registrado", "No registrado", "No registrado"
    else:
        rt = "Frío (<18°C)" if temp < 18 else ("Templado (18-24°C)" if temp <= 24 else "Cálido (>24°C)")
        rh = "Baja (<60%)" if hum < 60 else ("Media (60-80%)" if hum <= 80 else "Alta (>80%)")
        ll = "Sin lluvia" if (prec or 0) == 0 else ("Lluvia ligera" if prec < 2.5 else "Lluvia")
    cur = con.execute("SELECT id_condicion FROM Dim_Condicion WHERE rango_temp=? AND rango_hum=? AND lluvia=?",
                      (rt, rh, ll))
    row = cur.fetchone()
    return row[0] if row else 9


def main():
    if not os.path.exists(CSV_CONT) or not os.path.exists(CSV_MET):
        print("ERROR: faltan los CSV. Ejecuta primero: python3 generar_datos_muestra.py")
        sys.exit(1)
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    con = sqlite3.connect(DB_PATH)
    crear_esquema(con)

    # ---------- EXTRACCIÓN ----------
    log("== EXTRACCIÓN ==")
    filas_c = leer_csv(CSV_CONT)
    filas_m = leer_csv(CSV_MET)
    log(f"F1 contaminantes: {len(filas_c)} filas leídas de {os.path.basename(CSV_CONT)}")
    log(f"F2 meteorología : {len(filas_m)} filas leídas de {os.path.basename(CSV_MET)}")
    id_carga = con.execute(
        "INSERT INTO stg_bitacora(fecha_carga,archivo,leidas,estado) VALUES(?,?,?,?)",
        (datetime.now().isoformat(timespec="seconds"),
         "contaminantes_muestra.csv + meteorologia_muestra.csv",
         len(filas_c) + len(filas_m), "EN_PROCESO")).lastrowid

    # ---------- STAGING (carga cruda) ----------
    for i, r in enumerate(filas_c, start=2):
        con.execute("INSERT INTO stg_contaminantes VALUES(?,?,?,?,?,?,?)",
                    (id_carga, r.get("codigo_estacion"), r.get("fecha"), r.get("hora"),
                     r.get("contaminante"), r.get("concentracion"), i))
    for i, r in enumerate(filas_m, start=2):
        con.execute("INSERT INTO stg_meteorologia VALUES(?,?,?,?,?,?,?,?)",
                    (id_carga, r.get("codigo_estacion"), r.get("fecha"), r.get("hora"),
                     r.get("temperatura"), r.get("humedad_relativa"),
                     r.get("precipitacion"), i))
    con.commit()
    log("Staging cargado: stg_contaminantes + stg_meteorologia")

    # ---------- VALIDACIÓN ----------
    log("== VALIDACIÓN (RC-01..RC-05) ==")
    valid_c = validar_contaminantes(con, id_carga, filas_c)
    valid_m = validar_meteorologia(con, id_carga, filas_m)
    con.commit()
    n_rech = con.execute("SELECT COUNT(*) FROM stg_rechazos WHERE id_carga=?",
                         (id_carga,)).fetchone()[0]
    log(f"Válidas: {len(valid_c)} mediciones de contaminantes, {len(valid_m)} registros meteo")
    log(f"Rechazadas: {n_rech} filas (detalle en stg_rechazos)")
    for regla, n in con.execute(
            "SELECT regla, COUNT(*) FROM stg_rechazos WHERE id_carga=? GROUP BY regla ORDER BY regla",
            (id_carga,)):
        log(f"  {regla}: {n} filas")

    # ---------- TRANSFORMACIÓN + CARGA ----------
    log("== TRANSFORMACIÓN Y CARGA ==")
    # Dim_Tiempo: poblar horas distintas presentes
    horas = {(c[1], c[2]) for c in valid_c} | {(m[1], m[2]) for m in valid_m}
    DIAS_ES = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
    MESES_ES = ["", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
                "Agosto", "Setiembre", "Octubre", "Noviembre", "Diciembre"]
    for fec, hor in sorted(horas):
        dt = datetime.strptime(fec, "%Y-%m-%d")
        con.execute("INSERT OR IGNORE INTO Dim_Tiempo VALUES(?,?,?,?,?,?,?,?,?)",
                    (id_tiempo(fec, hor), fec, hor, dt.day, dt.month, dt.year,
                     dt.isoweekday(), 1 if dt.isoweekday() >= 6 else 0, turno(hor)))
    # Mapas de SK
    map_est = {r[0]: r[1] for r in
               con.execute("SELECT codigo, id_estacion FROM Dim_Estacion")}
    map_cont = {r[0]: r[1] for r in
                con.execute("SELECT codigo, id_contaminante FROM Dim_Contaminante")}
    # Meteo indexada por (estación, fecha, hora)
    meteo = {(m[0], m[1], m[2]): (m[3], m[4], m[5]) for m in valid_m}
    n_hechos = 0
    for cod, fec, hor, cont, conc, _fila in valid_c:
        t, h, p = meteo.get((cod, fec, hor), (None, None, None))
        idt = id_tiempo(fec, hor)
        cat = categoria_para(con, cont, conc)
        cond = condicion_para(con, t, h, p)
        try:
            con.execute("INSERT INTO Fact_Medicion VALUES(?,?,?,?,?,?,?,?,?,?)",
                        (idt, map_est[cod], map_cont[cont], cat, cond,
                         conc, t, h, p if p is not None else 0.0,
                         id_carga))
            n_hechos += 1
        except sqlite3.IntegrityError:
            rechazar(con, id_carga, "Fact_Medicion", 0, "RC-03",
                     "Duplicado en PK del hecho (id_tiempo, id_estacion, id_contaminante)",
                     (idt, cod, cont))
    con.commit()

    # ---------- BITÁCORA ----------
    estado = "OK" if n_rech == 0 else "OK_CON_RECHAZOS"
    con.execute("UPDATE stg_bitacora SET rechazadas=?, cargadas=?, estado=?, "
                "observaciones=? WHERE id_carga=?",
                (n_rech, n_hechos, estado,
                 f"Hechos cargados: {n_hechos}. Dim_Tiempo: {len(horas)} horas.",
                 id_carga))
    con.commit()

    # ---------- REPORTE FINAL (evidencia) ----------
    log("== RESUMEN DE CARGA ==")
    for tabla in ["Dim_Tiempo", "Dim_Estacion", "Dim_Contaminante",
                  "Dim_Categoria", "Dim_Condicion", "Fact_Medicion"]:
        n = con.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
        log(f"  {tabla}: {n} filas")
    # Trazabilidad de ejemplo: top estaciones con más mediciones "Insalubre GS"
    log("== TRAZABILIDAD (ejemplo) ==")
    for r in con.execute("""
        SELECT e.codigo, c.categoria, COUNT(*) FROM Fact_Medicion f
        JOIN Dim_Estacion e ON e.id_estacion=f.id_estacion
        JOIN Dim_Categoria c ON c.id_categoria=f.id_categoria
        WHERE c.categoria LIKE 'Insalubre%'
        GROUP BY e.codigo, c.categoria ORDER BY 3 DESC LIMIT 5"""):
        log(f"  Estación {r[0]} | {r[1]} | {r[2]} horas")
    con.close()
    log(f"BD demo: {DB_PATH}")

    # Guardar evidencia
    os.makedirs(EVIDENCIA_DIR, exist_ok=True)
    with open(os.path.join(EVIDENCIA_DIR, "evidencia_ejecucion_etl.log"),
              "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lineas) + "\n")
    log("Evidencia guardada en 03_evidencias/evidencia_ejecucion_etl.log")


if __name__ == "__main__":
    main()
