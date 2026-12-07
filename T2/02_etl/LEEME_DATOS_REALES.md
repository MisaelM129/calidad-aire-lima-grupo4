# Datos reales del SENAMHI (verificado 2026-10-18)

## Fuente 1: contaminantes (CSV real disponible)

**Dataset:** "Monitoreo de los contaminantes del aire en Lima Metropolitana"
(SENAMHI, Plataforma Nacional de Datos Abiertos).

**Descarga directa (verificada el 2026-10-18):**

https://www.datosabiertos.gob.pe/sites/default/files/Monitoreo%20de%20los%20contaminantes%20del%20aire%20en%20Lima%20Metropolitana%20-%20%5BServicio%20Nacional%20de%20Meteorolog%C3%ADa%20e%20Hidrolog%C3%ADa%20del%20Per%C3%BA%20-%20SENAMHI%5D_1.csv

- Tamaño: 65.33 MB · formato CSV · actualización mensual
- Última modificación del dataset: 2025-09-08 (recurso con timestamp jul 2024)
- Estructura (según diccionario de datos): datos de la estación
  (nombre, latitud, longitud, altitud, departamento, provincia, distrito, ubigeo)
  + **fecha, hora, PM10, PM2.5, NO2** (una fila = estación + fecha + hora).

## Cómo usarlos con el ETL

El CSV real viene en formato **ancho** (PM10/PM2.5/NO2 como columnas);
el ETL espera formato **largo**. El script `adaptar_csv_real.py` hace la
conversión (detecta separador `,`/`;`, encoding, formatos de fecha
AAAA-MM-DD, DD/MM/AAAA o AAAAMMDD, hora `8`/`08`/`08:00`/`50000` (HHMMSS del
SENAMHI), decimales con coma, cabecera `PM2_5`, y mapea los nombres de
estación con guion bajo —p. ej. `CAMPO_DE_MARTE`— a los códigos del T2).
Probado el 2026-10-18 contra el CSV real descargado de datosabiertos.gob.pe
(0 fechas/horas ilegibles, estaciones mapeadas correctamente).

```bash
cd 02_etl
python3 adaptar_csv_real.py <csv_descargado> --desde 2025-09-01 --hasta 2025-09-07
# genera datos_reales/contaminantes_real.csv

cp datos_muestra/contaminantes_muestra.csv /tmp/respaldo_muestra.csv
cp datos_reales/contaminantes_real.csv datos_muestra/contaminantes_muestra.csv
python3 etl_calidad_aire.py
```

Tip para la exposición: filtra una semana (`--desde/--hasta`) para que
la demo corra rápido; el informe ya documenta que los valores vacíos del
CSV real se filtran (el diccionario del SENAMHI lo indica).

## Fuente 2: meteorología (verificado 2026-10-18)

Revisado el portal propio del SENAMHI: https://www.senamhi.gob.pe/site/descarga-datos/
("Descarga de datos Meteorológicos", servicio público **sin registro**).

**Resultado:** el portal lista ~48 estaciones del departamento de Lima (CHOSICA, ÑAÑA,
HUARANGAL son las más cercanas al casco urbano; el resto está en provincias y zonas
altoandinas), pero **no incluye las estaciones de monitoreo de calidad del aire de Lima
Metropolitana** (Campo de Marte, San Martín de Porres, Santa Anita, etc.). Es decir,
no hay descarga meteorológica oficial asociada a las 10 estaciones REMCA del T2.
(No se pudo verificar el formato exacto ni la resolución temporal de las descargas:
el panel de detalle de estación no cargó por lentitud temporal del servidor SENAMHI.)

**Decisión del equipo (recomendada para la exposición):** la parte meteorológica de la
demo usa los datos de muestra generados (`datos_muestra/meteorologia_muestra.csv`,
misma estructura: codigo_estacion, fecha, hora, temperatura, humedad_relativa,
precipitacion) y la limitación queda documentada en el informe y el README.
No forzar datos diarios de otra estación: rompen la granularidad horaria del modelo.

## Checklist restante (del equipo)

- [ ] Apellidos de Fran y Angel para la portada del informe.
- [ ] Probar el ETL contra SQL Server en el laboratorio (ver README principal).
