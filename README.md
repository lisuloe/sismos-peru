# Sismos en el Perú, 2000–2026

**Página con los resultados:** https://lisuloe.github.io/sismos-peru/
**Video de presentación:** https://youtu.be/fHnP0UzTs2A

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
1. **El Sur es la zona con más sismos, aunque no concentra la mayoría de los más fuertes.** Tiene el 57.0 % de los sismos y 9 de las 10 ciudades de referencia con más sismos. En los sismos fuertes su peso es menor: 7 de los 15 M≥7 y 32 de los 65 M≥6, cerca de la mitad.
2. **Los dos años con más sismos coinciden con grandes terremotos superficiales y sus réplicas.** Solo 2001 es atípico (526 sismos; umbral Q3 + 1.5·IQR = 365.2). Las réplicas probables de Arequipa 2001 (M8.4) y Pisco 2007 (M8.0) son el 65 % y el 45 % de los sismos de su año. Tras el sismo profundo de 2021 (126 km) fueron solo el 2 %. Fuera de esos picos, el conteo anual es más alto desde 2013 (mediana de 239 sismos por año frente a 158 en 2000–2012); podría deberse a cambios en la detección, y este análisis no permite confirmarlo.
3. **La costa centro-sur es la prioridad para la preparación.** Frente a Ica y Arequipa (Arequipa, Punta de Bombón, Pisco, Atiquipa) ocurrieron los 6 sismos M≥7 superficiales del periodo, y los dos más fuertes dejaron más de un centenar de réplicas cada uno (343 y 154 réplicas probables). El Norte tiene la mayor proporción de sismos superficiales (63.0 %), pero ninguno de ellos llegó a magnitud 7.

**Limitaciones:**
- La detección cambia con el tiempo: desde 2013 hay más sismos por año; podría deberse a cambios en la detección, pero no se puede confirmar (la proporción de sismos M<4.3 no aumentó: 25.8 % antes y 24.6 % después).
- Réplicas estimadas con una ventana fija (90 días y 300 km), sin *declustering*: la relación pico–sismo principal es una asociación.
- Zonas definidas solo por latitud (Iñapari, en la selva del sureste, queda en el Centro).
- La ciudad de referencia es la localidad más cercana según el USGS, no la afectada; algunos nombres se repiten (San Juan aparece en las tres zonas).
- Catálogo internacional (el IGP registra más sismos pequeños), escalas de magnitud mezcladas (mayoría `mb`) y 2026 llega al 15/12.
- 27 años es poco para los grandes sismos: solo hubo 15 de magnitud 7 o más.
- Se mide la amenaza, no el riesgo (población, suelo, construcciones); el análisis no predice sismos.

**Consideración ética:** los resultados se presentan sin alarmismo y citando la fuente. Una ciudad de referencia con muchos sismos no es necesariamente más peligrosa para vivir, y señalarla así estigmatizaría a esa comunidad; una zona con menos sismos registrados no está libre de riesgo (Lima es la ciudad más poblada del país). Los datos son públicos, sin información personal, y el uso de IA queda declarado.

## Estructura
```
data/raw/        CSV original del USGS (no se modifica) y metadatos de la descarga
data/clean/      CSV limpio generado por 02_limpiar.py
analysis/        01_obtener.py → 02_limpiar.py → 03_analizar.py → 04_visualizar.py → 05_publicar.py
outputs/         tablas (CSV/JSON) y gráficos (PNG para el informe, HTML interactivos)
docs/            página publicada en GitHub Pages (generada por 05_publicar.py): una vista por sección con pestañas
informe/         informe del trabajo final (generado por 06_informe.py) y guion del video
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
py analysis/06_informe.py     # informe en informe/ (HTML y PDF con Microsoft Edge)
```

Volver a ejecutar `01_obtener.py` descarga el catálogo actualizado; el USGS puede revisar algunos eventos, así que los conteos podrían variar ligeramente.

## Herramientas
Python 3.14 con pandas, NumPy, Matplotlib, Plotly y kaleido. El proyecto se estructuró con la skill [inicia-tu-proyecto-datos](https://github.com/santiagozevallosq/inicia-tu-proyecto) y se desarrolló con apoyo de Claude Code, avanzando y revisando una etapa a la vez (registro en [`memory.md`](memory.md)). Publicación con GitHub Pages.

---
Luis Leoncio Rodríguez Ruiz · Trabajo final · Fundamentos de Ciencia de Datos · ISIL · 2026-20
