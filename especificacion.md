# Especificación — Sismos en el Perú (2000–2026)

## Pregunta principal
¿Dónde, con qué frecuencia y con qué intensidad ocurren los sismos de magnitud 4 o más en el Perú entre 2000 y 2026, y qué zonas concentran la mayor actividad?

## Usuario y decisión que apoya
- **Usuario:** responsables de gestión del riesgo de desastres (INDECI, gobiernos regionales y municipales), directores de colegios y empresas que planifican simulacros o infraestructura.
- **Decisión:** priorizar en qué zonas reforzar la preparación (simulacros, señalización, revisión de edificaciones) según la frecuencia, la magnitud y la profundidad de los sismos registrados.

## Alcance de la primera versión
- Sismos de magnitud ≥ 4.0 del catálogo USGS, del 2000-01-01 al 2026-12-18, cuyo campo `place` menciona al Perú.
- Análisis descriptivo: conteos, promedios, medianas, distribución, comparación entre zonas y correlación.
- Página web estática con los resultados, publicada en GitHub Pages.

### Fuera de alcance (para después)
- Modelos predictivos o de pronóstico de sismos (machine learning).
- Asignación exacta por departamento con polígonos oficiales.
- Comparación con el catálogo del Instituto Geofísico del Perú (IGP).
- Daños, víctimas o intensidad sentida (escala de Mercalli).

## Flujo
| Etapa | Entrada | Proceso | Salida |
| --- | --- | --- | --- |
| Obtener | API USGS FDSN | `analysis/01_obtener.py` descarga el CSV | `data/raw/usgs_sismos_raw.csv` |
| Limpiar | CSV crudo | `analysis/02_limpiar.py`: tipos, faltantes, duplicados, formatos, filtro Perú, variables derivadas | `data/clean/sismos_peru_clean.csv`, `outputs/resumen_limpieza.json` |
| Analizar | CSV limpio | `analysis/03_analizar.py`: estadísticas descriptivas y tablas por pregunta | `outputs/*.csv`, `outputs/estadisticas.json` |
| Visualizar | CSV limpio y tablas | `analysis/04_visualizar.py`: gráficos con título, ejes y fuente | `outputs/*.png` (informe) y `outputs/*.html` (Plotly) |
| Publicar | `outputs/` | `analysis/05_publicar.py` arma la página con los resultados generados | `docs/index.html` en GitHub Pages |

## Preguntas de análisis
| # | Pregunta | Cálculo | Gráfico |
| --- | --- | --- | --- |
| P1 | ¿La cantidad anual de sismos es estable o hay años atípicos? ¿Qué sismo principal explica cada pico? | Conteo por año; media, mediana, desviación estándar y rango intercuartílico (IQR); año atípico = conteo > Q3 + 1.5·IQR; para cada año atípico, el sismo de mayor magnitud de ese año (fecha, magnitud, lugar) | Barras por año con línea de la mediana, los años atípicos resaltados y anotados con su sismo principal |
| P2 | ¿Qué zonas y ciudades de referencia concentran más sismos, y cuál es su porcentaje del total? | Conteo y % del total por zona (norte, centro, sur) y por ciudad de referencia (top 10) | Mapa interactivo de epicentros (Plotly), coloreado por zona, con los M≥7 destacados (ver P4); barras horizontales del top 10 de ciudades con su % |
| P3 | ¿Qué tan profundos y fuertes son los sismos en cada zona, y en cuál predominan los superficiales? | Por zona: mediana y percentiles de profundidad, mediana de magnitud, % por clase de profundidad. Dato secundario: correlación profundidad–magnitud (Pearson y Spearman) | Barras apiladas al 100 % de clase de profundidad por zona y boxplot de profundidad por zona |
| P4 | ¿Dónde y a qué profundidad ocurrieron los sismos de magnitud 7 o más? | Lista de sismos M≥7: fecha local, magnitud, profundidad, clase, zona, ciudad de referencia | Tabla en la página y marcadores destacados en el mapa de P2 |

Decisión sobre P1 (19/12/2026): se mantiene la regla del IQR fijada antes de ver los resultados. Además del año atípico, se presentan como contexto los **3 años con más sismos**, cada uno con su sismo principal y las réplicas probables (sismos a ≤ 300 km en los 90 días siguientes).

Notas de interpretación:
- P1: relacionar un pico con su sismo principal es una **asociación**. Las réplicas probablemente explican parte del pico, pero no se aplica un método formal de separación de réplicas (declustering); se indica como limitación.
- P2: la "ciudad de referencia" es la localidad más cercana que asigna USGS en `place`, no necesariamente la ciudad afectada. En los sismos en el mar es una ciudad costera.

## Supuestos
- Un sismo pertenece al Perú si su campo `place` menciona "Peru", incluidos los de zona de frontera y los ocurridos frente a la costa.
- Zonas aproximadas por latitud del epicentro: **norte** (> −8°), **centro** (−8° a −14°), **sur** (< −14°).
- Clases de profundidad según la clasificación sismológica usual: **superficial** (< 70 km), **intermedio** (70–300 km), **profundo** (> 300 km).
- Se usa la magnitud tal como la reporta USGS, aunque mezcla escalas (mayoría `mb`).

## Criterios de aceptación
| Etapa | Comprobación | Resultado esperado | Estado |
| --- | --- | --- | --- |
| Obtener | El script descarga el CSV crudo y registra la fecha | Archivo en `data/raw/`, filas ≈ 6,900 | OK (6,938) |
| Limpiar | Filas antes y después en `resumen_limpieza.json` | Números reportados y coherentes | OK (6,938 → 5,849) |
| Limpiar | Duplicados por `id` | 0 | OK |
| Limpiar | Rangos válidos | `mag` ≥ 4.0; `depth` ≥ 0; lat −18.5 a 0; lon −82 a −68 | OK |
| Limpiar | Filtro Perú | Ningún registro sin "Peru" en `place` | OK |
| Analizar | Estadísticas por pregunta | Valores en `outputs/` generados por el código | OK (10 CSV + `estadisticas.json`) |
| Visualizar | Cada gráfico | Título, ejes con unidad y fuente "USGS" | OK (4 PNG + 5 HTML en `outputs/graficos/`) |
| Publicar | Página pública | Carga en la URL de GitHub Pages y solo usa `outputs/` | OK (https://lisuloe.github.io/sismos-peru/) |
| Publicar | Repositorio | Público, con README, código y datos | OK (https://github.com/lisuloe/sismos-peru) |
