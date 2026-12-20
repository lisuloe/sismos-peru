# Memoria del proyecto

## Estado actual
**Etapa 1 — Pregunta y datos: verificada (19/12/2026).**
**Etapa 2 — Obtención: verificada (19/12/2026).** CSV crudo en `data/raw/` con 6,938 filas y 22 columnas.
**Etapa 3 — Limpieza: verificada (19/12/2026).** 6,938 → 5,849 registros en `data/clean/sismos_peru_clean.csv`.
**Etapa 4 — Análisis: verificada (19/12/2026).** `analysis/03_analizar.py` genera 10 tablas CSV y `outputs/estadisticas.json`.
**Etapa 5 — Visualización: verificada (19/12/2026).** `analysis/04_visualizar.py` genera 4 PNG (informe) y 5 HTML interactivos (página) en `outputs/graficos/`.
**Etapa 6 — Publicación: verificada (19/12/2026).** Página: https://lisuloe.github.io/sismos-peru/ · Repositorio: https://github.com/lisuloe/sismos-peru

## Gráficos
| Gráfico | Pregunta | Archivos |
| --- | --- | --- |
| G1. Sismos por año con mediana, umbral IQR y los 3 años altos anotados | P1 | `g1_sismos_por_anio.png/.html` |
| G2. Mapa de epicentros por zona (tamaño = magnitud) con los 15 M≥7 como estrellas | P2 y P4 | `g2_mapa_epicentros.png/.html` |
| G3. Top 10 ciudades de referencia con su % del total y el % por zona | P2 | `g3_top10_ciudades.png/.html` |
| G4. Barras al 100 % de clase de profundidad por zona + boxplot de profundidad | P3 | `g4_profundidad_por_zona.png/.html`, `g5_boxplot_profundidad.html` |
| G6. Corte de profundidad por zona (longitud vs. profundidad, 3 paneles) con los M≥7 como estrellas | P4 | `g6_perfil_profundidad.png/.html` |
| Tabla de los 15 sismos M≥7 | P4 | `p4_sismos_m7.csv` (se muestra en la página) |

## Resultados del análisis (generados por `03_analizar.py`)
- **General:** 5,849 sismos M≥4 (14/01/2000–15/12/2026). Magnitud media 4.54, mediana 4.5, máx 8.4. Profundidad mediana 54.1 km. 87 % son de magnitud 4.0–4.9; 15 son M≥7.
- **P1:** media de 216.6 sismos/año, mediana 217, desviación 85.1; Q1 161.5, Q3 243, IQR 81.5, **umbral 365.2**. **Solo 2001 es atípico** (526). Años más altos: 2001 (Arequipa M8.4, 33 km; 343 réplicas probables = 65.2 % del año; sin ellas 183), 2007 (345; Pisco M8.0, 39 km; 154 = 44.6 %; sin ellas 191), 2021 (299; Barranca-Loreto M7.5, 126 km; solo 6 = 2.0 %). Año mínimo: 2003 (103).
- **P2:** Sur 3,333 (57.0 %), Centro 1,594 (27.3 %), Norte 922 (15.8 %). Top 10 ciudades = 25.2 % del total; 9 de 10 en el Sur (Palca 4.6 %, Atico 3.4 %, Santiago 2.8 %, Atiquipa 2.5 %...).
- **P3:** profundidad mediana Norte 49.6 km, Centro 52.6 km, Sur 58.4 km. Superficiales: Norte 63.0 %, Centro 62.5 %, Sur 55.0 % (el Sur tiene más intermedios: 45 %). El Sur concentra más sismos M≥6 (32 de 65). Correlación profundidad–magnitud débil y negativa (Pearson −0.06, Spearman −0.14).
- **P4:** 15 sismos M≥7: Sur 7, Centro 4, Norte 4. Por profundidad: 6 superficiales (todos en la costa sur-centro: Arequipa, Punta de Bombón, Pisco, Atiquipa ×3), 6 intermedios (selva norte y altiplano), 3 profundos (> 600 km, Iñapari).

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

| Análisis | `py analysis/03_analizar.py` | 10 CSV + JSON; conteo anual suma 5,849; P1 coincide con la prueba previa revisada por el usuario | OK |

## Limitaciones identificadas
- Réplicas probables por ventana fija (90 días, 300 km), no por un método formal de declustering.
- Zonas por latitud: no separa costa, sierra y selva.
- "Ciudad de referencia" = localidad más cercana según el USGS; algunos nombres son ambiguos ("Santiago", "San Juan").
- Mezcla de escalas de magnitud (mayoría `mb`); 2026 llega al 15/12.
- Catálogo USGS (internacional); el IGP puede registrar más sismos pequeños.

| Visualización | `py analysis/04_visualizar.py` y revisión visual de cada PNG | Título, ejes con unidad y fuente en todos; sin textos superpuestos tras el ajuste | OK |

| Publicación | `py analysis/05_publicar.py` genera `docs/` solo desde `outputs/` | `index.html`, `estilos.css` y 5 gráficos copiados | OK |
| Publicación | GitHub Pages (rama `main`, carpeta `/docs`) | Build `built` | OK |
| Publicación | Acceso sin sesión (petición HTTP sin credenciales, equivale a incógnito) | Página, mapa y repositorio responden 200 | OK |
| Publicación | Revisión visual en navegador a 1366 px | Gráficos de Plotly cargan; se quitó la barra de desplazamiento interna de los iframes | OK |
| Rediseño de la página | Vistas por pestaña (Inicio, Datos, P1–P4, Hallazgos, Método) probadas en servidor local a 1366 px y 375 px | Cada pestaña y Anterior/Siguiente abren su sección; sin desborde horizontal en celular; consola sin errores | OK |
| Gráfico G6 (P4) | Revisión visual del PNG y del HTML en la página | 15 estrellas (4 Norte, 4 Centro, 7 Sur, igual que P4); etiquetas sin superposición tras el ajuste | OK |
| Rediseño de la página | Sismograma de la cabecera desde `outputs/p1_conteo_mensual.csv` | 324 meses, suma 5,849 (igual al total); picos jun 2001 (225) y ago 2007 (152) | OK |

## Cambios de redacción pedidos por el usuario (aplicados el 19/12/2026 con los tres ajustes de la IA, aprobados por el usuario)
Nueva redacción de los hallazgos para la página (`05_publicar.py`), el README y el informe:

1. El Sur es la zona con más sismos, aunque no concentra la mayoría de los más fuertes. Tiene el 57.0 % de los sismos y 9 de las 10 ciudades de referencia con más sismos. En los sismos fuertes su peso es menor: 7 de los 15 M≥7 y 32 de los 65 M≥6, cerca de la mitad.
2. Los dos años con más sismos coinciden con grandes terremotos superficiales y sus réplicas. Las réplicas probables de Arequipa 2001 (M8.4) y Pisco 2007 (M8.0) son el 65 % y el 45 % de los sismos de su año. Tras el sismo profundo de 2021 (126 km) fueron solo el 2 %. Fuera de esos picos, el conteo anual es más alto desde 2013, probablemente porque se detectan más sismos y no porque haya más actividad.
3. La costa centro-sur es la prioridad para la preparación. Frente a Ica y Arequipa ocurrieron los 6 sismos M≥7 superficiales del periodo, y los dos más fuertes dejaron cientos de réplicas. El Norte tiene la mayor proporción de sismos superficiales (63.0 %), pero ninguno de ellos llegó a magnitud 7.

Revisión de cifras hecha por la IA (19/12/2026):
- Hallazgo 1: todas las cifras coinciden con `estadisticas.json` (7/15 = 46.7 % y 32/65 = 49.2 %: menos de la mitad en ambos).
- Hallazgo 2: la afirmación "más alto desde 2013" es nueva y **se confirma**. Sin 2001 ni 2007, la mediana anual es 158 sismos en 2000–2012 y 239 en 2013–2025. Al aplicar el cambio hay que **calcularlo en `03_analizar.py`** para que la cifra salga de un script. La explicación "se detectan más sismos" **no se puede confirmar con estos datos**: la proporción de sismos pequeños (M<4.3) no aumentó (25.8 % antes de 2013 y 24.6 % desde 2013) y el tipo de magnitud (mb) es casi el mismo en todo el periodo. Sugerencia: "podría deberse a cambios en la red de detección; este análisis no permite confirmarlo".
- Hallazgo 3: es correcto que los 6 superficiales están frente a Ica (Pisco) y Arequipa (Arequipa, Punta de Bombón, Atiquipa ×3) y que el Norte no tiene M≥7 superficiales (sus 4 M≥7 son intermedios). Dos matices: Arequipa tuvo 343 réplicas probables y Pisco 154, así que "cientos" solo vale para Arequipa (sugerencia: "más de un centenar cada uno"); y el Norte (63.0 %) supera al Centro (62.5 %) por solo 0.5 puntos.

### Limitaciones y consideración ética (texto del usuario)
**Limitaciones**
- La detección cambia con el tiempo. Desde 2013 el catálogo registra más sismos por año que en la década anterior. Lo más probable es que se deba a una mejor detección, así que comparar años distintos tiene ese sesgo.
- Las réplicas se estiman con una ventana fija (90 días y 300 km), no con un método formal de separación de réplicas (declustering). La relación entre un pico y su sismo principal es una asociación.
- Las zonas se definen solo por latitud y no distinguen costa, sierra y selva. Por ejemplo, Iñapari, en la selva del sureste, queda en el Centro.
- La "ciudad de referencia" es la localidad más cercana según el USGS, no la ciudad afectada. En los sismos en el mar es un pueblo costero, y algunos nombres se repiten en el país (Santiago, San Juan).
- El catálogo tiene límites. El USGS es internacional y el Instituto Geofísico del Perú (IGP) registra más sismos pequeños. Las magnitudes mezclan escalas (la mayoría `mb`) y 2026 llega solo hasta el 15/12.
- 27 años es poco para los grandes sismos. Solo hubo 15 de magnitud 7 o más, y los terremotos grandes se repiten en escalas de décadas o siglos.
- Se mide la amenaza, no el riesgo. El análisis no considera dónde vive la gente, ni el tipo de suelo, ni la calidad de las construcciones. Además, describe el pasado y no predice sismos.

**Consideración ética**
Un análisis de sismos puede generar alarma o una falsa tranquilidad si se comunica mal. Por eso los resultados se presentan sin alarmismo, citando la fuente, y aclarando dos cosas. Primero, una ciudad de referencia con muchos sismos no es necesariamente un lugar más peligroso para vivir, y señalarla así estigmatizaría a esa comunidad. Segundo, que una zona tenga menos sismos registrados no significa que esté libre de riesgo: Lima, por ejemplo, concentra a la mayor parte de la población. Los datos son públicos, no contienen información personal, y el uso de IA en el proyecto queda declarado.

Revisión de la IA (19/12/2026):
- Iñapari está en el Centro (latitud −10.1 a −11.0), 2026 llega al 15/12, hay 15 sismos M≥7 y la mayoría de las magnitudes son `mb`: todo correcto.
- Primera limitación: igual que en el hallazgo 2, los datos no respaldan "lo más probable es una mejor detección". Sugerencia: "podría deberse a cambios en la detección; este análisis no permite confirmarlo".
- Ciudad de referencia: **San Juan sí se repite en los datos** (128 sismos en las tres zonas, de latitud −3.6 a −16.3). **Santiago, no**: sus 162 sismos están todos en el Sur, entre −14.2 y −15.3, y corresponden a un solo lugar. Sugerencia: dejar solo San Juan como ejemplo.
- Ética: Lima no concentra "la mayor parte" de la población del Perú (es cerca de un tercio). Sugerencia: "Lima, la ciudad más poblada del país".

## Etapa 7 — Informe y video
- `analysis/06_informe.py` arma `informe/informe.html` con las cifras de `outputs/` y los PNG, y lo imprime a PDF con Microsoft Edge: `informe/informe_sismos_peru.pdf` (carátula + 6 páginas con los 5 apartados + anexo del video). Revisado página por página.
- Carátula: curso, NRC 3000, título, docente Eddy Santiago Zevallos Quispe, estudiante Luis Leoncio Rodríguez Ruiz (nombre confirmado por el usuario; también se cambió en la página y el README), periodo 2026-20.
- `informe/guion_video.md`: guion de unos 2 min 45 s con lo que se muestra en pantalla en cada momento.
- Video grabado por el usuario y subido a YouTube como no listado: https://youtu.be/fHnP0UzTs2A. Enlace puesto en `URL_VIDEO`; PDF regenerado (8 páginas, el anexo muestra el enlace como vínculo).

## Próximo paso
El usuario entrega en ISIL+ el PDF `informe/informe_sismos_peru.pdf` y el enlace del video antes de las 23:59 del 19/12/2026.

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
| 19/12/2026 | Ver el código de P1 antes de implementarlo | Mostró el código y lo probó aparte; agregó la comprobación de réplicas (Haversine, 90 días, 300 km) | Con la regla del IQR, 2007 (345) no supera el umbral (365.2). La IA propuso dos caminos; **el usuario eligió mantener la regla del IQR** y mostrar los 3 años con más sismos como contexto, en lugar de cambiar el criterio para que entrara 2007 | Resultados de la prueba revisados por el usuario antes de escribir el script |
| 19/12/2026 | Etapa 4: análisis completo | Escribió `03_analizar.py` (P1–P4) y corrigió la ventana de réplicas para que no se corte el 31/12 (2021: 7 en 90 días, 6 dentro del año). CSV en utf-8-sig para que Excel muestre las tildes | Aceptado | Ejecución completa; la suma del conteo anual da 5,849; P1 igual a la prueba |
| 19/12/2026 | Etapa 5: gráficos | Escribió `04_visualizar.py` (Matplotlib para PNG, Plotly para HTML; kaleido para exportar el mapa a PNG). Paleta fija por zona y un solo tono para la profundidad | Al revisar las imágenes, la IA corrigió textos superpuestos (etiquetas de mediana y umbral en G1, subtítulo en G3, medianas fuera del borde en G4) | Revisión visual de los 4 PNG antes y después del ajuste; las cifras de los gráficos salen de `outputs/` |
| 19/12/2026 | Etapa 6: página, README y GitHub Pages | Escribió `05_publicar.py` (los textos se arman con las cifras de `estadisticas.json`), el README y activó Pages con la API de GitHub | Al leer la página, la IA corrigió un rango de magnitud invertido ("4.5–4.4"), un total que faltaba ("32 de los 65 M≥6") y suavizó dos hallazgos que afirmaban más de lo que muestran los datos. Quitó la barra de desplazamiento de los gráficos incrustados | Página y repositorio abiertos sin sesión (HTTP 200) y revisados en el navegador |
| 19/12/2026 | Hacer la página más dinámica, sin todo en una sola página, usando la skill Impeccable recomendada por el profesor | Revisó el repositorio de Impeccable (licencia Apache 2.0) e instaló solo sus archivos Markdown, sin los scripts. Rediseñó `05_publicar.py` con una vista por sección: pestañas, botones Anterior/Siguiente y gráficos que se cargan al abrir su sección. En la cabecera puso un sismograma con los sismos de cada mes. Para eso agregó `p1_conteo_mensual.csv` en `03_analizar.py` | La IA corrigió dos fallas que vio en el navegador: "Siguiente" no volvía al inicio de la sección, y en celular las notas del sismograma eran ilegibles, así que ahí se muestran como texto. La descripción accesible del sismograma, que tenía los meses escritos a mano, ahora se genera desde los datos | Prueba en servidor local en escritorio y celular; consola sin errores; página publicada revisada |
| 19/12/2026 | Agregar a P4 un gráfico de corte de profundidad | Comprobó primero en los datos que la profundidad mediana aumenta hacia el este (41 km cerca del mar → 153 km en el extremo este) y propuso dos opciones: un corte de perfil o una línea de tiempo de los M≥7 | **El usuario eligió el corte de profundidad por zonas.** La IA lo hizo en tres paneles apilados con el mismo eje y agrupó las etiquetas de los M≥7 de una misma ciudad (Atiquipa ×3, Iñapari ×3, Azángaro ×2). Al revisar la imagen, corrigió etiquetas que chocaban con los títulos | Revisión visual del PNG y de la sección P4 en el navegador |
| 19/12/2026 | **El usuario reescribió los hallazgos, las limitaciones y la consideración ética** | La IA comparó cada afirmación con los datos y propuso tres ajustes: la "mejor detección" queda como posibilidad no confirmada (la proporción de M<4.3 no subió); "más de un centenar de réplicas cada uno" en lugar de "cientos", porque Pisco tuvo 154; y San Juan como único ejemplo de nombre repetido (Santiago es un solo lugar en los datos), además de "Lima, la ciudad más poblada del país" | **El usuario aprobó los ajustes.** La IA agregó a `03_analizar.py` la mediana anual antes y desde 2013 (158 → 239, sin 2001, 2007 ni 2026) y las ciudades que aparecen en las tres zonas, para que las cifras nuevas salgan de un script. También agregó a `05_publicar.py` comprobaciones (`assert`) que detienen el script si una frase deja de ser cierta | Página regenerada y revisada; README actualizado |
| 19/12/2026 | Etapa 7: informe PDF y guion del video | Escribió `06_informe.py` (HTML con las cifras de `outputs/` → PDF con Edge), redactó los apartados del informe usando los hallazgos y limitaciones del usuario, y escribió el guion del video | Datos de la carátula confirmados por el usuario. El apartado 4 queda como borrador para que el usuario lo ajuste con su experiencia. En el guion, la IA quitó una frase que afirmaba que los sismos superficiales "causan más daño", porque no sale de los datos | PDF de 8 páginas (6 de contenido) revisado página por página como imagen; cifras iguales a las de la página |
| 19/12/2026 | Recomendar una aplicación para grabar pantalla y cámara; luego poner el enlace del video en el informe | Recomendó Clipchamp (incluido en Windows 11) y dio alternativas. Con el enlace, actualizó `URL_VIDEO` y regeneró el PDF | El usuario grabó y subió el video | El enlace responde sin iniciar sesión (oEmbed de YouTube, HTTP 200); el anexo del PDF contiene el vínculo |
| 19/12/2026 | ¿Se puede hacer pública la sesión con la IA para el profesor? | Explicó que las sesiones de Claude Code no tienen enlace público y que exportarlas incluiría datos personales; recomendó usar este registro, que ya está en el repositorio público | **El usuario pidió agregar el enlace a `memory.md` en el apartado 5 del informe**; se agregó como tercera fila de enlaces | El enlace responde sin sesión (HTTP 200); PDF regenerado: sigue con 8 páginas y el apartado 5 entra en la página 7 |
