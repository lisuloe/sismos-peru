# Datos

## Fuente
- **Catálogo:** U.S. Geological Survey (USGS), Earthquake Hazards Program — ComCat.
- **Servicio:** API FDSN Event Web Service — https://earthquake.usgs.gov/fdsnws/event/1/
- **Consulta usada:**
  `https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime=2000-01-01&endtime=2026-12-19&minlatitude=-18.5&maxlatitude=0&minlongitude=-82&maxlongitude=-68&minmagnitude=4&orderby=time-asc`
  (`endtime` es exclusivo: el periodo cubre del 01/01/2000 al 18/12/2026 inclusive).
- **Método de obtención:** script `analysis/01_obtener.py` (librería estándar `urllib`). El CSV se guarda sin modificar en `data/raw/usgs_sismos_raw.csv` y los metadatos en `data/raw/metadata_descarga.json`.
- **Fecha de descarga:** 19/12/2026, 21:04 UTC (16:04 hora de Lima).
- **Uso permitido:** los datos del USGS son de dominio público (información del gobierno de EE. UU.); se pide citar la fuente. No requieren cuenta ni pago.
- **Datos personales:** no contiene datos personales.
- **Cita APA:** U.S. Geological Survey. (2026). *Earthquake catalog (ComCat), FDSN Event Web Service* [Conjunto de datos]. https://earthquake.usgs.gov/fdsnws/event/1/

## Muestra revisada (19/12/2026, antes de la etapa de obtención)
- 6,938 filas y 22 columnas; periodo 2000-01-06 a 2026-12-16.
- Sin `id` duplicados; `place` sin nulos; todos `type = earthquake` y `status = reviewed`.
- Por país en `place`: Perú ≈ 5,849 (incluye "central Peru", "Peru-Ecuador border region", etc.), Ecuador 876, Brasil 81, Chile 56, Bolivia 53.
- Magnitud: mín 4.0, mediana 4.5, máx 8.4. Profundidad: mín 0.8 km, mediana 56 km, máx 655 km.
- Tipos de magnitud: `mb` 5,958; `mww` 339; `mwc` 307; `ml` 109; otros < 100.

## Datos crudos descargados (etapa 2, 19/12/2026)
- 6,938 filas y 22 columnas; primer sismo 2000-01-06 21:37 UTC, último 2026-12-16 02:43 UTC.
- 0 `id` duplicados y 0 filas duplicadas.
- 0 nulos en `time`, `latitude`, `longitude`, `depth`, `mag` y `place`.
- 5,849 filas mencionan "Peru" en `place`; 1,089 son de otros países.
- Rangos: magnitud 4.0–8.4; profundidad 0.8–655 km; latitud −18.50 a −0.02; longitud −82.00 a −68.21.
- Todos `type = earthquake` y `status = reviewed`.
- Conclusión: las columnas clave vienen completas. La limpieza consiste sobre todo en convertir tipos y formatos, filtrar el Perú, descartar las columnas de calidad y crear variables derivadas. Aun así, el script de limpieza comprueba cada regla y registra las filas en cada paso.

## Diccionario de variables (las que se usan)
| Variable | Tipo | Significado | Unidad |
| --- | --- | --- | --- |
| `id` | texto | Identificador único del evento (clave) | — |
| `time` | fecha-hora (texto ISO 8601, UTC) | Momento del sismo | UTC |
| `latitude` | decimal | Latitud del epicentro | grados |
| `longitude` | decimal | Longitud del epicentro | grados |
| `depth` | decimal | Profundidad del hipocentro | km |
| `mag` | decimal | Magnitud | según `magType` |
| `magType` | texto | Escala de magnitud (`mb`, `mww`, `ml`…) | — |
| `place` | texto | Descripción de la ubicación ("45 km SW of Ica, Peru") | — |
| `type` | texto | Tipo de evento | — |
| `status` | texto | Revisado o automático | — |

Variables derivadas: `fecha_local` (UTC−5), `anio`, `mes`, `localidad`, `pais`, `zona`, `clase_profundidad`.

Columnas de calidad de localización (`nst`, `gap`, `dmin`, `rms`, `horizontalError`, `depthError`, `magError`, `magNst`): tienen muchos nulos (hasta 3,358) y no son necesarias para las preguntas; se descartan.

## Problemas de calidad esperados
- `time` viene como texto: hay que convertirlo a fecha.
- La descarga es un rectángulo: incluye sismos de países vecinos.
- `place` tiene varios formatos ("X km SW of Ciudad, Peru", "central Peru", "Peru-Ecuador border region").
- Mezcla de escalas de magnitud.
- Nulos en columnas de error y calidad.

## Reglas de limpieza
1. Conservar una copia sin tocar en `data/raw/`.
2. Convertir `time` a fecha-hora UTC y crear la fecha local (UTC−5).
3. Eliminar duplicados por `id`.
4. Quitar las filas sin `time`, `latitude`, `longitude`, `depth` o `mag`.
5. Conservar solo `type == earthquake`.
6. Normalizar `place`: espacios extra; extraer `localidad` y `pais`.
7. Filtrar los registros cuyo `place` menciona "Peru".
8. Validar rangos (mag ≥ 4.0, depth ≥ 0, coordenadas dentro del rectángulo).
9. Descartar las columnas de calidad que no se usan.
10. Crear `zona` y `clase_profundidad`.
11. Registrar las filas antes y después de cada paso en `outputs/resumen_limpieza.json`.
