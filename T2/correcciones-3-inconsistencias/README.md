# Corrección de las 3 inconsistencias del T2 de Base de datos

Fecha: 2026-10-25 (después de la exposición del domingo 25/10).
Originales SIN tocar: `01_Modelo_Dimensional.ipynb` y `02_ETL_Carga.ipynb` en la carpeta padre.
Estas copias son solo anotaciones: **no cambia ningún cálculo ni ningún conteo** (siguen 4,791 válidas / 34 rechazadas en el notebook 02).

## 1. Notebook 01 decía 288 mediciones → ahora 4,791
Celda 9 (Resumen del modelo): "La carga de datos (4,791 mediciones válidas)...".
Nota añadida: 4,825 leídas − 34 rechazadas en el notebook 02 (F1); el total del proyecto es 49 sumando las 15 de F2.

## 2. Notebook 02 listaba 5 reglas pero el código solo aplica 4
Celda 3 (tabla de reglas): la fila RC-04 ahora dice que se valida en el script completo `etl_calidad_aire.py` con F2 (meteorología).
Nota añadida: en este notebook se aplican RC-01, RC-02, RC-03 y RC-05 sobre F1 (34 rechazadas: 7 + 9 + 13 + 5).

## 3. La función `categoria` está, pero la carga deja valores fijos
Celda 9 (carga): comentario añadido al inicio del código explicando que `id_categoria=2`, `id_condicion=2`, 16.5 °C y 78 % son valores fijos de la demo, y que el cruce real con F2 vive en `02_etl/etl_calidad_aire.py` (`categoria_para()` por ECA y `condicion_para()` por estación-fecha-hora).

## Cómo usarlo (para la T3, no para hoy)
Cuando quieras, reemplaza los dos notebooks originales por estas copias corregidas (mismo nombre, sin `_CORREGIDO`) y vuelve a correrlos para confirmar que dan los mismos números. No hace falta para el T2: hoy solo era exposición, sin subida de archivos.
