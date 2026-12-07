#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Construye Informe_T2_Grupo4_Calidad_Aire.docx (13 secciones del T2)."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

doc = Document()

# Estilos base
est = doc.styles["Normal"]
est.font.name = "Calibri"
est.font.size = Pt(11)
for i in range(1, 4):
    doc.styles[f"Heading {i}"].font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)

def h1(t): doc.add_heading(t, level=1)
def h2(t): doc.add_heading(t, level=2)
def p(t, bold=False, italic=False):
    par = doc.add_paragraph()
    run = par.add_run(t)
    run.bold = bold
    run.italic = italic
    return par
def bullets(items):
    for it in items:
        doc.add_paragraph(it, style="List Bullet")
def tabla(headers, rows):
    tb = doc.add_table(rows=1, cols=len(headers))
    tb.style = "Light Grid Accent 1"
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, htxt in enumerate(headers):
        c = tb.rows[0].cells[j]
        c.text = htxt
        for par in c.paragraphs:
            for r in par.runs:
                r.bold = True
                r.font.size = Pt(10)
    for row in rows:
        cells = tb.add_row().cells
        for j, val in enumerate(row):
            cells[j].text = str(val)
            for par in cells[j].paragraphs:
                for r in par.runs:
                    r.font.size = Pt(10)
    doc.add_paragraph()
    return tb

# ================= 1. PORTADA =================
for _ in range(4):
    doc.add_paragraph()
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("UNIVERSIDAD PRIVADA DEL NORTE"); r.bold = True; r.font.size = Pt(16)
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Facultad de Ingeniería de Sistemas Computacionales"); r.font.size = Pt(12)
for _ in range(2):
    doc.add_paragraph()
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("PROYECTO INTEGRAL DE INTELIGENCIA DE NEGOCIOS Y ANALÍTICA DE DATOS"); r.bold = True; r.font.size = Pt(14)
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Informe de Avance – Evaluación T2 (Semana 10)"); r.bold = True; r.font.size = Pt(13)
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Caso 8: Inteligencia de negocios para el análisis de calidad del aire en Lima Metropolitana"); r.italic = True; r.font.size = Pt(12)
for _ in range(2):
    doc.add_paragraph()
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Grupo 4"); r.bold = True; r.font.size = Pt(13)
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
t.add_run("Integrantes:\n• Justin Valentino Blas Condor\n• Fran [apellido pendiente]\n• Angel [apellido pendiente]").font.size = Pt(12)
for _ in range(2):
    doc.add_paragraph()
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
t.add_run("Curso: Base de Datos Avanzadas y Big Data (2026-2)\nDocente: Dr. Eric Gustavo Coronel Castillo").font.size = Pt(12)
for _ in range(3):
    doc.add_paragraph()
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Lima, octubre de 2026"); r.font.size = Pt(12)
doc.add_page_break()

# ================= 2. CONTEXTO Y PROBLEMA =================
h1("2. Contexto y formulación del problema")
h2("2.1 Contexto")
p("La organización responsable del seguimiento ambiental en Lima Metropolitana necesita analizar el "
  "comportamiento de los contaminantes atmosféricos y estudiar cómo cambian según el lugar y el tiempo. "
  "El Servicio Nacional de Meteorología e Hidrología del Perú (SENAMHI) realiza la vigilancia de la calidad "
  "del aire en el Área Metropolitana de Lima y Callao (AMLC) a través de la Red de Monitoreo Automático de "
  "la Calidad del Aire (REMCA), que registra concentraciones horarias de contaminantes como PM10 (material "
  "particulado menor a 10 micras), PM2.5 (menor a 2.5 micras) y NO2 (dióxido de nitrógeno), además de variables "
  "meteorológicas (temperatura, humedad relativa y precipitación) en estaciones automáticas distribuidas en "
  "Lima Norte, Lima Centro, Lima Este y Lima Sur.")
p("Actualmente los datos existen pero se encuentran dispersos en archivos separados con estructuras diferentes "
  "y presentan registros incompletos. Los responsables del monitoreo ambiental, las autoridades ambientales y los "
  "planificadores territoriales no cuentan con una herramienta que integre estas fuentes y les permita identificar "
  "periodos y lugares con comportamientos relevantes, comparar contaminantes y estudiar su relación con las "
  "condiciones ambientales.")
h2("2.2 Formulación del problema")
p("¿Cómo integrar las fuentes de monitoreo de contaminantes y variables meteorológicas del SENAMHI en una "
  "solución de inteligencia de negocios que permita analizar la calidad del aire de Lima Metropolitana por "
  "estación, periodo y contaminante, considerando que los datos tienen estructuras diferentes, registros "
  "incompletos y estaciones con coberturas temporales distintas?", bold=False)

# ================= 3. OBJETIVOS =================
h1("3. Objetivo general y objetivos específicos")
h2("3.1 Objetivo general")
p("Diseñar e implementar un Data Mart con su proceso ETL que integre los datos de contaminantes atmosféricos y "
  "variables meteorológicas del SENAMHI, para analizar la calidad del aire de Lima Metropolitana por estación, "
  "tiempo y contaminante, como base de la solución de inteligencia de negocios del proyecto.")
h2("3.2 Objetivos específicos")
bullets([
    "Identificar, describir y diagnosticar las dos fuentes oficiales de datos (contaminantes y meteorología) del SENAMHI.",
    "Diseñar el modelo dimensional (esquema estrella) con la tabla de hechos de mediciones y sus dimensiones, definiendo grano, medidas y granularidad.",
    "Implementar el proceso ETL con reglas de calidad de datos documentadas y evidencias de ejecución.",
    "Garantizar la trazabilidad desde las fuentes hasta las tablas de hechos y dimensiones.",
    "Identificar los problemas, riesgos y limitaciones del proceso para corregirlos antes de la versión final.",
])

# ================= 4. PREGUNTAS ANALÍTICAS =================
h1("4. Preguntas analíticas y decisiones que se busca apoyar")
h2("4.1 Preguntas analíticas")
bullets([
    "PA1. ¿Qué estaciones superan con mayor frecuencia los Estándares de Calidad Ambiental (ECA) de aire para PM10, PM2.5 y NO2?",
    "PA2. ¿Cómo varía la concentración de cada contaminante según la hora del día y el día de la semana?",
    "PA3. ¿Qué zonas de Lima (Norte, Centro, Este, Sur) presentan los niveles más críticos de contaminación?",
    "PA4. ¿Existe relación entre las condiciones meteorológicas (temperatura, humedad, lluvia) y los niveles de contaminantes?",
    "PA5. ¿En qué periodos (meses/turnos del día) se concentran los episodios de calidad del aire insalubre?",
    "PA6. ¿Las estaciones de monitoreo y los periodos disponibles permiten una integración válida entre ambas fuentes?",
])
h2("4.2 Decisiones que se busca apoyar")
bullets([
    "Priorizar las zonas y estaciones que requieren medidas de control de emisiones.",
    "Definir horarios de alerta preventiva a la población en episodios críticos.",
    "Planificar la ampliación o reubicación de estaciones de monitoreo.",
    "Sustentar informes técnicos ante autoridades ambientales con evidencia trazable.",
])

# ================= 5. FUENTES DE DATOS =================
h1("5. Descripción, procedencia y diagnóstico de las fuentes de datos")
h2("5.1 Fuente 1: Monitoreo de los contaminantes del aire en Lima Metropolitana")
bullets([
    "Entidad responsable: Servicio Nacional de Meteorología e Hidrología del Perú (SENAMHI).",
    "Plataforma: Plataforma Nacional de Datos Abiertos del Estado Peruano (datosabiertos.gob.pe).",
    "Contenido: datos horarios validados de PM10, PM2.5 y NO2, además de información de las estaciones de monitoreo de la red REMCA.",
    "Cobertura: estaciones de Lima Metropolitana (Ate, San Borja, Campo de Marte, Santa Anita, Villa María del Triunfo, Huachipa, San Juan de Lurigancho, San Martín de Porres, Carabayllo, Puente Piedra); registros históricos desde 2010.",
    "Formato: archivos CSV (el dataset publicado contiene 6 archivos CSV).",
    "Variables principales: código de estación, fecha, hora, contaminante, concentración (µg/m3).",
    "Restricciones de uso: datos públicos de libre uso citando la fuente; no contienen datos personales.",
])
h2("5.2 Fuente 2: Variables meteorológicas de las estaciones automáticas")
bullets([
    "Entidad responsable: SENAMHI.",
    "Plataforma: Plataforma Nacional de Datos Abiertos del Estado Peruano.",
    "Contenido: datos de estación y variables meteorológicas: fecha, hora, temperatura (°C), humedad relativa (%) y precipitación (mm).",
    "Cobertura: estaciones automáticas de intercambio internacional; series horarias.",
    "Formato: archivos CSV.",
    "Variables principales: código de estación, fecha, hora, temperatura, humedad relativa, precipitación.",
    "Consideración particular del caso: se debe comprobar si las estaciones, lugares y periodos permiten una integración válida; si no existe correspondencia suficiente, se documenta la limitación en lugar de forzar la relación (ver sección 11).",
])
h2("5.3 Diagnóstico de calidad de datos")
p("Antes de utilizar los datos se aplicó un diagnóstico inicial sobre una muestra representativa con la estructura "
  "real de ambas fuentes (7 días, 10 estaciones, frecuencia horaria: 4 825 registros de contaminantes y 1 695 "
  "registros meteorológicos). Se encontraron los siguientes problemas, típicos de las fuentes reales:")
tabla(["Problema detectado", "Evidencia", "Tratamiento en el ETL"],
      [["Registros incompletos (nulos en claves)", "12 filas sin estación o fecha",
        "Rechazo con regla RC-01; se registran en la tabla de rechazos"],
       ["Valores físicamente imposibles", "9 concentraciones negativas; 10 filas con humedad >100 % o temperatura >45 °C",
        "Rechazo con reglas RC-02 y RC-04"],
       ["Duplicados", "13 filas con la misma (estación, fecha, hora, contaminante)",
        "Se conserva la primera ocurrencia; el resto se rechaza con RC-03"],
       ["Códigos de estación inexistentes", "5 filas con código 'XXX'",
        "Rechazo con RC-05 (integridad referencial contra Dim_Estacion)"],
       ["Huecos de completitud", "~5 % de horas sin registro en algunas estaciones",
        "Se documenta como limitación; no se inventan datos (sección 11)"]])
p("Total: 49 filas rechazadas de 6 520 leídas (0.75 %). El detalle de cada rechazo queda registrado en la tabla "
  "stg.Rechazos_Calidad y en el archivo 03_evidencias/rechazos_calidad_muestra.csv.", italic=True)

# ================= 6. ARQUITECTURA =================
h1("6. Arquitectura inicial de la solución")
p("La arquitectura sigue el flujo clásico de una solución de inteligencia de negocios con área de staging:")
bullets([
    "FUENTES: F1 Contaminantes SENAMHI (CSV) y F2 Meteorología SENAMHI (CSV).",
    "STAGING: tablas stg.Contaminantes_Crudo y stg.Meteorologia_Crudo; conservan los datos tal como llegan, sin transformar.",
    "ETL: proceso en Python que ejecuta extracción, validación (RC-01 a RC-05), transformación e integración; los rechazos se guardan en stg.Rechazos_Calidad y cada ejecución en stg.Bitacora_Carga.",
    "DATA MART: esquema estrella en SQL Server (base de datos DM_Calidad_Aire_Lima): 5 dimensiones + tabla de hechos Fact_Medicion_Calidad_Aire.",
    "CONSUMO ANALÍTICO (fase final, fuera del alcance del T2): indicadores, análisis OLAP y dashboard en Power BI Desktop.",
])
p("Decisión de integración: ambas fuentes se unen por la clave natural (código de estación, fecha, hora). Las "
  "variables meteorológicas tienen grano estación-hora y los contaminantes grano estación-hora-contaminante; la "
  "integración se resuelve en la tabla de hechos (ver sección 8).", italic=True)

# ================= 7. DISEÑO LÓGICO Y FÍSICO =================
h1("7. Diseño lógico y físico del Data Warehouse / Data Mart")
h2("7.1 Diseño lógico")
p("Se adopta un Data Mart con esquema estrella (una sola tabla de hechos rodeada de dimensiones desnormalizadas), "
  "porque el análisis es temático (calidad del aire), las consultas son agregadas por tiempo/estación/contaminante "
  "y el esquema estrella ofrece el mejor rendimiento y simplicidad para el consumo analítico futuro.")
h2("7.2 Diseño físico (SQL Server)")
bullets([
    "Base de datos: DM_Calidad_Aire_Lima.",
    "Esquema stg: tablas de staging, bitácora de cargas y rechazos de calidad.",
    "Esquema dbo: 5 dimensiones y 1 tabla de hechos (detalle en la sección 8).",
    "Claves subrogadas autoincrementales en dimensiones (INT IDENTITY), excepto Dim_Tiempo cuya clave es inteligente con formato AAAAMMDDHH.",
    "Restricciones: claves primarias y foráneas en todas las tablas; CHECK de concentración no negativa en el hecho.",
    "Índices no agrupados en (id_tiempo, id_estacion) e id_contaminante para las consultas analíticas típicas.",
])
p("El script completo de creación está en el archivo 01_modelo_dimensional.sql.", italic=True)

# ================= 8. MODELO DIMENSIONAL =================
h1("8. Modelo dimensional: tabla de hechos, dimensiones, medidas, granularidad, claves y relaciones")
h2("8.1 Grano de la tabla de hechos")
p("Fact_Medicion_Calidad_Aire: UNA fila representa LA MEDICIÓN DE UN CONTAMINANTE EN UNA ESTACIÓN DURANTE UNA HORA "
  "ESPECÍFICA. Ejemplo: estación ATE, 2024-07-04 10:00, contaminante PM2.5 → una fila.", bold=True)
h2("8.2 Dimensiones (5)")
tabla(["Dimensión", "Clave", "Atributos principales", "Aporte al análisis"],
      [["Dim_Tiempo", "id_tiempo (AAAAMMDDHH)",
        "fecha, hora, día, mes, año, día de semana, es_fin_semana, turno (Madrugada/Mañana/Tarde/Noche)",
        "Análisis temporal: picos por hora, comparación días laborables vs. fin de semana"],
       ["Dim_Estacion", "id_estacion (subrogada)",
        "código (ATE, SBJ, CDM…), nombre, distrito, zona (Lima Norte/Centro/Este/Sur)",
        "Comparación territorial entre estaciones y zonas"],
       ["Dim_Contaminante", "id_contaminante (subrogada)",
        "código (PM10, PM2.5, NO2), tipo (particulado/gaseoso), ECA de referencia",
        "Comparación entre contaminantes"],
       ["Dim_Categoria_Calidad", "id_categoria (subrogada)",
        "categoría (Buena/Moderada/Insalubre para grupos sensibles/Insalubre), rangos en µg/m3 por contaminante",
        "Conteo de excedencias y episodios críticos"],
       ["Dim_Condicion_Meteorologica", "id_condicion (subrogada)",
        "bandas de temperatura, humedad y lluvia",
        "Relación contaminación vs. condiciones ambientales (PA4)"]])
h2("8.3 Medidas")
bullets([
    "concentracion (DECIMAL(10,2), µg/m3): medida principal del hecho; es aditiva mediante promedios ponderados.",
    "temperatura (°C), humedad_relativa (%), precipitacion (mm): medidas de contexto con grano estación-hora. Se repiten por contaminante dentro de la misma hora de forma intencional y documentada: permite correlacionar concentración vs. meteorología sin joins adicionales.",
])
h2("8.4 Relaciones")
p("La tabla de hechos se relaciona con cada dimensión por clave foránea (id_tiempo, id_estacion, id_contaminante, "
  "id_categoria, id_condicion). La clave primaria del hecho es compuesta: (id_tiempo, id_estacion, id_contaminante), "
  "lo que impide físicamente los duplicados (regla RC-03 a nivel de base de datos).")

# ================= 9. METODOLOGÍA =================
h1("9. Metodología o enfoque de diseño adoptado y justificación")
p("Se adoptó la metodología Kimball (enfoque bottom-up) con modelado dimensional en esquema estrella, por las "
  "siguientes razones:")
bullets([
    "El proyecto es temático y acotado (un Data Mart de calidad del aire), no un Data Warehouse corporativo: Kimball recomienda empezar por los procesos de negocio.",
    "El esquema estrella es el más simple de implementar, entender y consultar para el equipo, y es el que mejor responde a las preguntas analíticas agregadas (promedios por hora, conteos por categoría).",
    "Las dimensiones son estables (estaciones, contaminantes, tiempo) y se cargan una vez; los hechos crecen por hora: encaja con la estrategia de carga incremental de Kimball.",
    "La trazabilidad fuente → staging → dimensión/hecho queda explícita, como exige la guía del proyecto.",
])
p("Alternativa descartada: el esquema copo de nieve (normalizar Dim_Estacion en distrito/zona) se descartó porque "
  "añade joins sin beneficio analítico para el volumen manejado.", italic=True)

# ================= 10. ETL =================
h1("10. Proceso ETL: flujo, extracción, validación, transformaciones, integración, reglas de calidad, carga y evidencias")
h2("10.1 Flujo del proceso")
bullets([
    "1. EXTRACCIÓN: lectura de los CSV de ambas fuentes (pandas/csv de Python).",
    "2. STAGING: carga cruda en stg.Contaminantes_Crudo y stg.Meteorologia_Crudo, registrando el número de fila de origen y el id de carga.",
    "3. VALIDACIÓN: aplicación de las reglas RC-01 a RC-05; cada fila rechazada se guarda en stg.Rechazos_Calidad con la regla violada y el valor encontrado.",
    "4. TRANSFORMACIÓN: normalización de códigos de estación a mayúsculas, conversión de fecha/hora a clave id_tiempo (AAAAMMDDHH), derivación de la categoría de calidad según umbrales por contaminante y de la condición meteorológica por bandas.",
    "5. INTEGRACIÓN: join por (código estación, fecha, hora) entre contaminantes y meteorología; si una hora no tiene dato meteorológico, se registra la condición 'No registrado' en lugar de forzar la relación.",
    "6. CARGA: dimensiones primero (maestros precargados + Dim_Tiempo generada de las horas presentes) y luego los hechos; la PK compuesta del hecho garantiza que no entren duplicados.",
    "7. BITÁCORA: cada ejecución se registra en stg.Bitacora_Carga con filas leídas, rechazadas, cargadas y estado.",
])
h2("10.2 Reglas de calidad aplicadas")
tabla(["Regla", "Descripción", "Filas rechazadas (evidencia)"],
      [["RC-01", "Sin nulos en claves (estación, fecha, hora, contaminante)", "12"],
       ["RC-02", "Concentración >= 0 (valor físicamente imposible si es negativo)", "9"],
       ["RC-03", "Sin duplicados en (estación, fecha, hora, contaminante)", "13"],
       ["RC-04", "Rangos físicos válidos: temp. -10..45 °C, humedad 0..100 %, hora 0..23", "10"],
       ["RC-05", "Integridad referencial: la estación existe en Dim_Estacion", "5"]])
h2("10.3 Evidencias de ejecución")
bullets([
    "Script ETL: 02_etl/etl_calidad_aire.py (runnable: python3 etl_calidad_aire.py).",
    "Log de ejecución: 03_evidencias/evidencia_ejecucion_etl.log — 6 520 filas leídas, 49 rechazadas (0.75 %), 4 791 hechos cargados, estado OK_CON_RECHAZOS.",
    "Muestra de rechazos: 03_evidencias/rechazos_calidad_muestra.csv.",
    "Dimensiones pobladas: Dim_Tiempo 168 horas, Dim_Estacion 10, Dim_Contaminante 3, Dim_Categoria 12, Dim_Condicion 9.",
    "Trazabilidad de ejemplo: estación SMP, 2024-07-02 07:00, PM10 = 103.54 µg/m3 → categoría 'Insalubre para grupos sensibles' (supera el ECA de 100).",
])
p("Nota: en el laboratorio el destino es SQL Server (script 01_modelo_dimensional.sql, T-SQL). Para la demostración "
  "del T2 el ETL se ejecutó sobre SQLite con el mismo modelo lógico; el esquema, las reglas y el flujo no cambian.", italic=True)

# ================= 11. PROBLEMAS / RIESGOS =================
h1("11. Principales problemas, riesgos o limitaciones identificados")
bullets([
    "Correspondencia entre fuentes (consideración particular del caso 8): las estaciones de monitoreo de contaminantes y las estaciones meteorológicas automáticas no son necesariamente las mismas ni cubren los mismos periodos. En la muestra, algunas horas de contaminantes no tienen contraparte meteorológica; se documentó con la condición 'No registrado' en lugar de forzar la relación.",
    "Registros incompletos: ~5 % de horas sin medición en algunas estaciones; no se imputaron datos para no distorsionar el análisis.",
    "Cobertura temporal: el dataset abierto publicado llega hasta 2020 en su versión documental; antes de la versión final se verificará la vigencia de los archivos en datosabiertos.gob.pe (fecha de verificación de la guía: 29 de agosto de 2026) y se informará al docente si alguna fuente cambió.",
    "Riesgo de interpretación: una asociación entre meteorología y contaminación no debe presentarse como causalidad si los datos no lo demuestran (regla común de los casos).",
    "Privacidad: las fuentes no contienen datos personales; aun así, no se publicará información sensible en repositorios ni anexos.",
])

# ================= 12. TRABAJO PENDIENTE =================
h1("12. Trabajo pendiente para la versión final")
p("Conforme a la guía del proyecto, los siguientes componentes corresponden a la Evaluación Final (semana 16) y no "
  "forman parte del T2:")
bullets([
    "Definición de 5 a 8 indicadores y KPI vinculados a las preguntas analíticas (PA1–PA6).",
    "Análisis OLAP: al menos 4 escenarios analíticos (filtros, agrupaciones, comparación temporal y por zonas).",
    "Dashboard en Microsoft Power BI Desktop (mínimo 2 páginas) consumiendo el Data Mart; archivo .pbix como evidencia.",
    "Diccionario de datos y documentación de metadatos.",
    "Controles de seguridad y privacidad propuestos para la solución.",
    "Extensión analítica complementaria con Apache Spark (DataFrames + SparkSQL, mínimo 3 consultas).",
    "Entre 3 y 5 hallazgos sustentados en evidencia, con conclusiones y recomendaciones.",
    "Corrección de las observaciones recibidas en la sustentación del T2.",
])

# ================= 13. REFERENCIAS =================
h1("13. Referencias y fuentes de datos utilizadas")
bullets([
    "SENAMHI – Monitoreo de los contaminantes del aire en Lima Metropolitana. Plataforma Nacional de Datos Abiertos del Estado Peruano (datosabiertos.gob.pe).",
    "SENAMHI – Variables meteorológicas de las estaciones automáticas de intercambio internacional. Plataforma Nacional de Datos Abiertos del Estado Peruano.",
    "Guía del Proyecto Integral de Inteligencia de Negocios y Analítica de Datos (UPN 2026-2), Dr. Eric Gustavo Coronel Castillo.",
    "Documento de Casos Narrativos del proyecto (Caso 8: calidad del aire).",
    "D.S. N.° 003-2017-MINAM – Estándares de Calidad Ambiental (ECA) para Aire: PM10 100 µg/m3 (24 h), PM2.5 50 µg/m3 (24 h), NO2 200 µg/m3 (1 h).",
    "SENAMHI – Boletines de vigilancia de la calidad del aire en el AMLC (2025–2026).",
    "Kimball, R. & Ross, M. – The Data Warehouse Toolkit (modelado dimensional, esquema estrella).",
])

doc.save("/home/hatch/workspace/t2-base-datos-grupo4/Informe_T2_Grupo4_Calidad_Aire.docx")
print("OK: Informe_T2_Grupo4_Calidad_Aire.docx generado")
