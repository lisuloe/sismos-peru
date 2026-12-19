# Guion del video (2 a 3 minutos)

**Audiencia:** un cliente que debe decidir dónde priorizar la preparación ante sismos (por ejemplo, un equipo de gestión de riesgos).
**Formato:** rostro visible con cámara web o celular. Si puedes, comparte en pantalla la página https://lisuloe.github.io/sismos-peru/ mientras hablas; la columna "Pantalla" indica qué mostrar en cada momento.
**Tono:** claro y sin alarmismo. Las cifras están redondeadas para hablar; todas salen de la página y el informe.

| Tiempo | Pantalla | Qué decir |
|---|---|---|
| 0:00–0:20 | Tu rostro, luego la portada de la página | Buenos días. Soy Luis Leoncio Rodríguez Ruiz y les presento un análisis de los sismos en el Perú entre 2000 y 2026. La pregunta es: **¿dónde, con qué frecuencia y con qué intensidad ocurren los sismos de magnitud 4 o más, y qué zonas concentran la mayor actividad?** El objetivo es ayudar a decidir en qué zonas priorizar la preparación. |
| 0:20–0:45 | Pestaña **Datos** | Usé el catálogo de sismos del Servicio Geológico de los Estados Unidos, el USGS, que es público y gratuito. Lo descargué con Python desde su API: 6,938 registros. Después de limpiarlos, sobre todo quitando los sismos de países vecinos, quedaron **5,849 sismos en el Perú**. Todo el proceso está en un repositorio de GitHub, y esta página muestra solo resultados generados por el código. |
| 0:45–1:15 | Pestaña **P2 · Zonas** (mapa) | Primer hallazgo: **el Sur es la zona con más sismos**, con el 57 % del total y 9 de las 10 ciudades de referencia con más sismos. Pero no concentra la mayoría de los más fuertes: tiene 7 de los 15 sismos de magnitud 7 o más, cerca de la mitad. |
| 1:15–1:45 | Pestaña **P1 · Años** | Segundo hallazgo: la cantidad de sismos por año es bastante estable, con una mediana de 217. Los dos años más altos, 2001 y 2007, coinciden con los terremotos de Arequipa y Pisco: sus réplicas fueron el 65 % y el 45 % de los sismos de esos años. Desde 2013 el conteo es más alto; podría deberse a cambios en la detección, pero estos datos no permiten confirmarlo. |
| 1:45–2:20 | Pestaña **P4 · M≥7** (corte de profundidad) | Tercer hallazgo, y el más importante para decidir: **la costa centro-sur es la prioridad**. Los 6 sismos de magnitud 7 o más que fueron superficiales, es decir, a menos de 70 km de profundidad, ocurrieron frente a Ica y Arequipa. En este corte se ve cómo los sismos se hacen más profundos hacia el este, siguiendo la placa de Nazca. El Norte tiene muchos sismos superficiales, pero ninguno llegó a magnitud 7. |
| 2:20–2:45 | Pestaña **Hallazgos** (limitaciones) | Dos advertencias. Este análisis mide la amenaza, no el riesgo: no incluye dónde vive la gente ni cómo están construidas las viviendas. Y describe el pasado, no predice sismos. Por eso, que una zona registre menos sismos no significa que esté libre de riesgo; Lima, por ejemplo, es la ciudad más poblada del país. |
| 2:45–3:00 | Tu rostro | En resumen: prioricen la preparación en la costa centro-sur y usen este análisis junto con datos de población y de construcción. Los enlaces al repositorio y a la página están en el informe. Muchas gracias. |

## Consejos para grabar
- Ensaya una vez en voz alta con cronómetro: este texto dura unos 2 min 45 s a ritmo normal.
- No hace falta leerlo palabra por palabra; usa la columna "Qué decir" como guía.
- Antes de compartir pantalla, abre la página y deja cargadas las pestañas (los gráficos se cargan al abrir cada una).
- Sube el video a YouTube como **"No listado"** (o a Google Drive con acceso para "Cualquier persona con el enlace"), **ábrelo en una ventana de incógnito** para confirmar que el docente puede verlo y pega el enlace en `URL_VIDEO` de `analysis/06_informe.py`. Luego ejecuta `py analysis/06_informe.py` para regenerar el PDF con el enlace en el anexo.
