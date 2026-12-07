#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera PPT_T2_Grupo4_Calidad_Aire_v2.pptx (borrador v2).
v2 = alineado con la corrección del profesor (sem 9, 2026-10-18):
01 = DIAGRAMA del modelo dimensional (no SQL), 02 = ETL en Python + flujo
(igual que su pizarra). Sigue el orden de las 6 carpetas de evidencias 8.2."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE = "/home/hatch/workspace/t2-base-datos-grupo4"
DIAG_MODELO = BASE + "/01_modelo_dimensional_diagrama.png"
DIAG_FLUJO = BASE + "/02_flujo_ETL.png"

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
            for s_ in sub:
                q = tf.add_paragraph(); q.space_after = Pt(3); q.level = 1
                r = q.add_run(); r.text = s_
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
    add_notes(s, "Portada. Completar apellidos de Fran y Angel antes del domingo. "
                 "Presentarse: Grupo 4, caso 8. El T2 es el hito de validación: problema, fuentes, "
                 "modelo y ETL. Indicadores, OLAP, Power BI y Spark van para la final, no hoy.")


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


def slide_evidencias():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "4. Las 6 evidencias (orden de exposición)")
    carpetas = [
        ("1_Modelo_Dimensional", "Diagrama del esquema estrella\n(diseño, no código SQL)"),
        ("2_Ejecucion_ETL", "Flujo + ETL en Python\n+ demo en SQL Server"),
        ("3_Datos_Cargados", "288 mediciones cargadas\n(4 est. × 24 h × 3 cont.)"),
        ("4_Reglas_de_Calidad", "Log de ejecución\n+ rechazos con motivo"),
        ("5_Trazabilidad", "De cada medición a su\nestación, fecha y origen"),
        ("6_Guia_Exposicion", "Reparto por integrante\n+ preguntas del profe"),
    ]
    for i, (nom, desc) in enumerate(carpetas):
        col, row = i % 3, i // 3
        x, y = 0.7 + col * 4.1, 1.6 + row * 2.9
        box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y),
                                 Inches(3.9), Inches(2.5))
        box.fill.solid(); box.fill.fore_color.rgb = AZUL; box.line.fill.background()
        tf = box.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = nom
        r.font.size = Pt(20); r.font.bold = True; r.font.name = "Calibri"; r.font.color.rgb = BLANCO
        q = tf.add_paragraph(); q.alignment = PP_ALIGN.CENTER; q.space_before = Pt(10)
        r2 = q.add_run(); r2.text = desc
        r2.font.size = Pt(16); r2.font.name = "Calibri"; r2.font.color.rgb = BLANCO
    add_notes(s, "Este mapa es el esqueleto de la exposición: cada carpeta se muestra en su turno, "
                 "en este orden. El profesor pidió exactamente estas 6 cosas (semana 8.2).")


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
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "7. Modelo dimensional (Kimball, estrella)")
    add_bullets(s, [
        ("Grano: UNA fila = UNA medición\n(estación + hora + contaminante).", None),
        ("Medida: concentración en µg/m³.\nContexto: temperatura, humedad,\nprecipitación.", None),
        ("5 dimensiones: Tiempo, Estación,\nContaminante, Categoría de calidad,\nCondición meteorológica.", None),
        ("Las flechas son las claves\nforáneas hacia el hecho.", None),
    ], top=1.6, left=0.7, width=3.5, size=18)
    s.shapes.add_picture(DIAG_MODELO, Inches(4.6), Inches(1.5), width=Inches(8.0))
    add_notes(s, "Mostrar el diagrama completo: es el DISEÑO del Data Mart, no código SQL — así lo pidió el "
                 "profesor (sem 9). Explicar el grano con un ejemplo: “Ate, 2024-07-04 10:00, PM2.5” es una fila.")


def slide_etl():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "8. Proceso ETL (Python)")
    s.shapes.add_picture(DIAG_FLUJO, Inches(0.7), Inches(1.4), width=Inches(11.93))
    tx = s.shapes.add_textbox(Inches(0.7), Inches(6.55), Inches(11.9), Inches(0.8))
    tf = tx.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = ("Flujo igual que la pizarra del profesor · etl_calidad_aire.py (runnable) · "
              "Log: 6 520 leídas → 49 rechazadas → 4 791 cargadas")
    r.font.size = Pt(17); r.font.italic = True; r.font.name = "Calibri"; r.font.color.rgb = AZUL
    add_notes(s, "Recorrer el flujo etapa por etapa igual que en la pizarra. En la demo en vivo basta correr "
                 "el .py: muestra el log al final con las 5 reglas aplicadas.")


def slide_demo():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "9. Datos cargados y demo en vivo")
    add_bullets(s, [
        ("Carpeta 3: 288 mediciones cargadas (4 estaciones × 24 horas × 3 contaminantes).", None),
        ("Demo en vivo — Python (la real):", [
            "cd 2_Ejecucion_ETL  →  python3 etl_calidad_aire.py",
            "Muestra el log: 6 520 leídas → 49 rechazadas (0.75 %) → 4 791 hechos cargados."]),
        ("Demo en vivo — SQL Server (respaldo):", [
            "99_limpiar.sql → 00_T2_completo.sql (crea BD, staging, modelo y carga la demo).",
            "03_demo_exposicion.sql por bloques: tablas, conteos, trazabilidad, PM10 vs ECA.",
            "OJO: el 02 nunca se ejecuta solo contra una BD con datos (da duplicados)."]),
    ], size=19)
    add_notes(s, "Para exponer, con el Python basta: muestra el log al final. El SQL es el respaldo si el profe "
                 "pide ver las tablas. Ensayar el orden 99 → 00 en casa antes del domingo.")


def slide_reglas():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "10. Reglas de calidad y validaciones")
    add_bullets(s, [
        ("Las 5 reglas aplicadas en el ETL:", [
            "RC-01 sin nulos en claves · RC-02 concentración ≥ 0 · RC-03 sin duplicados · "
            "RC-04 rangos físicos válidos · RC-05 la estación existe en Dim_Estacion.",
            "Cada rechazo se guarda con la regla violada y el valor encontrado."]),
        ("Evidencias (carpeta 4):", [
            "evidencia_ejecucion_etl.log — ejecución completa documentada.",
            "rechazos_calidad_muestra.csv — filas rechazadas con su motivo.",
            "49 rechazadas de 6 520 (0.75 %): 12 nulos, 9 imposibles, 13 duplicados, 10 fuera de rango, 5 estaciones inexistentes."]),
    ], size=19)
    add_notes(s, "Mencionar las 5 reglas por código: demuestra control de calidad real. Si el profe pregunta por "
                 "un rechazo, está la muestra en CSV con el motivo.")


def slide_trazabilidad():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "11. Trazabilidad: fuentes → Data Mart")
    add_bullets(s, [
        ("consulta_trazabilidad.sql: cada medición con sus 5 dimensiones.", None),
        ("El id_carga indica de qué ejecución del ETL vino cada fila.", None),
        ("Ningún dato es un número suelto: todo se rastrea hasta su estación, fecha, hora y contaminante de origen.", None),
        ("Ejemplo analítico (PA1): SMP, 2024-07-02 07:00, PM10 = 103.54 µg/m³ → “Insalubre para grupos sensibles” "
         "(supera el ECA de 100).", None),
    ], size=20)
    add_notes(s, "Ejecutar la consulta y mostrar que cada fila trae su contexto completo. El ejemplo del PM10 en "
                 "SMP demuestra que el modelo ya responde preguntas reales del T2.")


def slide_reparto():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "12. Reparto por integrante")
    add_bullets(s, [
        ("Integrante 1 — problema y fuentes:", [
            "SENAMHI: PM10 / PM2.5 / NO2 + meteorología; datos dispersos = el problema."]),
        ("Integrante 2 — arquitectura y modelo:", [
            "Flujo fuentes → staging → ETL → Data Mart; diagrama estrella, grano y medidas."]),
        ("Integrante 3 — ETL en vivo:", [
            "Diagrama de flujo + código Python + demo (log con las 5 reglas)."]),
        ("Preguntas que suele hacer el profe:", [
            "¿Por qué el hecho se borra primero? → sus FK bloquean el DROP.",
            "¿Qué es cada fila del hecho? → estación + hora + contaminante = una medición.",
            "¿De dónde salen los datos? → CSVs vía ETL Python con 5 reglas de calidad.",
            "¿Qué falta? → KPIs, OLAP, dashboard Power BI, Spark (entrega final)."]),
    ], size=19)
    add_notes(s, "Cada uno expone su bloque y responde su pregunta típica. Ajustar los nombres de quién dice qué "
                 "antes del domingo.")


def slide_riesgos():
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "13. Riesgos y limitaciones")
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
    s = prs.slides.add_slide(BLANK); add_title_bar(s, "14. Antes del domingo 25/10")
    add_bullets(s, [
        ("Descargar los CSV reales del SENAMHI y validar la estructura (adaptar_csv_real.py ya está listo).", None),
        ("Completar los apellidos de Fran y Angel en la portada.", None),
        ("Ensayar la demo en vivo: orden 99_limpiar → 00_T2_completo (y el .py aparte).", None),
        ("Ajustar el reparto: quién de los 3 dice cada bloque (diapositiva 12).", None),
        ("Fuera del T2 — corresponde a la final (semana 16): KPIs, OLAP, dashboard Power BI, Spark, diccionario de datos.", None),
    ], size=19)
    add_notes(s, "Dejar claro qué es T2 (hoy) y qué es final (semana 16). Los 4 pendientes de arriba son las "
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
slide_evidencias()
slide_fuentes()
slide_arquitectura()
slide_modelo()
slide_etl()
slide_demo()
slide_reglas()
slide_trazabilidad()
slide_reparto()
slide_riesgos()
slide_pendientes()
slide_cierre()

out = BASE + "/PPT_T2_Grupo4_Calidad_Aire_v2.pptx"
prs.save(out)
print("OK:", out)
