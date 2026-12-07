#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera los gráficos del dashboard a partir de kpi_resultados.csv (datos reales)."""
import csv
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(BASE, "charts")
os.makedirs(CH, exist_ok=True)

rows = list(csv.DictReader(open(os.path.join(BASE, "kpi_resultados.csv"), encoding="utf-8")))


def get(kpi):
    return [(r["dimension"], float(r["valor"])) for r in rows if r["kpi"] == kpi]


plt.rcParams.update({"font.size": 10, "figure.dpi": 150})
AZUL, TURQ, GRIS = "#0B3D66", "#1B9AAA", "#6B7A8F"

# 1. % sobre ECA por contaminante
d = dict(get("pct_sobre_ECA"))
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar(d.keys(), d.values(), color=[AZUL, TURQ, GRIS])
ax.set_ylabel("% de horas sobre el ECA")
ax.set_title("% de horas sobre el ECA, por contaminante (01–07 jul 2024)")
for i, v in enumerate(d.values()):
    ax.text(i, v + 0.4, f"{v}%", ha="center", fontweight="bold")
ax.set_ylim(0, 19)
fig.tight_layout(); fig.savefig(f"{CH}/01_pct_sobre_eca_contaminante.png"); plt.close(fig)

# 2. Horas Insalubre GS por estación
d = dict(get("horas_insalubre_GS"))
d = dict(sorted(d.items(), key=lambda x: -x[1]))
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.barh(list(d.keys())[::-1], list(d.values())[::-1], color=AZUL)
ax.set_xlabel("Horas 'Insalubre para grupos sensibles'")
ax.set_title("Horas 'Insalubre para grupos sensibles' por estación")
for i, v in enumerate(list(d.values())[::-1]):
    ax.text(v + 1, i, str(int(v)), va="center")
ax.set_xlim(0, 65)
fig.tight_layout(); fig.savefig(f"{CH}/02_horas_insalubre_estacion.png"); plt.close(fig)

# 3. Promedio por turno (PM10, PM2.5, NO2) — agrupado
turnos = ["Madrugada", "Mañana", "Tarde", "Noche"]
data = {}
for r in rows:
    if r["kpi"] == "promedio_por_turno":
        turno, cont = r["dimension"].split(" | ")
        data.setdefault(cont, {})[turno] = float(r["valor"])
import numpy as np
x = np.arange(len(turnos)); w = 0.25
fig, ax = plt.subplots(figsize=(8, 4.5))
for i, cont in enumerate(["PM10", "PM2.5", "NO2"]):
    ax.bar(x + (i - 1) * w, [data[cont][t] for t in turnos], w, label=cont)
ax.set_xticks(x); ax.set_xticklabels(turnos)
ax.set_ylabel("Concentración promedio (µg/m³)")
ax.set_title("Concentración promedio por turno y contaminante")
ax.legend()
fig.tight_layout(); fig.savefig(f"{CH}/03_promedio_por_turno.png"); plt.close(fig)

# 4. Promedio diario PM10
d = {}
for r in rows:
    if r["kpi"] == "promedio_por_dia":
        fecha, cont = r["dimension"].split(" | ")
        if cont == "PM10":
            d[fecha] = float(r["valor"])
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(list(d.keys()), list(d.values()), marker="o", color=AZUL)
ax.axhline(100, color="red", linestyle="--", label="ECA PM10 = 100")
ax.set_ylabel("PM10 promedio (µg/m³)")
ax.set_title("PM10 promedio diario (01–07 jul 2024)")
ax.legend(); plt.xticks(rotation=30)
fig.tight_layout(); fig.savefig(f"{CH}/04_pm10_promedio_diario.png"); plt.close(fig)

# 5. Distribución por categoría (apilado por contaminante)
cats = ["Buena", "Moderada", "Insalubre para grupos sensibles"]
data = {}
for r in rows:
    if r["kpi"] == "horas_por_categoria":
        cont, cat = r["dimension"].split(" | ")
        data.setdefault(cont, {})[cat] = float(r["valor"])
fig, ax = plt.subplots(figsize=(7, 4.5))
bottom = np.zeros(3)
cols = {"Buena": "#2E9E6B", "Moderada": "#E8B93E",
        "Insalubre para grupos sensibles": "#C0392B"}
for cat in cats:
    vals = [data[c].get(cat, 0) for c in ["PM10", "PM2.5", "NO2"]]
    ax.bar(["PM10", "PM2.5", "NO2"], vals, bottom=bottom, label=cat, color=cols[cat])
    bottom += np.array(vals)
ax.set_ylabel("Horas")
ax.set_title("Distribución de horas por categoría y contaminante")
ax.legend()
fig.tight_layout(); fig.savefig(f"{CH}/05_distribucion_categoria.png"); plt.close(fig)

print("Gráficos generados en", CH)
for f in sorted(os.listdir(CH)):
    print(" -", f)
