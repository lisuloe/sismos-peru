# Memoria del proyecto

## Estado actual
**Etapa 1 — Pregunta y datos: verificada (19/12/2026).**
**Etapa 2 — Obtención: verificada (19/12/2026).** CSV crudo en `data/raw/` con 6,938 filas y 22 columnas.
**Etapa 3 — Limpieza: verificada (19/12/2026).** 6,938 → 5,849 registros en `data/clean/sismos_peru_clean.csv`.

## Decisiones confirmadas
| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 19/12/2026 | Tema: sismos en el Perú | Relevante para el Perú, fácil de explicar a un cliente |
| 19/12/2026 | Fuente: API FDSN del USGS | Dominio público, sin login ni pago, descarga reproducible por script (Kaggle exige iniciar sesión) |
| 19/12/2026 | Python + pandas, matplotlib/seaborn, plotly | Librerías vistas en el curso; plotly para el mapa interactivo |
| 19/12/2026 | Página estática en `docs/` con GitHub Pages | Opción más simple; ya hay sesión de GitHub CLI |
| 19/12/2026 | Periodo 2000–2026 y M ≥ 4.0 | Unos 6,900 registros: suficiente y manejable |
| 19/12/2026 | El usuario reformuló las 4 preguntas de análisis (años atípicos y su sismo principal; % por zona y ciudad; profundidad y magnitud por zona; ubicación y profundidad de los M≥7) | Preguntas más analíticas y útiles para priorizar zonas; la correlación pasa a dato secundario |
| 19/12/2026 | Año atípico = conteo anual > Q3 + 1.5·IQR | Criterio estándar y explicable (el mismo del boxplot) |
| 19/12/2026 | Repositorio público `lisuloe/sismos-peru` creado desde la etapa 2, con un commit por etapa | Respaldo y trazabilidad del avance por etapas; GitHub Pages se activa en la etapa 6 |

## Decisiones por defecto (a revisar por el usuario)
- Se incluyen los sismos de zona de frontera ("Peru-Ecuador border region", 22 en la muestra) y los ocurridos frente a la costa.
- Zonas por latitud: norte > −8°, centro −8° a −14°, sur < −14°.
- No se unifican las escalas de magnitud; se anota como limitación.

## Comprobaciones ejecutadas
| Etapa | Comprobación | Resultado | Estado |
| --- | --- | --- | --- |
| Pregunta | La API responde sin login | `count` = 6,938 sismos M≥4 en el rectángulo | OK |
| Pregunta | Columnas útiles para la pregunta | `time`, `latitude`, `longitude`, `depth`, `mag`, `place` disponibles | OK |
| Pregunta | Calidad de la muestra | 0 `id` duplicados; nulos solo en columnas de error; ~1,100 filas de otros países | OK |
| Obtención | `py analysis/01_obtener.py` descarga y guarda metadatos | 6,938 filas, 22 columnas; descarga 19/12/2026 21:04 UTC | OK |
| Obtención | Mismos conteos que la muestra | Coinciden (6,938) | OK |
| Obtención | Perfil del CSV crudo | 0 duplicados; 0 nulos en columnas clave; 5,849 mencionan Perú, 1,089 no | OK |

| Limpieza | `py analysis/02_limpiar.py` con 5 `assert` | 6,938 → 5,849; 0 duplicados; 0 nulos clave; 0 sin "Peru"; mag 4.0–8.4; depth 0.8–655 | OK |
| Limpieza | Extracción de ciudad de referencia | 5,706 con ciudad (499 distintas), 143 regionales; sismos con nombre propio corregidos | OK |

## Observaciones para el análisis
- Conteo anual preliminar: 2001 (526) y 2007 (345) destacan sobre el resto (100–300); coinciden con los sismos de Arequipa (M8.4) y Pisco (M8.0). Falta confirmarlo con el criterio IQR en la etapa 4.
- 15 sismos M≥7. Tres son profundos (> 600 km) cerca de Iñapari (Madre de Dios), dos el mismo día (24/11/2015).
- Limitación de las zonas por latitud: no separa costa y selva; Iñapari (selva sur-este) cae en "Centro".

## Preguntas abiertas
- Ninguna. Las decisiones por defecto (incluir frontera, zonas por latitud) se mantienen al no haber objeción del usuario.

## Próximo paso
Etapa 4 — Análisis: crear `analysis/03_analizar.py` con las estadísticas de P1–P4 y guardarlas en `outputs/`.

## Registro de IA
| Fecha | Qué se pidió | Qué hizo la IA | Qué se aceptó o cambió | Cómo se comprobó |
| --- | --- | --- | --- | --- |
| 19/12/2026 | Explicar la evaluación (PDF y transcripción de la sesión 14) | Resumen de entregables, rúbrica y recomendaciones del profesor | Aceptado; se corrigió la hora de cierre según ISIL+ (23:59) | Revisión de la página de ISIL+ |
| 19/12/2026 | Recomendar un tema | Propuso sismos en el Perú (USGS) y alternativas (Banco Mundial, Kaggle) | Aceptado sismos en el Perú | La IA consultó la API: `count` = 6,938 |
| 19/12/2026 | Instalar la skill `inicia-tu-proyecto-datos` y plotly | Revisó el ZIP (solo Markdown), copió la skill a `.claude/skills/` e instaló plotly 7.2 | Aceptado | `import plotly` funciona |
| 19/12/2026 | Generar los archivos de arranque con la skill | Perfiló una muestra de la API y redactó especificación, datos, AGENTS, CLAUDE y memory | Archivos aceptados; **el usuario cambió las preguntas de análisis** porque las de la IA eran muy descriptivas | Revisión manual de la especificación |
| 19/12/2026 | Opinión sobre las nuevas preguntas | Las aprobó y propuso el criterio IQR para "año atípico", la nota de que pico ↔ sismo principal es asociación (sin declustering) y la aclaración de "ciudad de referencia" | Aceptado | Criterios escritos en `especificacion.md` |
| 19/12/2026 | Etapa 2: obtener los datos | Escribió `01_obtener.py` (urllib + pandas), lo ejecutó y perfiló el CSV crudo | Aceptado. Se cambió `endtime` a 2026-12-19 para incluir el 18/12 completo (es exclusivo) | Conteo igual a la API (6,938); revisión de duplicados, nulos y rangos |
| 19/12/2026 | ¿El repositorio va al final? | Recomendó crearlo ya y hacer un commit por etapa; lo creó con Git y GitHub CLI | Aceptado | Repositorio visible en GitHub con los commits de las etapas 1 y 2 |
| 19/12/2026 | Etapa 3: limpieza | Escribió `02_limpiar.py` con 9 pasos registrados y comprobaciones con `assert` | La IA detectó en su propia revisión que los sismos con nombre propio ("2007 Pisco, Peru Earthquake") quedaban sin ciudad y corrigió la extracción. Hora local con UTC−5 fijo en lugar de zona horaria (en Windows requiere un paquete extra) | Se volvió a ejecutar: Arequipa y Pisco ahora tienen ciudad; conteos revisados a mano |
