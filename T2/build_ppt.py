#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera PPT_T2_Grupo4_Calidad_Aire.pptx (borrador v1) desde el informe T2."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

AZUL = RGBColor(0x1F, 0x49, 0x7D)
AZUL_CLARO = RGBColor(0x2E, 0x74, 0xB5)
GRIS = RGBColor(0x59, 0x56, 0x59)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
FONDO_TITULO = RGBColor(0x1F, 0x49, 0x7D)
FONDO_PORTADA = RGBColor(0x1A, 0x3C, 0x66)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

def add_title_bar(slide, text):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0),
                                 prs.slide_width, Inches(1.15))
    bar.fill.solid(); bar.fill.fore_color.rgb = FONDO_TITULO
    bar.line.fill.background()
    tf = bar.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = text
    p.font.size = Pt(30); p.font.bold = True; p.font.color.rgb = BLANCO
    p.font.name = "Calibri"; p.alignment = PP_ALIGN.LEFT
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.5)

def add_bullets(slide, items, top=1.6, left=0.7, width=11.9, size=20, gap=0.18):
    tx = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(4.8))
    tf = tx.text_frame; tf.word_wrap = True
    for i, (t, sub) in enumerate(items):
        p = tf.add_paragraph() if i else tf.paragraphs[0]
        p.space_after = Pt(6); p.space_before = Pt(gap * 28 if i else 0)
        run = p.add_run(); run.text = "•  " + t
        run.font.size = Pt(size); run.font.name = "Calibri"; run.font.color.rgb = GRIS
        if sub:
            for s in sub:
                q = tf.add_paragraph(); q.space_after = Pt(3); q.level = 1
                r = q.add_run(); r.text = s
                r.font.size = Pt(size - 2); r.font.name = "Calibri"; r.font.color.rgb = GRIS
    return tx

def add_notes(slide, text):
    slide.notes_slide.placeholders[1].text = text

def cover():
    s = prs.slides.add_slide(BLANK)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid(); bg.fill.fore_color.rgb = FONDO_PORTADA; bg.line.fill.background()
    lines = [
        ("UNIVERSIDAD PRIVADA DEL NORTE", 20, False),
        ("Facultad de Ingeniería de Sistemas Computacionales", 16, False),
        ("", 10, False),
        ("PROYECTO INTEGRAL DE INTELIGENCIA DE NEGOCIOS", 30, True),
        ("Informe de Avance – Evaluación T2 (Semana 10)", 22, False),
        ("Caso 8: Calidad del aire en Lima Metropolitana", 20, False),
        ("", 10, False),
        ("Grupo 4: Justin Valentino Blas Condor · Fran · Angel", 18, False),
        ("Base de Datos Avanzadas y Big Data (2026-2)", 16, False),
        ("Docente: Dr. Eric Gustavo Coronel Castillo", 16, False),
        ("Lima, octubre de 2026", 14, False),
    ]
    tx = s.shapes.add_textbox(Inches(1.2), Inches(1.0), Inches(11), Inches(5.5))
    tf = tx.text_frame; tf.word_wrap = True
    for i, (t, size, bold) in enumerate(lines):
        p = tf.add_paragraph() if i else tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER; p.space_after = Pt(4)
        r = p.add_run(); r.text = t
        r.font.size = Pt(size); r.font.bold = bold; r.font.name = "Calibri"
        r.font.color.rgb = BLANCO
    add_notes(s, "Portada. Presentarse: Grupo 4, caso 8. El T2 es el hito de validación: problema, fuentes, modelo y ETL. "
                 "Indicadores, OLAP, Power BI y Spark van para la final, no hoy.")

def slide_problema():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "2. Problema")
    add_bullets(s, [
        ("El SENAMHI monitorea la calidad del aire en Lima (red REMCA): PM10, PM2.5, NO2 + variables meteorológicas.", None),
        ("Los datos existen pero están dispersos en archivos separados, con estructuras distintas y registros incompletos.", None),
        ("No hay una herramienta que integre ambas fuentes para identificar dónde y cuándo se supera la contaminación.", None),
    ])
    bx = s.shapes.add_textbox(Inches(0.7), Inches(5.4), Inches(11.9), Inches(1.4))
    bx.fill.solid(); bx.fill.fore_color.rgb = RGBColor(0xDE, 0xE6, 0xF2)
    bx.line.fill.background()
    tf = bx.text_frame; tf.word_wrap = True; tf.margin_left = Inches(0.3)
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = ("Pregunta: ¿Cómo integrar las fuentes de contaminantes y meteorología del SENAMHI en "
        "una solución de inteligencia de negocios que analice la calidad del aire por estación, periodo y "
        "contaminante, con datos de estructuras distintas y coberturas temporales diferentes?")
    r.font.size = Pt(19); r.font.italic = True; r.font.name = "Calibri"; r.font.color.rgb = AZUL
    add_notes(s, "Plantear el problema en 1 minuto: datos dispersos del SENAMHI + estructuras distintas = nadie puede "
                 "responder dónde y cuándo se supera la contaminación. Nuestra respuesta: un Data Mart que integra todo.")

def slide_objetivos():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "3. Objetivos")
    add_bullets(s, [
        ("Objetivo general:", None),
        ("Diseñar e implementar un Data Mart con su ETL que integre los datos de contaminantes y meteorología del "
         "SENAMHI, para analizar la calidad del aire de Lima por estación, tiempo y contaminante.", None),
        ("Objetivos específicos:", None),
        ("Identificar y diagnosticar las dos fuentes oficiales del SENAMHI.", None),
        ("Diseñar el modelo dimensional en estrella: hechos, dimensiones, grano y medidas.", None),
        ("Implementar el ETL con reglas de calidad documentadas y evidencias.", None),
        ("Garantizar la trazabilidad desde las fuentes hasta las tablas.", None),
        ("Identificar riesgos y limitaciones antes de la versión final.", None),
    ], size=19)
    add_notes(s, "Leer el objetivo general y resumir los específicos en una frase cada uno. No detenerse aquí: la "
                 "demostración viene más adelante.")

def slide_fuentes():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "5. Fuentes de datos (SENAMHI)")
    add_bullets(s, [
        ("Fuente 1 — Monitoreo de contaminantes del aire:", [
            "PM10, PM2.5 y NO2, datos horarios validados; 10 estaciones REMCA (Ate, San Borja, Campo de Marte, "
            "Santa Anita, VMT, Huachipa, SJL, SMP, Carabayllo, Puente Piedra).",
            "Plataforma: datosabiertos.gob.pe (datos públicos, libre uso citando la fuente)."]),
        ("Fuente 2 — Variables meteorológicas:", [
            "Temperatura (°C), humedad relativa (%) y precipitación (mm) de estaciones automáticas, series horarias."]),
        ("Diagnóstico de calidad (muestra: 6 520 filas leídas):", [
            "49 filas rechazadas (0.75 %): 12 nulos en claves, 9 valores imposibles, 13 duplicados, "
            "10 fuera de rango, 5 estaciones inexistentes.",
            "Decisión: no se inventan datos; lo incompleto se documenta como limitación."]),
    ], size=18)
    add_notes(s, "Las dos fuentes son oficiales y públicas. Enfatizar el diagnóstico: encontramos 5 tipos de "
                 "problemas reales y cada uno tiene su regla de rechazo (RC-01 a RC-05). Eso demuestra que el ETL "
                 "no es decorativo.")

def slide_arquitectura():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "6. Arquitectura de la solución")
    pasos = [
        ("FUENTES\nCSV SENAMHI:\ncontaminantes +\nmeteorología",),
        ("STAGING\nstg.Contaminantes_Crudo\nstg.Meteorologia_Crudo\n(datos tal como llegan)",),
        ("ETL (Python)\nExtrae → valida\n(RC-01..RC-05) →\ntransforma → integra",),
        ("DATA MART\nDM_Calidad_Aire_Lima\n5 dimensiones +\n1 tabla de hechos",),
        ("CONSUMO (fase final)\nIndicadores · OLAP\nDashboard Power BI\n(fuera del T2)",),
    ]
    x = 0.55
    for i, (txt,) in enumerate(pasos):
        box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(2.2),
                                 Inches(2.05), Inches(2.6))
        box.fill.solid(); box.fill.fore_color.rgb = AZUL if i < 4 else RGBColor(0xA6, 0xA6, 0xA6)
        box.line.fill.background()
        tf = box.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = txt
        r.font.size = Pt(17); r.font.name = "Calibri"; r.font.bold = True; r.font.color.rgb = BLANCO
        if i < 4:
            arr = s.shapes.add_textbox(Inches(x + 2.12), Inches(3.25), Inches(0.45), Inches(0.6))
            p2 = arr.text_frame.paragraphs[0]; p2.alignment = PP_ALIGN.CENTER
            rr = p2.add_run(); rr.text = "→"; rr.font.size = Pt(36); rr.font.color.rgb = AZUL
        x += 2.55
    nb = s.shapes.add_textbox(Inches(0.7), Inches(5.5), Inches(11.9), Inches(1.2))
    tf = nb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = ("Integración por clave natural (estación, fecha, hora). Si una hora no tiene dato "
        "meteorológico, se registra “No registrado” en lugar de forzar la relación.")
    r.font.size = Pt(17); r.font.italic = True; r.font.name = "Calibri"; r.font.color.rgb = GRIS
    add_notes(s, "Recorrer el flujo de izquierda a derecha. El staging conserva los datos crudos: eso permite "
                 "auditar qué se rechazó y por qué. El consumo analítico (gris) es de la final, no del T2.")

def slide_modelo():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "8. Modelo dimensional (Kimball, estrella)")
    add_bullets(s, [
        ("Tabla de hechos — Fact_Medicion_Calidad_Aire:", [
            "Grano: UNA fila = un contaminante en una estación durante una hora (ej.: ATE, 2024-07-04 10:00, PM2.5).",
            "Medida principal: concentración (µg/m³). Contexto: temperatura, humedad, precipitación.",
            "Clave primaria compuesta (tiempo, estación, contaminante): impide duplicados a nivel de BD."]),
        ("5 dimensiones:", [
            "Dim_Tiempo (AAAAMMDDHH): fecha, hora, día de semana, turno (Madrugada/Mañana/Tarde/Noche).",
            "Dim_Estacion: 10 estaciones con distrito y zona (Norte/Centro/Este/Sur).",
            "Dim_Contaminante: PM10, PM2.5, NO2 con su ECA de referencia.",
            "Dim_Categoria_Calidad: Buena / Moderada / Insalubre (conteo de excedencias).",
            "Dim_Condicion_Meteorologica: bandas de temp/humedad/lluvia (para PA4)."]),
    ], size=18)
    add_notes(s, "El grano es lo más importante: cada fila del hecho es una medición puntual. La estrella es simple "
                 "y rápida para las preguntas agregadas (promedios por hora, conteos por zona). Esquema copo de "
                 "nieve descartado: más joins sin beneficio.")

def slide_etl():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "10. Proceso ETL")
    add_bullets(s, [
        ("Flujo (Python): extracción → staging → validación → transformación → integración → carga → bitácora.", None),
        ("Reglas de calidad aplicadas:", [
            "RC-01 sin nulos en claves · RC-02 concentración ≥ 0 · RC-03 sin duplicados · "
            "RC-04 rangos físicos válidos · RC-05 la estación existe en Dim_Estacion.",
            "Cada rechazo se guarda en stg.Rechazos_Calidad con la regla violada y el valor encontrado."]),
        ("Evidencias:", [
            "Script: 02_etl/etl_calidad_aire.py (runnable).",
            "Log: 6 520 filas leídas, 49 rechazadas (0.75 %), 4 791 hechos cargados. Estado: OK_CON_RECHAZOS."]),
    ], size=19)
    add_notes(s, "Mencionar las 5 reglas por código: demuestra control de calidad real. La bitácora registra cada "
                 "ejecución (leídas, rechazadas, cargadas). Si el profe pregunta por un rechazo, está la muestra en CSV.")

def slide_demo():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "Demostración en vivo")
    add_bullets(s, [
        ("Archivo 00_T2_completo.sql: al darle ▶ hace todo:", [
            "Crea la base DM_Calidad_Aire_Lima, las tablas de staging y el modelo en estrella.",
            "Carga las dimensiones y 864 mediciones de muestra.",
            "Muestra en pantalla: las tablas, el conteo de filas por tabla y una muestra de mediciones."]),
        ("Verificación rápida:", [
            "SELECT COUNT(*) FROM dbo.Fact_Medicion_Calidad_Aire;  →  864",
            "Dimensiones: Tiempo 72 · Estación 10 · Contaminante 3 · Categoría 12 · Condición 9."]),
    ], size=19)
    ph = s.shapes.add_textbox(Inches(0.7), Inches(5.9), Inches(11.9), Inches(1.0))
    tf = ph.text_frame; tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = "[ Aquí va la captura del resultado en VS Code ]"
    r.font.size = Pt(18); r.font.italic = True; r.font.name = "Calibri"; r.font.color.rgb = AZUL_CLARO
    add_notes(s, "ESTA es la demo: abrir 00_T2_completo.sql en VS Code, conectarlo a la conexión Trabajo y darle "
                 "play frente al profesor. Al final se ve todo en pantalla. Ensayar antes en casa.")

def slide_trazabilidad():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "Trazabilidad y ejemplo analítico")
    add_bullets(s, [
        ("Trazabilidad:", [
            "Cada medición se rastrea hasta su estación, fecha, hora y contaminante de origen con JOINs a las "
            "dimensiones. De la fuente cruda al hecho no se pierde el rastro."]),
        ("Ejemplo analítico (PA1):", [
            "Estación SMP, 2024-07-02 07:00, PM10 = 103.54 µg/m³ → categoría “Insalubre para grupos sensibles” "
            "(supera el ECA de 100).",
            "La pregunta “¿qué estaciones superan el ECA?” se responde con un promedio por estación vs. su ECA."]),
    ], size=20)
    add_notes(s, "Mostrar una consulta con JOINs hecho→dimensiones: esa es la trazabilidad. El ejemplo del PM10 en "
                 "SMP demuestra que el modelo ya responde preguntas reales del T2.")

def slide_riesgos():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "11. Riesgos y limitaciones")
    add_bullets(s, [
        ("Correspondencia entre fuentes: las estaciones de contaminantes y las meteorológicas no siempre coinciden "
         "en lugar ni periodo. Se documenta como “No registrado”; no se fuerza la relación.", None),
        ("Registros incompletos: ~5 % de horas sin medición en algunas estaciones; no se imputaron datos para no "
         "distorsionar el análisis.", None),
        ("Vigencia de los datasets abiertos: antes de la final se verificará que los archivos en "
         "datosabiertos.gob.pe sigan disponibles.", None),
        ("Interpretación: correlación meteorología–contaminación no se presenta como causalidad si los datos no "
         "la demuestran.", None),
    ], size=19)
    add_notes(s, "Los riesgos no debilitan el trabajo: al contrario, documentarlos es lo que pide la guía y muestra "
                 "madurez del equipo. No imputar datos es una decisión consciente.")

def slide_pendientes():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "12. Trabajo pendiente (Evaluación Final)")
    add_bullets(s, [
        ("Fuera del alcance del T2 — corresponde a la semana 16:", [
            "Definir 5–8 indicadores/KPI vinculados a las preguntas analíticas.",
            "Análisis OLAP (4 escenarios) y dashboard en Power BI (2 páginas, .pbix).",
            "Extensión con Apache Spark (DataFrames + SparkSQL, 3 consultas).",
            "Diccionario de datos, controles de seguridad y 3–5 hallazgos con conclusiones."]),
        ("Antes de la exposición del domingo 25/10:", [
            "Descargar los CSV reales del SENAMHI y validar la estructura.",
            "Completar los apellidos de Fran y Angel en la portada del informe.",
            "Repartir las secciones: cada integrante explica sus decisiones técnicas."]),
    ], size=19)
    add_notes(s, "Dejar claro qué es T2 (hoy) y qué es final (semana 16). Los 3 pendientes de arriba son las "
                 "acciones del equipo esta semana.")

def slide_cierre():
    s = prs.slides.add_slide(BLANK)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid(); bg.fill.fore_color.rgb = FONDO_PORTADA; bg.line.fill.background()
    tx = s.shapes.add_textbox(Inches(1.2), Inches(2.2), Inches(11), Inches(3.0))
    tf = tx.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = "Gracias\nPreguntas"
    r.font.size = Pt(54); r.font.bold = True; r.font.name = "Calibri"; r.font.color.rgb = BLANCO
    p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER; p2.space_before = Pt(18)
    r2 = p2.add_run(); r2.text = "Grupo 4 · Caso 8: Calidad del aire en Lima Metropolitana"
    r2.font.size = Pt(20); r2.font.name = "Calibri"; r2.font.color.rgb = BLANCO
    add_notes(s, "Cerrar agradeciendo. Si preguntan por Power BI o indicadores: eso es la final, hoy validamos el "
                 "modelo y el ETL.")

cover()
slide_problema()
slide_objetivos()
slide_fuentes()
slide_arquitectura()
slide_modelo()
slide_etl()
slide_demo()
slide_trazabilidad()
slide_riesgos()
slide_pendientes()
slide_cierre()

out = "/home/hatch/workspace/t2-base-datos-grupo4/PPT_T2_Grupo4_Calidad_Aire_v1.pptx"
prs.save(out)
print("OK:", out)
