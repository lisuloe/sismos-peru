# Sismos en el Perú, 2000–2026

**Página con los resultados:** https://lisuloe.github.io/sismos-peru/

Proyecto de ciencia de datos del curso **Fundamentos de Ciencia de Datos (ISIL, 2026-20)**.

## Pregunta
¿Dónde, con qué frecuencia y con qué intensidad ocurren los sismos de magnitud 4 o más en el Perú entre 2000 y 2026, y qué zonas concentran la mayor actividad?

- **Para quién:** responsables de gestión del riesgo de desastres (INDECI, gobiernos regionales y municipales), colegios y empresas que planifican simulacros o infraestructura.
- **Decisión que apoya:** en qué zonas priorizar la preparación según la frecuencia, la magnitud y la profundidad de los sismos.

| # | Pregunta de análisis |
| --- | --- |
| P1 | ¿La cantidad anual de sismos es estable o hay años atípicos? ¿Qué sismo principal explica cada pico? |
| P2 | ¿Qué zonas y ciudades de referencia concentran más sismos, y cuál es su porcentaje del total? |
| P3 | ¿Qué tan profundos y fuertes son los sismos en cada zona, y en cuál predominan los superficiales? |
| P4 | ¿Dónde y a qué profundidad ocurrieron los sismos de magnitud 7 o más? |

## Datos
- **Fuente:** U.S. Geological Survey (USGS), catálogo ComCat, mediante su API pública [FDSN Event Web Service](https://earthquake.usgs.gov/fdsnws/event/1/).
- **Uso permitido:** dominio público; no requiere cuenta ni pago; no contiene datos personales.
- **Obtención:** `analysis/01_obtener.py` descarga los sismos de magnitud ≥ 4 del 01/01/2000 al 18/12/2026 en el rectángulo lat −18.5 a 0, lon −82 a −68 (descarga: 19/12/2026).
- **Registros:** 6,938 descargados → **5,849** después de la limpieza (se eliminan 1,089 sismos de países vecinos).
- Diccionario de variables y reglas de limpieza: [`datos.md`](datos.md).

Cita (APA): U.S. Geological Survey. (2026). *Earthquake catalog (ComCat), FDSN Event Web Service* [Conjunto de datos]. https://earthquake.usgs.gov/fdsnws/event/1/

## Principales hallazgos
1. **El Sur es la zona más activa:** 57.0 % de los sismos, 9 de las 10 ciudades de referencia con más sismos y 7 de los 15 sismos de magnitud ≥ 7.
2. **Solo 2001 es un año atípico** (526 sismos; umbral Q3 + 1.5·IQR = 365.2). Sus réplicas probables tras el terremoto de Arequipa (M8.4, superficial) son el 65 % del año. En 2007 (Pisco, M8.0) fueron el 45 %; en 2021 (sismo profundo de 126 km), solo el 2 %.
3. **Los 6 sismos de magnitud ≥ 7 superficiales ocurrieron frente a la costa centro-sur** (Arequipa, Punta de Bombón, Pisco, Atiquipa).

Limitaciones: réplicas estimadas con una ventana fija (90 días, 300 km); zonas definidas solo por latitud; catálogo internacional (el IGP registra más sismos pequeños); escalas de magnitud mezcladas.

## Estructura
```
data/raw/        CSV original del USGS (no se modifica) y metadatos de la descarga
data/clean/      CSV limpio generado por 02_limpiar.py
analysis/        01_obtener.py → 02_limpiar.py → 03_analizar.py → 04_visualizar.py → 05_publicar.py
outputs/         tablas (CSV/JSON) y gráficos (PNG para el informe, HTML interactivos)
docs/            página publicada en GitHub Pages (generada por 05_publicar.py): una vista por sección con pestañas
especificacion.md, datos.md, AGENTS.md, memory.md   documentación del proyecto
```

## Cómo reproducirlo
Requiere Python 3.10 o superior. En Windows se usa `py`; en macOS o Linux, `python3`.

```bash
py -m pip install -r requirements.txt
py analysis/01_obtener.py     # descarga los datos a data/raw/
py analysis/02_limpiar.py     # limpieza: data/clean/ y outputs/resumen_limpieza.json
py analysis/03_analizar.py    # estadísticas de P1–P4 en outputs/
py analysis/04_visualizar.py  # gráficos en outputs/graficos/
py analysis/05_publicar.py    # página web en docs/
```

Volver a ejecutar `01_obtener.py` descarga el catálogo actualizado; el USGS puede revisar algunos eventos, así que los conteos podrían variar ligeramente.

## Herramientas
Python 3.14 con pandas, NumPy, Matplotlib, Plotly y kaleido. El proyecto se estructuró con la skill [inicia-tu-proyecto-datos](https://github.com/santiagozevallosq/inicia-tu-proyecto) y se desarrolló con apoyo de Claude Code, avanzando y revisando una etapa a la vez (registro en [`memory.md`](memory.md)). Publicación con GitHub Pages.

---
Luis Rodríguez Ruiz · Trabajo final · Fundamentos de Ciencia de Datos · ISIL · 2026-20
