# AGENTS.md — Sismos en el Perú

Proyecto de datos del curso Fundamentos de Ciencia de Datos (ISIL, 2026-20). Analiza el catálogo de sismos del USGS para el Perú (2000–2026).

## Antes de trabajar
- Lee `especificacion.md`, `datos.md` y `memory.md`.
- Avanza **una etapa por vez** (obtener → limpiar → analizar → visualizar → publicar) y espera la revisión del usuario antes de seguir.
- Si un cambio altera la pregunta, la fuente o el alcance, propón un plan antes de editar.

## Stack confirmado
- Python 3.14 (en Windows se ejecuta con `py`).
- pandas, numpy, matplotlib, seaborn, plotly. Nada fuera de esta lista sin consultar.
- Página estática en `docs/` publicada con GitHub Pages.

## Estructura
```
data/raw/      CSV original del USGS (no se edita)
data/clean/    CSV limpio generado por el código
analysis/      01_obtener.py … 05_publicar.py
outputs/       tablas (CSV/JSON) y gráficos (PNG y HTML de Plotly)
docs/          index.html publicado
```

## Reglas
- No inventar datos ni cifras: todo número que aparezca en la página o en el informe sale de un script.
- No modificar `data/raw/`; toda limpieza la hace `analysis/02_limpiar.py`.
- Todos los cálculos en Python. La página solo muestra lo generado en `outputs/`.
- Cada gráfico lleva título, ejes con unidad y la fuente "Fuente: USGS".
- Textos de la página y de los gráficos en español.
- Código simple y comentado, que el estudiante pueda explicar.
- Al cerrar cada etapa: ejecutar los scripts, revisar los criterios de aceptación y actualizar `memory.md` (estado, resultados reales y registro de IA).
