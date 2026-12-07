#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera dashboard.html autocontenido (gráficos incrustados en base64)."""
import base64
import csv
import os

BASE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(BASE, "charts")

rows = list(csv.DictReader(open(os.path.join(BASE, "kpi_resultados.csv"), encoding="utf-8")))


def get(kpi):
    return [(r["dimension"], r["valor"]) for r in rows if r["kpi"] == kpi]


def img(name):
    with open(os.path.join(CH, name), "rb") as fh:
        return "data:image/png;base64," + base64.b64encode(fh.read()).decode()


pct = dict(get("pct_sobre_ECA"))
top = get("horas_insalubre_GS")
html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<title>Dashboard — Calidad del aire en Lima | Grupo 4, Caso 8</title>
<style>
body{{font-family:Arial,Helvetica,sans-serif;margin:0;background:#f2f5f8;color:#222}}
header{{background:#0B3D66;color:#fff;padding:24px 32px}}
header h1{{margin:0;font-size:26px}} header p{{margin:6px 0 0;opacity:.9}}
main{{max-width:1000px;margin:0 auto;padding:24px}}
.card{{background:#fff;border-radius:10px;padding:20px;margin-bottom:20px;
box-shadow:0 2px 8px rgba(0,0,0,.08)}}
h2{{color:#0B3D66;margin-top:0}}
.kpis{{display:flex;gap:16px;flex-wrap:wrap}}
.kpi{{flex:1;min-width:180px;background:#0B3D66;color:#fff;border-radius:10px;padding:16px}}
.kpi b{{font-size:30px;display:block}} .kpi span{{font-size:13px;opacity:.9}}
img.chart{{width:100%;border-radius:8px}}
table{{border-collapse:collapse;width:100%}} td,th{{border:1px solid #ddd;padding:8px;text-align:left}}
th{{background:#0B3D66;color:#fff}}
.note{{background:#FFF4D6;border-left:5px solid #E8B93E;padding:12px 16px;border-radius:6px}}
footer{{text-align:center;color:#666;font-size:13px;padding:16px}}
</style></head><body>
<header><h1>Dashboard — Calidad del aire en Lima Metropolitana</h1>
<p>Base de Datos Avanzadas y Big Data · UPN 2026-2 · Grupo 4, Caso 8 · Fuentes: SENAMHI (estructura) ·
Periodo: 01–07 de julio de 2024 · 4 791 mediciones válidas de 6 520 leídas</p></header>
<main>
<div class="kpis">
<div class="kpi"><b>8,45%</b><span>de las 4 791 horas superan el ECA (405 horas)</span></div>
<div class="kpi"><b>16,22%</b><span>PM10 sobre el ECA — el contaminante crítico</span></div>
<div class="kpi"><b>57 h</b><span>“Insalubre para grupos sensibles” en ATE y SJL</span></div>
<div class="kpi"><b>0%</b><span>NO2 sobre el ECA (máx. 125,26 de 200 µg/m³)</span></div>
</div>

<div class="card"><h2>1. ¿Qué contaminante supera más el ECA?</h2>
<p>PM10: {pct.get('PM10')}% de sus horas sobre el ECA (259 de 1 597). PM2.5: {pct.get('PM2.5')}%
(146 de 1 590). NO2: {pct.get('NO2')}% (0 de 1 604). El problema es el material particulado, no el NO2.</p>
<img class="chart" src="{img('01_pct_sobre_eca_contaminante.png')}"></div>

<div class="card"><h2>2. ¿Qué estaciones están peor?</h2>
<p>ATE y San Juan de Lurigancho (SJL) empatan con 57 horas “Insalubre para grupos sensibles”,
seguidas de Campo de Marte (47), Carabayllo (42) y San Martín de Porres (40). Santa Anita (25)
y Villa María del Triunfo (27) son las menos afectadas.</p>
<img class="chart" src="{img('02_horas_insalubre_estacion.png')}"></div>

<div class="card"><h2>3. ¿Cuándo se supera el ECA?</h2>
<p>En la <b>mañana</b> (211 horas sobre ECA) y en la <b>noche</b> (189). En la tarde solo 5 y en la
madrugada 0. El PM10 promedia 88,67 µg/m³ en la mañana y 87,14 en la noche, frente a 42,23 en
la madrugada: el patrón coincide con el tráfico y la actividad diurna.</p>
<img class="chart" src="{img('03_promedio_por_turno.png')}"></div>

<div class="card"><h2>4. ¿Cómo varía por día?</h2>
<p>El PM10 promedio diario se mantiene entre 67,52 y 74,56 µg/m³ toda la semana, sin un día
atípico. El peor día fue el 03/07/2024, con 73 horas sobre el ECA (de los tres contaminantes).</p>
<img class="chart" src="{img('04_pm10_promedio_diario.png')}"></div>

<div class="card"><h2>5. Distribución por categoría</h2>
<p>Ninguna hora llega a la categoría “Insalubre” (la más grave): el máximo de PM10 fue 161,27 µg/m³,
por debajo del límite de 254. Todo lo que supera el ECA queda en “Insalubre para grupos sensibles”.</p>
<img class="chart" src="{img('05_distribucion_categoria.png')}"></div>

<div class="card"><h2>6. Contexto meteorológico</h2>
<p>La semana fue templada y húmeda en todas las estaciones (21–22 °C, 77–80 % de humedad,
precipitación casi nula, 0,05–0,13 mm de media). La meteorología de la demo es de <b>muestra</b>:
el portal del SENAMHI no ofrece descargas para las 10 estaciones REMCA (verificado 18/10/2026),
por lo que estos valores describen el contexto de la muestra y no se usan para afirmar
causas de la contaminación.</p>
<table><tr><th>Estación</th><th>Temp. media</th><th>Humedad media</th><th>Precip. media</th></tr>
<tr><td>ATE</td><td>21,05 °C</td><td>77,95 %</td><td>0,13 mm</td></tr>
<tr><td>SJL</td><td>21,28 °C</td><td>79,50 %</td><td>0,07 mm</td></tr>
<tr><td>CDM</td><td>21,56 °C</td><td>77,86 %</td><td>0,11 mm</td></tr>
<tr><td>SMP</td><td>21,61 °C</td><td>77,00 %</td><td>0,08 mm</td></tr>
</table><p style="font-size:13px;color:#666">Medias calculadas sobre los hechos con meteorología
(KPI-7, compute_kpi.py). La tabla completa está en kpi_resultados.csv.</p></div>

<div class="note"><b>Advertencia de uso:</b> todos los números de este dashboard provienen de la BD demo
del T2 (datos de muestra con la estructura real del SENAMHI, semana 01–07/07/2024). No son
mediciones oficiales en tiempo real ni representan todo Lima ni todo el año. La trazabilidad
completa está en VERIFICACION_FINAL.md.</div>
</main>
<footer>Grupo 4: Ángel S. Anccori Quincho · Justin V. Blas Condor · Misael D. Melgar Galvez ·
Gabriel O. Pacheco Toribio · Fran F. Elías Vera Campos · Docente: Dr. Eric Gustavo Coronel Castillo</footer>
</body></html>
"""
with open(os.path.join(BASE, "dashboard.html"), "w", encoding="utf-8") as fh:
    fh.write(html)
print("dashboard.html generado:", len(html), "caracteres")
