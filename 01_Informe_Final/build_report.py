#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera el Informe Final — Evaluación Final Semana 16, Grupo 4, Caso 8."""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
CHARTS = os.path.join(ROOT, "03_KPI_Dashboard", "charts")
OUT = os.path.join(BASE, "Informe_Final_Grupo4_Calidad_Aire.docx")

AZUL = RGBColor(0x0B, 0x3D, 0x66)
doc = Document()

# --- estilos base ---
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(11)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.15
for sec in doc.sections:
    sec.top_margin = Cm(2.5); sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(2.5); sec.right_margin = Cm(2.5)
for name, size, color in [("Heading 1", 15, AZUL), ("Heading 2", 13, AZUL),
                          ("Heading 3", 11.5, AZUL)]:
    s = doc.styles[name]
    s.font.name = "Calibri"; s.font.size = Pt(size); s.font.color.rgb = color
    s.font.bold = True
    s.paragraph_format.space_before = Pt(14); s.paragraph_format.space_after = Pt(6)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def p(text, bold=False, italic=False, align=None, size=None):
    par = doc.add_paragraph()
    r = par.add_run(text)
    r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if align: par.alignment = align
    return par


def h1(t): return doc.add_heading(t, level=1)
def h2(t): return doc.add_heading(t, level=2)
def h3(t): return doc.add_heading(t, level=3)


def body(text):
    return doc.add_paragraph(text)


def bullet(text):
    return doc.add_paragraph(text, style="List Bullet")


def numbered(text):
    return doc.add_paragraph(text, style="List Number")


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        r = hdr[i].paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(10)
        shade(hdr[i], "0B3D66")
        for run in hdr[i].paragraphs[0].runs:
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(10)
    return t


def caption(text):
    par = doc.add_paragraph()
    r = par.add_run(text); r.italic = True; r.font.size = Pt(9)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return par


def chart(fname, cap):
    doc.add_picture(os.path.join(CHARTS, fname), width=Cm(15))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption(cap)


def note(text):
    par = doc.add_paragraph()
    r = par.add_run("Nota: " + text); r.italic = True; r.font.size = Pt(10)
    return par

# ================= PORTADA =================
p("UNIVERSIDAD PRIVADA DEL NORTE", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14)
p("Facultad de Ingeniería · Ingeniería de Sistemas Computacionales", align=WD_ALIGN_PARAGRAPH.CENTER)
p("Base de Datos Avanzadas y Big Data — 2026-2", align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
p("EVALUACIÓN FINAL — SEMANA 16", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=18)
p("Calidad del aire en Lima Metropolitana", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=16)
p("Versión completa del proyecto: Data Warehouse, ETL validado, KPI, dashboard y extensión Apache Spark",
  align=WD_ALIGN_PARAGRAPH.CENTER, size=11)
doc.add_paragraph()
p("Grupo 4 — Caso 8", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=13)
table(["Integrante", "Rol en la versión final"], [
    ["Ángel Sebastián Anccori Quincho", "Modelo dimensional y diccionario de datos"],
    ["Justin Valentino Blas Condor", "ETL, validación y trazabilidad"],
    ["Misael Duval Melgar Galvez", "Data Warehouse / Data Mart y arquitectura"],
    ["Gabriel Omar Pacheco Toribio", "KPI, dashboard y escenarios de análisis"],
    ["Fran Francis Elías Vera Campos", "Extensión Apache Spark y Spark-SQL"],
])
doc.add_paragraph()
p("Docente: Dr. Eric Gustavo Coronel Castillo", align=WD_ALIGN_PARAGRAPH.CENTER)
p("Lima, Perú — 2026", align=WD_ALIGN_PARAGRAPH.CENTER)
p("Versión final — Semana 16. Este informe consolida y corrige el T2 (expuesto el 25/10/2026, "
  "nota 17/20) y completa lo que entonces quedó pendiente: indicadores/KPI, dashboard y Spark. "
  "Todos los números provienen de la BD demo del T2 y fueron verificados por conteo directo; "
  "las salidas de Spark son reales (PySpark 4.3.0, 26/11/2026).",
  italic=True, size=10)
doc.add_page_break()

# ================= ÍNDICE =================
h1("Índice")
for item in [
    "Resumen ejecutivo", "1. Introducción y alcance de la versión final",
    "2. Problema, objetivos y preguntas analíticas",
    "3. Fuentes de datos y diagnóstico de calidad",
    "4. Arquitectura final de la solución",
    "5. Data Warehouse / Data Mart implementado y documentado",
    "6. Modelo dimensional final y diccionario de datos",
    "7. Proceso ETL: flujo reproducible y validado",
    "8. Indicadores / KPI y escenarios de análisis",
    "9. Dashboard final y evidencia de uso",
    "10. Extensión con Apache Spark",
    "11. Hallazgos sustentados en evidencia (3–5)",
    "12. Resultados, limitaciones, conclusiones y recomendaciones",
    "13. Metadatos, seguridad, privacidad y controles",
    "14. Registro resumido de cambios desde el T2",
    "15. Referencias, fuentes de datos y anexos técnicos",
]:
    doc.add_paragraph(item, style="List Bullet")

# ================= RESUMEN =================
h1("Resumen ejecutivo")
body("El presente informe documenta la versión completa del proyecto del Grupo 4 (Caso 8): "
     "un Data Warehouse para analizar la calidad del aire en Lima Metropolitana a partir de "
     "los datos del SENAMHI. El proyecto se construyó en dos hitos. En el T2 (Semana 10, "
     "expuesto el 25/10/2026, nota 17/20) se validaron el problema, las fuentes, el modelo "
     "dimensional y el ETL. En esta Evaluación Final (Semana 16) se consolidan y corrigen "
     "esos componentes y se completan los que quedaron pendientes: los indicadores/KPI, el "
     "dashboard y la extensión con Apache Spark.")
body("La base analítica es la misma del T2: 6 520 filas leídas (4 825 de contaminantes y "
     "1 695 de meteorología), 4 791 mediciones válidas cargadas en la tabla de hechos y "
     "49 filas rechazadas (0,75 %) por las reglas de calidad RC-01 a RC-05. El periodo "
     "analizado es una semana: del 01 al 07 de julio de 2024, en las 10 estaciones de la "
     "red REMCA de Lima Metropolitana.")
body("Los resultados principales, calculados por tres vías independientes que coinciden "
     "exactamente (ETL del T2, consultas SQL sobre la BD demo y Apache Spark), son: el "
     "8,45 % de las 4 791 horas supera el Estándar de Calidad Ambiental (ECA); el "
     "contaminante crítico es el PM10, con 16,22 % de sus horas sobre el ECA (259 de "
     "1 597); el PM2.5 registra 9,18 % (146 de 1 590) y el NO2, 0 % (máximo 125,26 µg/m³ "
     "frente a un ECA de 200). Las estaciones más afectadas son Ate (ATE) y San Juan de "
     "Lurigancho (SJL), con 57 horas cada una en la categoría “Insalubre para grupos "
     "sensibles”. El patrón es diurno: la mañana concentra 211 horas sobre el ECA y la "
     "noche 189, frente a 5 en la tarde y 0 en la madrugada.")
note("Alcance y honestidad de los datos: los CSV utilizados son de muestra con la "
     "estructura real del SENAMHI. El CSV real de contaminantes existe (65,33 MB, "
     "datosabiertos.gob.pe) y el ETL ya tiene el adaptador para usarlo; la parte "
     "meteorológica es de muestra porque el portal del SENAMHI no ofrece descargas "
     "para las 10 estaciones REMCA (verificado el 18/10/2026). Por tanto, los "
     "resultados describen la semana de muestra 01–07/07/2024 y no deben leerse como "
     "mediciones oficiales en tiempo real ni como representativos de todo Lima ni "
     "de todo el año. Cada número de este informe indica dónde fue verificado "
     "(ver VERIFICACION_FINAL.md).")

# ================= 1 =================
h1("1. Introducción y alcance de la versión final")
h2("1.1. Qué cubre este informe")
body("Este informe corresponde al contenido mínimo de la Evaluación Final (Semana 16, "
     "sección 9.1 de la guía del proyecto): (1) versión corregida y consolidada de los "
     "componentes del T2; (2) arquitectura final; (3) Data Warehouse/Data Mart "
     "implementado y documentado; (4) ETL reproducible y validado; (5) modelo "
     "dimensional final y diccionario de datos; (6) indicadores/KPI y escenarios de "
     "análisis; (7) dashboard final con evidencia de uso; (8) metadatos, seguridad y "
     "privacidad; (9) extensión con Apache Spark; (10) hallazgos; (11) resultados, "
     "limitaciones, conclusiones y recomendaciones; (12) registro de cambios desde el "
     "T2; (13) referencias y anexos para reproducir la solución.")
body("La demostración y sustentación (sección 9.2 de la guía) se realizan sobre la "
     "solución implementada, no solo sobre diapositivas: ETL, Data Warehouse, Spark y "
     "dashboard. El guion de la demostración, con el reparto entre los 5 integrantes "
     "y las consultas exactas que se ejecutan en vivo, se entrega en el documento "
     "Guion_Demo_Final.docx y en la presentación PPT_Final_Grupo4.pptx.")
h2("1.2. Correcciones consolidadas del T2")
body("Desde el T2 se corrigieron tres inconsistencias documentadas en la verificación "
     "del 25/10/2026 (ver sección 14): (a) el resumen del Notebook 01 decía 288 "
     "mediciones, cuando el total verificado es 4 791; (b) el Notebook 02 mostraba "
     "4 791/34 porque solo aplicaba RC-01, RC-02, RC-03 y RC-05 sobre F1, mientras "
     "que el total del proyecto es 49 rechazos (34 en F1 y 15 en F2, estas últimas "
     "por RC-01 y RC-04); (c) el Notebook 02 fijaba id_categoria = 2, "
     "id_condicion = 2, 16,5 °C y 78 % en la carga, mientras que el cruce real se "
     "hace en etl_calidad_aire.py mediante categoria_para() y condicion_para(). "
     "En esta versión final los números correctos son los del ETL completo y de la "
     "BD demo, y las tres inconsistencias quedan explicadas en la sección 14.")

# ================= 2 =================
h1("2. Problema, objetivos y preguntas analíticas")
h2("2.1. Problema")
body("Lima Metropolitana registra con frecuencia concentraciones de material "
     "particulado por encima de los Estándares de Calidad Ambiental (ECA) del Perú "
     "(D.S. 003-2017-MINAM), con efectos sobre la salud de la población, en especial "
     "de los grupos sensibles (niños, adultos mayores y personas con enfermedades "
     "respiratorias). Sin embargo, los datos del SENAMHI se publican como archivos "
     "planos, sin una estructura analítica que permita responder con rapidez "
     "preguntas como qué estaciones, qué contaminantes y en qué horarios se superan "
     "los ECA. El proyecto construye esa estructura: un Data Warehouse dimensional "
     "con un ETL validado, indicadores y un dashboard.")
h2("2.2. Objetivos")
bullet("Objetivo general: implementar un Data Warehouse y una extensión analítica con "
       "Apache Spark que permitan analizar la calidad del aire de Lima Metropolitana "
       "y responder las preguntas analíticas del proyecto con datos verificables.")
bullet("OE1: Consolidar y corregir el modelo dimensional y el ETL del T2.")
bullet("OE2: Definir y calcular indicadores/KPI comparables contra los ECA.")
bullet("OE3: Construir un dashboard que responda las preguntas analíticas con evidencia de uso.")
bullet("OE4: Extender el análisis con Apache Spark (DataFrames y Spark-SQL) y validar "
       "los resultados por cruce con el ETL.")
bullet("OE5: Documentar metadatos, seguridad, limitaciones y la reproducibilidad completa.")
h2("2.3. Preguntas analíticas")
for q in [
    "PA1. ¿Qué contaminantes superan con mayor frecuencia su ECA?",
    "PA2. ¿Qué estaciones presentan más horas en categoría “Insalubre para grupos sensibles”?",
    "PA3. ¿En qué turnos y días se concentran las superaciones del ECA?",
    "PA4. ¿Cuál es el contexto meteorológico (temperatura, humedad, precipitación) de las estaciones?",
    "PA5. ¿Qué proporción de las mediciones es válida y qué se rechazó, y por qué?",
]:
    numbered(q)
body("Las respuestas, con sus valores, están en las secciones 8, 9 y 10, y resumidas "
     "en la sección 11.")

# ================= 3 =================
h1("3. Fuentes de datos y diagnóstico de calidad")
h2("3.1. Fuente 1: contaminantes del aire (SENAMHI)")
body("Dataset “Monitoreo de los contaminantes del aire en Lima Metropolitana” "
     "(SENAMHI, Plataforma Nacional de Datos Abiertos, datosabiertos.gob.pe). "
     "CSV real disponible, de 65,33 MB, actualizado mensualmente (última modificación "
     "del dataset 2025-09-08; recurso con timestamp de julio de 2024). Estructura: "
     "datos de la estación (nombre, latitud, longitud, altitud, departamento, "
     "provincia, distrito, ubigeo) + fecha, hora, PM10, PM2.5 y NO2 (una fila = "
     "estación + fecha + hora). El CSV real viene en formato ancho (PM10/PM2.5/NO2 "
     "como columnas); el ETL espera formato largo, por lo que el script "
     "adaptar_csv_real.py hace la conversión. Fue probado el 18/10/2026 contra el "
     "CSV real descargado (0 fechas/horas ilegibles; estaciones mapeadas "
     "correctamente). La demo de esta versión final usa los CSV de muestra con la "
     "misma estructura (ver sección 3.3).")
h2("3.2. Fuente 2: meteorología (SENAMHI)")
body("Portal “Descarga de datos Meteorológicos” del SENAMHI "
     "(senamhi.gob.pe/site/descarga-datos/, servicio público sin registro), revisado "
     "el 18/10/2026. El portal lista unas 48 estaciones del departamento de Lima, "
     "pero no incluye las estaciones de monitoreo de calidad del aire de Lima "
     "Metropolitana (Campo de Marte, San Martín de Porres, Santa Anita, entre "
     "otras). Es decir, no existe descarga meteorológica oficial asociada a las 10 "
     "estaciones REMCA del proyecto. Decisión del equipo, documentada desde el T2: "
     "la parte meteorológica de la demo usa datos de muestra generados con la misma "
     "estructura (codigo_estacion, fecha, hora, temperatura, humedad_relativa, "
     "precipitacion). No se forzaron datos diarios de otra estación, porque romperían "
     "la granularidad horaria del modelo.")
h2("3.3. Datos utilizados en esta versión final")
table(["Archivo", "Filas leídas", "Válidas", "Rechazadas"], [
    ["F1 contaminantes_muestra.csv", "4 825", "4 791", "34"],
    ["F2 meteorologia_muestra.csv", "1 695", "1 680", "15"],
    ["Total", "6 520", "6 471", "49 (0,75 %)"],
])
caption("Tabla 1. Volúmenes de carga. Verificado en la BD demo (stg_bitacora, id_carga 1) "
        "y en el log de ejecución del ETL.")
body("Periodo cubierto: 01 al 07 de julio de 2024 (7 días × 24 horas = 168 horas, "
     "Dim_Tiempo = 168). Estaciones: 10 (REMCA). Contaminantes: 3 (PM10, PM2.5, NO2).")
h2("3.4. Diagnóstico de calidad (reglas RC-01 a RC-05)")
table(["Regla", "Definición", "F1", "F2", "Total"], [
    ["RC-01", "Sin nulos en claves (estación, fecha, hora, contaminante/concentración)", "7", "5", "12"],
    ["RC-02", "Concentración ≥ 0 (valor negativo imposible)", "9", "—", "9"],
    ["RC-03", "Sin duplicados en (estación, fecha, hora, contaminante)", "13", "—", "13"],
    ["RC-04", "Rangos físicos: temp. −10..45 °C, humedad 0..100 %, precipitación ≥ 0, hora 0..23", "—", "10", "10"],
    ["RC-05", "Integridad referencial: la estación/contaminante existe en la dimensión", "5", "—", "5"],
    ["Total", "", "34", "15", "49"],
])
caption("Tabla 2. Rechazos por regla (stg_rechazos, BD demo). El 99,25 % de las filas "
        "leídas es válido.")
note("Discrepancia explicada: el Notebook 02 del T2 muestra 4 791/34 porque su código "
     "aplica solo RC-01, RC-02, RC-03 y RC-05 sobre F1 (7 + 9 + 13 + 5 = 34) y no "
     "incluye RC-04. Los 15 rechazos restantes son de F2 (RC-01: 5 y RC-04: 10). "
     "34 + 15 = 49. El total de válidos no cambia.")

# ================= 4 =================
h1("4. Arquitectura final de la solución")
body("La arquitectura sigue el flujo fuentes → staging → validación → Data Warehouse "
     "→ consumo analítico (KPI, dashboard y Spark). Se mantiene la decisión del T2: "
     "en el laboratorio el destino es SQL Server; la demostración usa SQLite con el "
     "mismo modelo lógico, para que la demo corra sin depender del servidor del "
     "laboratorio.")
table(["Capa", "Componente", "Tecnología / archivo"], [
    ["Fuentes", "F1 contaminantes (SENAMHI, estructura real)", "CSV (muestra) / CSV real 65 MB con adaptar_csv_real.py"],
    ["Fuentes", "F2 meteorología (SENAMHI)", "CSV de muestra (misma estructura)"],
    ["Extracción / staging", "Carga cruda + bitácora", "etl_calidad_aire.py → stg_contaminantes, stg_meteorologia, stg_bitacora"],
    ["Validación", "Reglas RC-01 a RC-05", "etl_calidad_aire.py → stg_rechazos"],
    ["Almacenamiento", "Data Warehouse dimensional", "SQL Server (01_modelo_dimensional.sql); demo SQLite dm_calidad_aire_demo.db"],
    ["Análisis", "KPI", "compute_kpi.py → kpi_resultados.csv"],
    ["Análisis", "Dashboard", "dashboard.html (autocontenido)"],
    ["Análisis", "Extensión Spark", "03_Spark_Final.ipynb / spark_final.py (PySpark 4.3.0)"],
])
caption("Tabla 3. Arquitectura final por capas.")
body("Criterios de la arquitectura: (a) un solo grano de hecho "
     "(estación + hora + contaminante) en todas las capas; (b) la validación ocurre "
     "antes de la carga, nunca después; (c) toda fila rechazada queda registrada "
     "con su regla y su valor, para poder auditarla; (d) el mismo modelo lógico "
     "sirve en SQL Server y en SQLite, por lo que la demo es fiel al diseño; "
     "(e) Spark lee los mismos CSV de origen, no la BD, de modo que valida el "
     "análisis de forma independiente.")

# ================= 5 =================
h1("5. Data Warehouse / Data Mart implementado y documentado")
body("El Data Warehouse implementado es un Data Mart dimensional único (esquema "
     "estrella, enfoque Kimball) con 5 dimensiones y 1 tabla de hechos. Está "
     "implementado en dos motores con el mismo modelo lógico: el DDL de SQL Server "
     "(01_modelo_dimensional.sql, esquemas stg y dbo, con índices "
     "IX_Fact_Tiempo_Estacion e IX_Fact_Contaminante y la restricción "
     "CHECK concentracion >= 0) y la BD demo en SQLite (dm_calidad_aire_demo.db), "
     "que es la que se usa en la demostración y de la que salen todos los números "
     "de este informe.")
table(["Tabla (SQL Server / demo SQLite)", "Filas", "Contenido"], [
    ["Dim_Tiempo", "168", "7 días × 24 h (01–07/07/2024); turno: Madrugada, Mañana, Tarde, Noche"],
    ["Dim_Estacion", "10", "Estaciones REMCA (ATE, SBJ, CDM, STA, VMT, HCH, SJL, SMP, CRB, PPD)"],
    ["Dim_Contaminante", "3", "PM10 (ECA 100), PM2.5 (ECA 50), NO2 (ECA 200 µg/m³)"],
    ["Dim_Categoria_Calidad / Dim_Categoria", "12", "4 categorías × 3 contaminantes"],
    ["Dim_Condicion_Meteorologica / Dim_Condicion", "9", "8 bandas + “No registrado”"],
    ["Fact_Medicion_Calidad_Aire / Fact_Medicion", "4 791", "Grano: estación + hora + contaminante"],
    ["stg_bitacora (id_carga 1)", "1", "Leídas 6 520, rechazadas 49, cargadas 4 791, estado OK_CON_RECHAZOS"],
    ["stg_rechazos", "49", "Detalle de cada fila rechazada por regla"],
])
caption("Tabla 4. Contenido del Data Warehouse (conteo directo en la BD demo).")
body("La tabla de hechos guarda, además de la concentración, las medidas de "
     "contexto meteorológico (temperatura, humedad, precipitación) con el mismo "
     "grano estación-hora; se repiten por contaminante, como se documentó en el "
     "DDL, porque el cruce meteo se hace a nivel estación-hora. La trazabilidad "
     "se conserva con id_carga en cada hecho y en la bitácora.")

# ================= 6 =================
h1("6. Modelo dimensional final y diccionario de datos")
h2("6.1. Grano, medidas y relaciones")
body("Grano de la tabla de hechos: una fila por estación, hora y contaminante. "
     "Medida principal: concentracion (µg/m³, aditiva en promedios). Medidas de "
     "contexto: temperatura (°C), humedad_relativa (%), precipitacion (mm). "
     "Claves: PK (id_tiempo, id_estacion, id_contaminante); 5 claves foráneas a "
     "las dimensiones. Relaciones: cada hecho referencia una hora, una estación, "
     "un contaminante, una categoría y una condición meteorológica.")
body("Categorías de calidad (por contaminante, según los umbrales del T2): PM10 "
     "Buena 0–54, Moderada 54,01–100, Insalubre para grupos sensibles 100,01–254, "
     "Insalubre >254; PM2.5 Buena 0–12, Moderada 12,01–50, Insalubre para grupos "
     "sensibles 50,01–125,4, Insalubre >125,4; NO2 Buena 0–100, Moderada 100,01–200, "
     "Insalubre para grupos sensibles 200,01–400, Insalubre >400. Los ECA de "
     "referencia son los del D.S. 003-2017-MINAM: PM10 = 100 (24 h), PM2.5 = 50 "
     "(24 h), NO2 = 200 (1 h). En este informe, “sobre el ECA” significa "
     "concentración mayor que el ECA del contaminante en esa hora.")
h2("6.2. Diccionario de datos (resumido)")
table(["Tabla / columna", "Tipo (SQL Server)", "Descripción"], [
    ["Dim_Tiempo.id_tiempo (PK)", "INT", "Formato AAAAMMDDHH, ej. 2024070207"],
    ["Dim_Tiempo.fecha / hora", "DATE / TINYINT", "Fecha y hora (0–23)"],
    ["Dim_Tiempo.turno_dia", "VARCHAR(20)", "Madrugada (0–5), Mañana (6–11), Tarde (12–17), Noche (18–23)"],
    ["Dim_Estacion.codigo_estacion", "VARCHAR(10) UNIQUE", "ATE, SBJ, CDM, STA, VMT, HCH, SJL, SMP, CRB, PPD"],
    ["Dim_Estacion.nombre_estacion / distrito / zona", "VARCHAR", "Nombre, distrito y zona (Lima Norte/Centro/Este/Sur)"],
    ["Dim_Estacion.latitud / longitud", "DECIMAL(9,6) NULL", "Coordenadas (no cargadas en la demo)"],
    ["Dim_Contaminante.codigo / eca_referencia", "VARCHAR(10) / DECIMAL(10,2)", "PM10, PM2.5, NO2; ECA 100 / 50 / 200"],
    ["Dim_Categoria_Calidad.categoria / rango_min / rango_max", "VARCHAR(40) / DECIMAL", "Categoría y umbrales por contaminante (rango_max NULL = sin tope)"],
    ["Dim_Condicion_Meteorologica.*", "VARCHAR(30)", "Bandas de temperatura, humedad y lluvia"],
    ["Fact_Medicion_Calidad_Aire.* (5 FK)", "INT", "Claves a las 5 dimensiones"],
    ["Fact_Medicion_Calidad_Aire.concentracion", "DECIMAL(10,2)", "Medida principal, µg/m³, CHECK >= 0"],
    ["Fact_Medicion_Calidad_Aire.temperatura / humedad_relativa / precipitacion", "DECIMAL NULL", "Contexto meteo por estación-hora"],
    ["Fact_Medicion_Calidad_Aire.id_carga", "INT", "Trazabilidad a stg_bitacora"],
    ["stg_rechazos.regla / descripcion / valor", "VARCHAR / VARCHAR / VARCHAR", "Regla RC-01..RC-05, motivo y valor rechazado"],
])
caption("Tabla 5. Diccionario de datos resumido. El DDL completo está en "
        "01_modelo_dimensional.sql (copia en la carpeta T2/ del ZIP).")
body("Estaciones (código — nombre — distrito — zona): ATE — Ate — Ate — Lima Este; "
     "SBJ — San Borja — San Borja — Lima Centro; CDM — Campo de Marte — Jesús María — "
     "Lima Centro; STA — Santa Anita — Santa Anita — Lima Este; VMT — Villa María del "
     "Triunfo — Villa María del Triunfo — Lima Sur; HCH — Huachipa — Lurigancho — Lima "
     "Este; SJL — San Juan de Lurigancho — San Juan de Lurigancho — Lima Este; SMP — "
     "San Martín de Porres — San Martín de Porres — Lima Norte; CRB — Carabayllo — "
     "Carabayllo — Lima Norte; PPD — Puente Piedra — Puente Piedra — Lima Norte.")

# ================= 7 =================
h1("7. Proceso ETL: flujo reproducible y validado")
h2("7.1. Flujo")
for step in [
    "1. Extracción: lectura de F1 (4 825 filas) y F2 (1 695 filas) desde los CSV.",
    "2. Staging: carga cruda en stg_contaminantes y stg_meteorologia, y apertura de la bitácora (id_carga 1).",
    "3. Validación: RC-01 a RC-05; cada rechazo se registra en stg_rechazos con regla, descripción y valor.",
    "4. Transformación: cálculo de id_tiempo (AAAAMMDDHH), categoría por umbrales (categoria_para) y condición meteorológica por bandas (condicion_para), y cruce con la meteorología por (estación, fecha, hora).",
    "5. Carga: dimensiones maestras, Dim_Tiempo (168 horas) y 4 791 hechos en Fact_Medicion; actualización de la bitácora (estado OK_CON_RECHAZOS).",
    "6. Evidencia: log de ejecución en 03_evidencias/evidencia_ejecucion_etl.log.",
]:
    numbered(step)
body("El ETL está implementado en etl_calidad_aire.py (librería estándar de Python, "
     "sin dependencias) y se ejecuta con: python3 etl_calidad_aire.py (previa "
     "generación de los CSV con generar_datos_muestra.py, si se parte de cero). "
     "La ejecución regenera la BD demo y reescribe el log; los conteos deben "
     "reproducir los de la Tabla 1. En el laboratorio, el mismo flujo apunta a "
     "SQL Server cambiando solo la conexión (ver 01_modelo_dimensional.sql); el "
     "esquema y las reglas no cambian.")
h2("7.2. Evidencia de ejecución (log del ETL)")
body("Log verificado (03_evidencias/evidencia_ejecucion_etl.log): F1 4 825 filas, "
     "F2 1 695 filas; válidas 4 791 mediciones de contaminantes y 1 680 registros "
     "meteo; rechazadas 49 (RC-01: 12, RC-02: 9, RC-03: 13, RC-04: 10, RC-05: 5); "
     "Dim_Tiempo 168, Dim_Estacion 10, Dim_Contaminante 3, Dim_Categoria 12, "
     "Dim_Condicion 9, Fact_Medicion 4 791. Ejemplo de trazabilidad del log: "
     "ATE — Insalubre para grupos sensibles — 57 horas.")
body("Ejemplo de trazabilidad fila a fila (verificado en Fact_Medicion): San Martín "
     "de Porres (SMP), 02/07/2024 07:00, PM10 103,54 µg/m³ → “Insalubre para grupos "
     "sensibles” (103,54 > ECA 100).")

# ================= 8 =================
h1("8. Indicadores / KPI y escenarios de análisis")
body("Los KPI se calcularon con compute_kpi.py (consultas SQL sobre la BD demo) y "
     "se guardaron en kpi_resultados.csv (120 filas). Los mismos valores se "
     "obtuvieron de forma independiente con Apache Spark (sección 10); la "
     "coincidencia exacta es la validación cruzada de esta versión final.")
h2("8.1. KPI-1: porcentaje de horas sobre el ECA, por contaminante")
table(["Contaminante", "ECA (µg/m³)", "Horas", "Sobre ECA", "% sobre ECA", "Promedio", "Máximo"], [
    ["PM10", "100", "1 597", "259", "16,22 %", "71,12", "161,27"],
    ["PM2.5", "50", "1 590", "146", "9,18 %", "30,97", "76,28"],
    ["NO2", "200", "1 604", "0", "0,00 %", "49,92", "125,26"],
    ["Total", "—", "4 791", "405", "8,45 %", "—", "—"],
])
caption("Tabla 6. KPI-1. El total de horas sobre el ECA (405) coincide con el total "
        "de horas “Insalubre para grupos sensibles”, porque ninguna hora llega a la "
        "categoría “Insalubre”.")
chart("01_pct_sobre_eca_contaminante.png",
      "Figura 1. Porcentaje de horas sobre el ECA por contaminante.")
h2("8.2. KPI-2 y KPI-3: estaciones más afectadas")
table(["Estación", "Horas totales", "Horas sobre ECA", "% sobre ECA", "Horas “Insalubre GS”"], [
    ["SJL — San Juan de Lurigancho", "472", "57", "12,08 %", "57"],
    ["ATE — Ate", "485", "57", "11,75 %", "57"],
    ["CDM — Campo de Marte", "467", "47", "10,06 %", "47"],
    ["CRB — Carabayllo", "480", "42", "8,75 %", "42"],
    ["SMP — San Martín de Porres", "483", "40", "8,28 %", "40"],
    ["PPD — Puente Piedra", "478", "38", "7,95 %", "38"],
    ["HCH — Huachipa", "485", "36", "7,42 %", "36"],
    ["SBJ — San Borja", "488", "36", "7,38 %", "36"],
    ["VMT — Villa María del Triunfo", "473", "27", "5,71 %", "27"],
    ["STA — Santa Anita", "480", "25", "5,21 %", "25"],
])
caption("Tabla 7. KPI-2/KPI-3. El % sobre el ECA por estación es igual a sus horas "
        "“Insalubre para grupos sensibles” porque, en esta semana, superar el ECA "
        "equivale a esa categoría (no hay horas “Insalubre”).")
chart("02_horas_insalubre_estacion.png",
      "Figura 2. Horas “Insalubre para grupos sensibles” por estación.")
h2("8.3. KPI-4: distribución por categoría")
table(["Contaminante", "Buena", "Moderada", "Insalubre para grupos sensibles", "Insalubre"], [
    ["PM10", "463", "875", "259", "0"],
    ["PM2.5", "27", "1 417", "146", "0"],
    ["NO2", "1 580", "24", "0", "0"],
])
caption("Tabla 8. KPI-4 (horas por categoría). El PM2.5 pasa casi todo el tiempo en "
        "“Moderada” (1 417 de 1 590 horas); el NO2, casi todo en “Buena”.")
chart("05_distribucion_categoria.png",
      "Figura 3. Distribución de horas por categoría y contaminante.")
h2("8.4. KPI-5 y KPI-6: cuándo se supera el ECA")
table(["Turno", "PM10 prom.", "PM2.5 prom.", "NO2 prom.", "Horas sobre ECA"], [
    ["Madrugada (0–5)", "42,23", "18,30", "28,94", "0 de 1 196"],
    ["Mañana (6–11)", "88,67", "38,12", "61,91", "211 de 1 209"],
    ["Tarde (12–17)", "66,85", "29,08", "47,18", "5 de 1 203"],
    ["Noche (18–23)", "87,14", "38,48", "61,26", "189 de 1 183"],
])
caption("Tabla 9. KPI-5 (promedios en µg/m³) y horas sobre el ECA por turno. "
        "Mañana + noche concentran 400 de las 405 horas sobre el ECA.")
chart("03_promedio_por_turno.png",
      "Figura 4. Concentración promedio por turno y contaminante.")
body("Por día (KPI-6, PM10 promedio): 01/07: 72,77; 02/07: 70,80; 03/07: 74,56; "
     "04/07: 74,36; 05/07: 67,94; 06/07: 67,52; 07/07: 69,77 µg/m³. El peor día "
     "en horas sobre el ECA fue el 03/07/2024, con 73 horas (los tres "
     "contaminantes juntos).")
chart("04_pm10_promedio_diario.png",
      "Figura 5. PM10 promedio diario (línea roja: ECA 100 µg/m³, referencia de "
      "concentración horaria, no de promedio diario).")
note("Lectura correcta de la Figura 5: el ECA de PM10 y PM2.5 es de 24 horas y el "
     "de NO2 es de 1 hora; la línea de 100 µg/m³ es solo una referencia visual. "
     "La comparación formal hora a hora es la de la Tabla 6.")
h2("8.5. KPI-7: contexto meteorológico")
table(["Estación", "Temp. media (°C)", "Humedad media (%)", "Precip. media (mm)"], [
    ["ATE", "21,05", "77,95", "0,13"],
    ["CDM", "21,56", "77,86", "0,11"],
    ["CRB", "21,38", "78,75", "0,09"],
    ["HCH", "21,61", "77,81", "0,11"],
    ["PPD", "21,17", "77,75", "0,11"],
    ["SBJ", "21,29", "78,08", "0,12"],
    ["SJL", "21,28", "79,50", "0,07"],
    ["SMP", "21,61", "77,00", "0,08"],
    ["STA", "21,48", "76,97", "0,09"],
    ["VMT", "21,38", "78,67", "0,05"],
])
caption("Tabla 10. KPI-7: medias calculadas sobre los hechos con meteorología. "
        "La semana fue templada y húmeda en todas las estaciones, con lluvia casi nula.")
h2("8.6. Escenarios de análisis")
body("Escenario A — Priorización por estación: si se debe elegir dónde actuar "
     "primero, el orden es ATE y SJL (57 horas), luego CDM (47), CRB (42) y SMP "
     "(40). Escenario B — Priorización por contaminante: el PM10 concentra el "
     "64 % de las horas sobre el ECA (259 de 405); el PM2.5, el 36 % restante; "
     "el NO2 no requiere acción en esta semana. Escenario C — Priorización por "
     "horario: las medidas de la mañana y la noche cubren 400 de 405 horas sobre "
     "el ECA; actuar solo en la tarde cubriría 5. Escenario D — Seguimiento: el "
     "KPI a vigilar es el % de horas sobre el ECA de PM10 por estación y semana; "
     "el umbral de alerta propuesto por el equipo es 15 % (en esta semana, solo "
     "el PM10 lo supera, con 16,22 %).")

# ================= 9 =================
h1("9. Dashboard final y evidencia de uso")
body("El dashboard final (dashboard.html, archivo único autocontenido, con los 5 "
     "gráficos incrustados) responde las preguntas analíticas PA1–PA5 en 6 bloques: "
     "tarjetas KPI, contaminante crítico, estaciones, horarios, variación diaria, "
     "distribución por categoría y contexto meteorológico. Se genera con "
     "make_dashboard.py a partir de kpi_resultados.csv, por lo que cualquier cambio "
     "en los KPI se refleja al regenerarlo.")
body("Evidencia de uso: el dashboard se abre en cualquier navegador sin servidor "
     "ni instalación (doble clic en dashboard.html). En la demostración se recorre "
     "en este orden: (1) tarjetas KPI — lectura de los 4 números clave; (2) Figura 1 "
     "— PA1; (3) Figura 2 — PA2; (4) Figura 4 — PA3; (5) tabla meteorológica — PA4; "
     "(6) nota de advertencia — PA5 y limitaciones. Las capturas de las Figuras 1–5 "
     "de la sección 8 son las mismas del dashboard, y también se incluyen en la "
     "presentación final. El dashboard no sustituye al informe: los valores que "
     "muestra son los de kpi_resultados.csv y su trazabilidad está en "
     "VERIFICACION_FINAL.md.")
note("El dashboard de esta versión es un informe HTML estático, no un tablero "
     "interactivo conectado a la base de datos (la guía pedía un dashboard con "
     "evidencia de uso para responder las preguntas analíticas, y Power BI quedó "
     "como trabajo futuro, ver sección 12.3).")

# ================= 10 =================
h1("10. Extensión con Apache Spark")
h2("10.1. Datos, DataFrames y transformaciones")
body("Se usaron los mismos dos CSV de origen (contaminantes_muestra.csv y "
     "meteorologia_muestra.csv), leídos como DataFrames de Spark (inferSchema). "
     "Transformaciones: (a) validación RC-01/02/03/05 con filtros DataFrame; "
     "(b) deduplicación por (estación, fecha, hora, contaminante); (c) cálculo del "
     "ECA y de la categoría con expresiones nativas WHEN (sin UDF de Python); "
     "(d) creación de las vistas temporales mediciones y meteorologia para "
     "Spark-SQL. El código completo está en 02_Spark/spark_final.py y en el "
     "notebook 03_Spark_Final.ipynb (22 celdas, listo para Google Colab).")
body("Decisión técnica documentada: se evitó la UDF de Python para el ECA y la "
     "categoría porque en el entorno local falló con “Python daemon failed to "
     "launch worker” y porque el WHEN nativo es más rápido y es la práctica "
     "recomendada en Spark. El resultado es idéntico al del ETL.")
h2("10.2. Validación en Spark (coincide con el ETL)")
table(["Control (Spark)", "Valor"], [
    ["F1 leídas / F2 leídas", "4 825 / 1 695"],
    ["RC-01 nulos en clave (F1)", "7"],
    ["RC-02 concentración negativa", "9"],
    ["RC-03 duplicados (conteo bruto)", "22 (ETL: 13; ver nota)"],
    ["RC-05 estación/contaminante no válido", "5"],
    ["Válidos F1 (Spark)", "4 791 (ETL: 4 791)"],
])
caption("Tabla 11. Validación en Spark. Nota RC-03: el ETL aplica las reglas en "
        "orden y 9 filas duplicadas ya habían sido rechazadas por RC-02; 13 + 9 = 22.")
h2("10.3. Consultas Spark-SQL y resultados")
body("Q1 — % de horas sobre el ECA por contaminante:")
table(["Contaminante", "Total", "Sobre", "% sobre", "Promedio", "Máximo"], [
    ["PM10", "1 597", "259", "16,22", "71,12", "161,27"],
    ["PM2.5", "1 590", "146", "9,18", "30,97", "76,28"],
    ["NO2", "1 604", "0", "0,00", "49,92", "125,26"],
])
body("Q2 — Top de estaciones por horas “Insalubre para grupos sensibles”: ATE 57, "
     "SJL 57, CDM 47, CRB 42, SMP 40, PPD 38, HCH 36, SBJ 36, VMT 27, STA 25.")
body("Q3 — Promedio por turno: Madrugada PM10 42,23 / PM2.5 18,30 / NO2 28,94; "
     "Mañana 88,67 / 38,12 / 61,91; Tarde 66,85 / 29,08 / 47,18; Noche 87,14 / "
     "38,48 / 61,26 µg/m³.")
body("Q4 — PM10 promedio diario: 01/07: 72,77; 02/07: 70,80; 03/07: 74,56; "
     "04/07: 74,36; 05/07: 67,94; 06/07: 67,52; 07/07: 69,77 µg/m³.")
body("Q5 — Contexto meteo medio por estación (sobre F2 completa, 1 680 registros): "
     "temperatura media 21,22–21,67 °C; humedad 77,03–79,42 %; precipitación "
     "0,06–0,13 mm. Difiere levemente del KPI-7 porque ese se calcula sobre los "
     "hechos con meteorología; la conclusión es la misma.")
body("Q6 (DataFrame API) — % sobre el ECA por estación: SJL 12,08 %, ATE 11,75 %, "
     "CDM 10,06 %, CRB 8,75 %, SMP 8,28 %, PPD 7,95 %, HCH 7,42 %, SBJ 7,38 %, "
     "VMT 5,71 %, STA 5,21 %.")
h2("10.4. Interpretación")
body("Spark confirma los tres resultados del ETL por una vía independiente: los "
     "valores de Q1, Q2, Q3, Q4 y Q6 son idénticos a los KPI-1, KPI-3, KPI-5, KPI-6 "
     "y KPI-2. La ejecución local se hizo con PySpark 4.3.0 y Java 21 el 26/11/2026 "
     "(salidas reales en 02_Spark/spark_log.txt). En Colab, el notebook instala "
     "PySpark en su primera celda y los CSV se suben a la sesión.")

# ================= 11 =================
h1("11. Hallazgos sustentados en evidencia (3–5)")
h2("Hallazgo 1 — El problema es el PM10, no el NO2")
body("El PM10 supera su ECA en el 16,22 % de sus horas (259 de 1 597) y el PM2.5 en "
     "el 9,18 % (146 de 1 590), mientras que el NO2 no la supera nunca (máximo "
     "125,26 µg/m³ frente a un ECA de 200). Evidencia: Tabla 6 / Q1 de Spark. "
     "Consecuencia: cualquier acción debe priorizar el material particulado.")
h2("Hallazgo 2 — Dos estaciones concentran el riesgo: Ate y San Juan de Lurigancho")
body("ATE y SJL registran 57 horas cada una en “Insalubre para grupos sensibles”, "
     "más del doble que Santa Anita (25). Evidencia: Tabla 7 / Q2. Ambas están en "
     "Lima Este, lo que sugiere un patrón zonal que debería confirmarse con más "
     "semanas de datos antes de afirmar una causa.")
h2("Hallazgo 3 — El riesgo es diurno: mañana y noche")
body("La mañana concentra 211 horas sobre el ECA y la noche 189; la tarde solo 5 y "
     "la madrugada 0. El PM10 promedia 88,67 µg/m³ en la mañana y 42,23 en la "
     "madrugada. Evidencia: Tabla 9 / Q3. El patrón coincide con el tráfico y la "
     "actividad diurna, pero el proyecto no prueba causalidad: no hay datos de "
     "tráfico en las fuentes.")
h2("Hallazgo 4 — Ninguna hora llega a la categoría más grave")
body("El máximo de PM10 fue 161,27 µg/m³ (límite de “Insalubre”: 254) y el de PM2.5 "
     "fue 76,28 (límite: 125,4). Por eso las 405 horas sobre el ECA quedan todas "
     "en “Insalubre para grupos sensibles” y ninguna en “Insalubre”. Evidencia: "
     "Tabla 8. La situación es de alerta para grupos sensibles, no de emergencia "
     "general, en esta semana de muestra.")
h2("Hallazgo 5 — Los datos son buenos, pero la meteorología es el eslabón débil")
body("El 99,25 % de las filas leídas es válido (49 rechazos de 6 520) y las reglas "
     "de calidad funcionan, pero la meteorología es de muestra: el SENAMHI no "
     "publica descargas para las 10 estaciones REMCA. Por tanto, el contexto "
     "meteorológico describe la muestra y no puede usarse para explicar las "
     "superaciones del ECA. Evidencia: Tabla 2 y sección 3.2.")

# ================= 12 =================
h1("12. Resultados, limitaciones, conclusiones y recomendaciones")
h2("12.1. Resultados")
body("Se entregó la versión completa del proyecto: Data Warehouse implementado y "
     "documentado, ETL reproducible y validado, 10 KPI calculados por dos vías "
     "independientes que coinciden, dashboard con evidencia de uso y extensión "
     "Spark con 6 consultas. Todos los números están verificados por conteo "
     "directo (VERIFICACION_FINAL.md).")
h2("12.2. Limitaciones")
for lim in [
    "L1. Datos de muestra: los resultados describen la semana 01–07/07/2024 y no representan todo Lima ni todo el año.",
    "L2. Meteorología de muestra: sin descarga oficial para las 10 estaciones REMCA; no se puede afirmar causalidad meteo → contaminación.",
    "L3. ECA de 24 horas aplicado hora a hora: la comparación formal del informe es horaria y se advierte en la Figura 5; un análisis regulatorio requeriría promedios de 24 horas.",
    "L4. Demo en SQLite: el diseño es para SQL Server; la demo usa SQLite con el mismo modelo lógico, pero no se probó la carga en el servidor del laboratorio en esta versión final.",
    "L5. Sin dashboard en Power BI: el dashboard entregado es HTML estático; no está conectado en vivo a la base de datos.",
    "L6. Latitud/longitud de las estaciones no cargadas en la demo (NULL en el DDL).",
]:
    bullet(lim)
h2("12.3. Conclusiones")
bullet("C1. La solución funciona de extremo a extremo: fuentes → ETL validado → Data Warehouse → KPI → dashboard → Spark, con los mismos números en todas las vías.")
bullet("C2. En la semana de muestra, el aire de Lima Metropolitana supera el ECA en el 8,45 % de las horas, por el material particulado (PM10 y PM2.5), con Ate y San Juan de Lurigancho como estaciones prioritarias y la mañana y la noche como horarios críticos.")
bullet("C3. La calidad de los datos es alta (99,25 % válidos) y los rechazos están auditados por regla.")
h2("12.4. Recomendaciones")
bullet("R1. Cargar el CSV real de contaminantes con adaptar_csv_real.py y repetir los KPI sobre al menos 4 semanas, para confirmar si el patrón se mantiene.")
bullet("R2. Gestionar ante el SENAMHI (o usar una estación meteorológica propia) datos de meteorología asociados a las estaciones REMCA, antes de afirmar causas.")
bullet("R3. Implementar el dashboard en Power BI conectado al Data Warehouse en SQL Server, con actualización por carga.")
bullet("R4. Probar la carga completa en SQL Server en el laboratorio y documentar tiempos de carga.")
bullet("R5. Mantener el KPI “% de horas de PM10 sobre el ECA por estación y semana” como indicador de seguimiento, con alerta en 15 %.")

# ================= 13 =================
h1("13. Metadatos, seguridad, privacidad y controles")
h2("13.1. Metadatos")
table(["Metadato", "Valor"], [
    ["Fuentes", "F1: SENAMHI, datosabiertos.gob.pe (CSV real 65,33 MB); F2: SENAMHI, portal de descarga (sin REMCA)"],
    ["Periodo", "01–07/07/2024 (168 horas)"],
    ["Grano", "Estación + hora + contaminante"],
    ["Versión de los datos", "Muestra con estructura SENAMHI (demo); ETL id_carga 1"],
    ["Herramientas", "Python 3.12 (ETL y KPI), SQLite (demo), SQL Server (diseño), PySpark 4.3.0 + Java 21 (Spark), matplotlib (gráficos)"],
    ["Archivos de control", "stg_bitacora, stg_rechazos, evidencia_ejecucion_etl.log, spark_log.txt, kpi_log.txt"],
])
h2("13.2. Seguridad y privacidad")
body("Los datos utilizados son públicos (SENAMHI, datos abiertos) y no contienen "
     "datos personales: no hay nombres, DNI, direcciones particulares ni datos de "
     "salud de personas. Por tanto, no se aplica anonimización. Controles "
     "implementados: (a) las reglas RC-01 a RC-05 impiden cargar valores "
     "imposibles o duplicados; (b) la restricción CHECK (concentracion >= 0) en "
     "el DDL de SQL Server; (c) la clave primaria del hecho impide duplicados; "
     "(d) la bitácora registra cada carga con su estado; (e) los rechazos quedan "
     "guardados para auditoría en lugar de eliminarse en silencio.")
body("Controles propuestos (no implementados en la demo): usuarios y roles en SQL "
     "Server (lectura para analistas, escritura solo para el proceso ETL), "
     "respaldo periódico de la base de datos y registro de accesos. En la "
     "demostración local con SQLite no hay control de acceso: la BD demo es un "
     "archivo y debe tratarse como material de clase, no como sistema en producción.")
body("No se subió ni se sube ningún archivo a Blackboard desde este trabajo; la "
     "entrega es el ZIP con todos los archivos, para que el equipo lo revise y lo "
     "suba por su cuenta.")

# ================= 14 =================
h1("14. Registro resumido de cambios desde el T2")
table(["#", "Cambio desde el T2", "Estado"], [
    ["C1", "Corrección del resumen del Notebook 01: 288 mediciones → 4 791 (total verificado)", "Corregido en este informe"],
    ["C2", "Aclaración de la discrepancia 4 791/34 vs 49 rechazos: el Notebook 02 no aplicaba RC-04 ni F2", "Explicado (secs. 3.4 y 7.2)"],
    ["C3", "Corrección de la carga fija del Notebook 02 (id_categoria = 2, id_condicion = 2, 16,5 °C, 78 %): el cruce real es categoria_para() / condicion_para() en el ETL", "Corregido; la BD demo ya usa el cruce real"],
    ["C4", "KPI (KPI-1 a KPI-10): no existían en el T2; calculados y verificados por dos vías", "Nuevo"],
    ["C5", "Dashboard: no existía; dashboard.html autocontenido con 5 gráficos reales", "Nuevo"],
    ["C6", "Extensión Spark: no existía; notebook 03_Spark_Final.ipynb + spark_final.py, 6 consultas, salidas reales", "Nuevo"],
    ["C7", "Hallazgos (5), escenarios de análisis (4) y registro de cambios", "Nuevo"],
    ["C8", "Metadatos, seguridad y privacidad documentados", "Nuevo"],
    ["C9", "Apellidos de Fran y Angel en la portada: siguen pendientes de confirmación por el equipo (se usan los nombres completos registrados: Fran Francis Elías Vera Campos, Ángel Sebastián Anccori Quincho)", "Pendiente de confirmación del equipo"],
    ["C10", "Prueba de la carga en SQL Server en el laboratorio: no realizada en esta versión final", "Pendiente (R4)"],
    ["C11", "Dashboard en Power BI: no realizado; el dashboard es HTML estático", "Pendiente (R3)"],
])
caption("Tabla 12. Cambios desde el T2 (25/10/2026) hasta esta Evaluación Final.")

# ================= 15 =================
h1("15. Referencias, fuentes de datos y anexos técnicos")
h2("15.1. Referencias")
for ref in [
    "SENAMHI. Monitoreo de los contaminantes del aire en Lima Metropolitana. Plataforma Nacional de Datos Abiertos (datosabiertos.gob.pe). CSV, 65,33 MB.",
    "SENAMHI. Descarga de datos meteorológicos. https://www.senamhi.gob.pe/site/descarga-datos/ (revisado 18/10/2026).",
    "Ministerio del Ambiente (MINAM). D.S. 003-2017-MINAM: Estándares de Calidad Ambiental (ECA) para Aire. PM10 = 100 µg/m³ (24 h), PM2.5 = 50 µg/m³ (24 h), NO2 = 200 µg/m³ (1 h).",
    "Kimball, R. y Ross, M. The Data Warehouse Toolkit (3.ª ed.). Enfoque dimensional / esquema estrella adoptado en el proyecto.",
    "Apache Spark. Documentación oficial: spark.apache.org (DataFrames y Spark-SQL). Versión usada: PySpark 4.3.0.",
    "Guía del Proyecto Integral de BD Avanzada y Big Data UPN 2026-2 (Coronel Castillo). Secciones 8.1 (T2) y 9.1–9.2 (Evaluación Final, Semana 16).",
    "VERIFICACION.md (T2, 25/10/2026) y VERIFICACION_FINAL.md (Semana 16, en este ZIP).",
]:
    numbered(ref)
h2("15.2. Anexo A — Cómo reproducir la solución")
for step in [
    "1. Copiar la carpeta del ZIP o clonar el repositorio del T2; no modificar los originales (trabajar sobre copias).",
    "2. ETL: cd T2/02_etl (o data/) y ejecutar python3 etl_calidad_aire.py. Debe producir: leídas 6 520, válidas 4 791 + 1 680, rechazadas 49.",
    "3. KPI: python3 03_KPI_Dashboard/compute_kpi.py → kpi_resultados.csv (120 filas).",
    "4. Gráficos: python3 03_KPI_Dashboard/make_charts.py → 5 PNG en charts/.",
    "5. Dashboard: python3 03_KPI_Dashboard/make_dashboard.py → dashboard.html (abrir en el navegador).",
    "6. Spark (Colab): subir los dos CSV, ejecutar 03_Spark_Final.ipynb en orden; o en local: python3 02_Spark/spark_final.py (requiere Java 8+ y PySpark).",
    "7. Informe y PPT: abrir los .docx/.pptx y verificar que los números coinciden con VERIFICACION_FINAL.md.",
]:
    numbered(step)
h2("15.3. Anexo B — Consultas SQL de referencia (BD demo, SQLite)")
body("Conteo de hechos: SELECT COUNT(*) FROM Fact_Medicion; — 4 791. Horas "
     "“Insalubre para grupos sensibles” por estación: SELECT e.codigo, COUNT(*) "
     "FROM Fact_Medicion f JOIN Dim_Estacion e ON e.id_estacion = f.id_estacion "
     "JOIN Dim_Categoria c ON c.id_categoria = f.id_categoria WHERE c.categoria = "
     "'Insalubre para grupos sensibles' GROUP BY e.codigo ORDER BY 2 DESC; — "
     "ATE 57, SJL 57, CDM 47, CRB 42, SMP 40. Rechazos por regla: SELECT regla, "
     "COUNT(*) FROM stg_rechazos GROUP BY regla; — RC-01 12, RC-02 9, RC-03 13, "
     "RC-04 10, RC-05 5.")
h2("15.4. Anexo C — Archivos entregados (ZIP)")
body("Informe_Final_Grupo4_Calidad_Aire.docx y .pdf · 03_Spark_Final.ipynb · "
     "spark_final.py · spark_log.txt · compute_kpi.py · make_charts.py · "
     "make_dashboard.py · kpi_resultados.csv · kpi_log.txt · dashboard.html · "
     "charts/ (5 PNG) · PPT_Final_Grupo4.pptx · Guion_Demo_Final.docx · "
     "VERIFICACION_FINAL.md · data/ (CSV de muestra, BD demo, ETL del T2) · "
     "T2/ (copia completa del T2: informe, notebooks, SQL, ETL, CSV, BD demo, "
     "log y VERIFICACION.md original).")
p("— Fin del informe —", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

doc.save(OUT)
print("Informe guardado:", OUT)
