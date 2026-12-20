"""
Etapa 7 - Informe.

Arma el informe del trabajo final (HTML listo para imprimir) usando SOLO lo
que generaron los scripts anteriores en outputs/ (cifras y gráficos PNG), y lo
convierte a PDF con Microsoft Edge en modo sin ventana:
  - informe/informe.html
  - informe/informe_sismos_peru.pdf

Ejecutar desde la raíz del proyecto:
    py analysis/06_informe.py
"""

import importlib.util
import json
import subprocess
from html import escape
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
OUTPUTS = RAIZ / "outputs"
INFORME = RAIZ / "informe"

# Datos de la carátula
CURSO = "Fundamentos de Ciencia de Datos"
NRC = "3000"
DOCENTE = "Eddy Santiago Zevallos Quispe"
ESTUDIANTE = "Luis Leoncio Rodríguez Ruiz"
PERIODO = "2026-20"
FECHA = "19 de diciembre de 2026"
URL_REPO = "https://github.com/lisuloe/sismos-peru"
URL_PAGINA = "https://lisuloe.github.io/sismos-peru/"
URL_MEMORIA = URL_REPO + "/blob/main/memory.md"  # registro del trabajo con IA
URL_API = "https://earthquake.usgs.gov/fdsnws/event/1/"
URL_VIDEO = "https://youtu.be/fHnP0UzTs2A"  # enlace del video (YouTube, no listado)

EDGE = [Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")]


def num(valor, decimales=0) -> str:
    return f"{valor:,.{decimales}f}"


def figura(nombre: str, numero: int, pie: str, ancho: str = "100%") -> str:
    return (f'<figure><img src="../outputs/graficos/{nombre}" style="width:{ancho}" alt="{escape(pie)}">'
            f'<figcaption><b>Figura {numero}.</b> {escape(pie)} Fuente: USGS. Elaboración propia.</figcaption></figure>')


def cargar_sismograma():
    """Reutiliza el sismograma de 05_publicar.py para la carátula."""
    spec = importlib.util.spec_from_file_location("publicar", RAIZ / "analysis" / "05_publicar.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo.sismograma


def construir_html(est: dict, resumen: dict, m7: pd.DataFrame, mensual: pd.DataFrame) -> str:
    g, p1, p2, p3, p4 = est["general"], est["p1"], est["p2"], est["p3"], est["p4"]
    zonas = {z["zona"]: z for z in p2["por_zona"]}
    prof = {z["zona"]: z for z in p3["por_zona"]}
    clase = {z["zona"]: z for z in p3["pct_clase_por_zona"]}
    picos = p1["anios_con_mas_sismos"]
    atipico = next(p for p in picos if p["es_atipico"])
    altos = [p for p in picos if not p["es_atipico"]]
    cambio = p1["cambio_desde_2013"]
    sup, inter, profu = "Superficial (<70 km)", "Intermedio (70-300 km)", "Profundo (>300 km)"
    m7_sup = m7[m7["clase_profundidad"] == sup]
    m7_prof = m7[m7["clase_profundidad"] == profu]
    ciudades_m7_sup = ", ".join(dict.fromkeys(m7_sup["localidad"]))
    ciudades_m7_prof = ", ".join(dict.fromkeys(m7_prof["localidad"]))
    top10_sur = sum(1 for c in p2["top10_ciudades"] if c["zona"] == "Sur")
    total_m6 = sum(z["sismos_m6_o_mas"] for z in p3["por_zona"])
    medianas_mag = [z["magnitud_mediana"] for z in p3["por_zona"]]
    top1 = p2["top10_ciudades"][0]
    paises = ", ".join(f"{('otros' if k == 'Otro' else k)} {num(v)}"
                       for k, v in resumen["paises_descartados"].items())
    paises = (paises.replace("Brazil", "Brasil"))
    n_anios = mensual["mes"].str[:4].nunique()
    svg_sismo, _ = cargar_sismograma()(mensual, picos)

    filas_limpieza = "".join(
        f"<tr><td class='n'>{p['paso'].split('_', 1)[0]}</td><td>{escape(p['descripcion'])}</td>"
        f"<td class='n'>{num(p['filas_antes'])}</td><td class='n'>{num(p['filas_despues'])}</td></tr>"
        for p in resumen["pasos"])

    video = (f'<a href="{URL_VIDEO}">{URL_VIDEO}</a>' if URL_VIDEO
             else "<span class='pendiente'>[pegar aquí el enlace del video]</span>")

    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<title>Sismos en el Perú, 2000–2026 · Informe del trabajo final</title>
<style>
@page {{ size: A4; margin: 2cm 2.1cm 2cm;
  @bottom-right {{ content: counter(page); font: 9pt "Segoe UI", sans-serif; color: #475266; }} }}
@page :first {{ @bottom-right {{ content: none; }} }}
* {{ box-sizing: border-box; }}
body {{ font-family: "Segoe UI", system-ui, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #1c2533; margin: 0; }}
h1, h2, h3 {{ color: #10233f; line-height: 1.2; }}
h2 {{ font-size: 15pt; margin: 18pt 0 6pt; padding-bottom: 3pt; border-bottom: 1.5pt solid #10233f; break-after: avoid; }}
h3 {{ font-size: 11.5pt; margin: 11pt 0 3pt; break-after: avoid; }}
p {{ margin: 0 0 6pt; text-align: justify; hyphens: auto; }}
a {{ color: #0f4a96; }}
ul, ol {{ margin: 0 0 6pt; padding-left: 16pt; }}
li {{ margin-bottom: 3pt; }}
table {{ border-collapse: collapse; width: 100%; font-size: 9pt; margin: 4pt 0 8pt; break-inside: avoid; }}
th, td {{ border-bottom: 0.6pt solid #dfe5ee; padding: 2.5pt 5pt; text-align: left; vertical-align: top; }}
thead th {{ background: #f2f5f9; color: #10233f; }}
td.n, th.n {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
figure {{ margin: 6pt 0 8pt; text-align: center; break-inside: avoid; }}
figure img {{ max-width: 100%; }}
figcaption {{ font-size: 8.5pt; color: #475266; text-align: left; margin-top: 2pt; }}
code {{ font-family: Consolas, monospace; font-size: 9pt; }}
.pendiente {{ background: #fff3cd; padding: 0 3pt; }}
.dos {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12pt; align-items: start; }}
.enlaces td:first-child {{ width: 32%; font-weight: 600; color: #10233f; }}
/* Carátula */
.caratula {{ height: 25.5cm; display: flex; flex-direction: column; break-after: page; }}
.caratula .inst {{ font-size: 11pt; letter-spacing: .02em; color: #475266; }}
.caratula h1 {{ font-size: 28pt; margin: 3.2cm 0 8pt; letter-spacing: -0.02em; }}
.caratula .sub {{ font-size: 13pt; color: #1c2533; margin: 0 0 18pt; max-width: 15cm; text-align: left; }}
.caratula svg {{ width: 100%; height: auto; margin: 6pt 0 0; }}
.caratula .traza {{ fill: none; stroke: #10233f; stroke-width: 1.1; }}
.caratula .base, .caratula .marca {{ stroke: #b8c2d1; stroke-width: 1; }}
.caratula .anio {{ font-size: 12px; fill: #475266; text-anchor: middle; }}
.caratula .pico {{ fill: #f47230; }}
.caratula .nota-pico {{ font-size: 12px; fill: #10233f; font-weight: 600; }}
.caratula table {{ margin-top: auto; font-size: 11pt; width: 100%; }}
.caratula th {{ width: 4.2cm; color: #10233f; font-weight: 600; }}
.caratula th, .caratula td {{ padding: 5pt 4pt; }}
</style></head><body>

<section class="caratula">
  <div class="inst">ISIL · Trabajo final</div>
  <h1>Sismos en el Perú, 2000–2026</h1>
  <p class="sub">Dónde, con qué frecuencia y con qué intensidad ocurren los sismos de magnitud 4 o más,
  y qué zonas concentran la mayor actividad. Análisis del catálogo del USGS con Python.</p>
  {svg_sismo}
  <table>
    <tr><th>Curso</th><td>{CURSO}</td></tr>
    <tr><th>NRC</th><td>{NRC}</td></tr>
    <tr><th>Título del trabajo</th><td>Sismos en el Perú, 2000–2026: análisis del catálogo del USGS</td></tr>
    <tr><th>Docente</th><td>{DOCENTE}</td></tr>
    <tr><th>Estudiante</th><td>{ESTUDIANTE}</td></tr>
    <tr><th>Periodo</th><td>{PERIODO}</td></tr>
    <tr><th>Fecha</th><td>{FECHA}</td></tr>
  </table>
</section>

<h2>1. Pregunta, datos y alcance</h2>
<p><b>Pregunta principal.</b> ¿Dónde, con qué frecuencia y con qué intensidad ocurren los sismos de
magnitud 4 o más en el Perú entre 2000 y 2026, y qué zonas concentran la mayor actividad?</p>
<p><b>Para quién y qué decisión apoya.</b> El resultado está pensado para quienes gestionan el riesgo de
desastres (INDECI, gobiernos regionales y municipales) y para colegios y empresas que planifican
simulacros o infraestructura. Les ayuda a decidir <b>en qué zonas priorizar la preparación</b> según la
frecuencia, la magnitud y la profundidad de los sismos registrados.</p>
<p><b>Preguntas de análisis.</b></p>
<table><thead><tr><th>#</th><th>Pregunta</th><th>Cálculo</th><th>Gráfico</th></tr></thead><tbody>
<tr><td>P1</td><td>¿La cantidad anual de sismos es estable o hay años atípicos? ¿Qué sismo principal explica cada pico?</td><td>Conteo anual, media, mediana, regla Q3 + 1.5·IQR, réplicas probables</td><td>Barras por año (Fig. 1)</td></tr>
<tr><td>P2</td><td>¿Qué zonas y ciudades de referencia concentran más sismos, y cuál es su porcentaje del total?</td><td>Conteo y % por zona y por ciudad</td><td>Mapa y top 10 (Fig. 2 y 3)</td></tr>
<tr><td>P3</td><td>¿Qué tan profundos y fuertes son los sismos en cada zona, y en cuál predominan los superficiales?</td><td>% por clase de profundidad, medianas, correlación</td><td>Barras al 100 % y boxplot (Fig. 4)</td></tr>
<tr><td>P4</td><td>¿Dónde y a qué profundidad ocurrieron los sismos de magnitud 7 o más?</td><td>Conteo por zona y clase de profundidad</td><td>Corte de profundidad (Fig. 5)</td></tr>
</tbody></table>
<p><b>Fuente y obtención.</b> Los datos provienen del catálogo ComCat del Servicio Geológico de los Estados
Unidos (USGS), consultado mediante su API pública FDSN Event Web Service. El script
<code>01_obtener.py</code> descargó el 19/12/2026 todos los sismos de magnitud 4 o más entre el 01/01/2000 y
el 18/12/2026 dentro de un rectángulo que cubre el Perú (latitud −18.5° a 0°, longitud −82° a −68°). Se
obtuvieron {num(resumen['registros_iniciales'])} registros con 22 columnas.</p>
<p><b>Permiso de uso.</b> Los datos del USGS son de dominio público: no requieren cuenta ni pago y pueden
usarse citando la fuente. No contienen datos personales.</p>
<p><b>Variables principales.</b> Fecha y hora del sismo (UTC, convertida a hora de Lima), latitud y longitud
del epicentro, profundidad (km), magnitud y tipo de magnitud, y lugar de referencia (texto del USGS, por
ejemplo "16 km WSW of Atiquipa, Peru"). A partir de ellas se crearon la <b>zona</b> por latitud (Norte
&gt; −8°, Centro −8° a −14°, Sur &lt; −14°), la <b>clase de profundidad</b> (superficial &lt; 70 km,
intermedio 70–300 km, profundo &gt; 300 km) y la <b>ciudad de referencia</b> (la localidad del texto del USGS).</p>
<p><b>Alcance.</b> Es un análisis descriptivo del periodo {g['periodo']}. No busca predecir sismos ni
estimar el riesgo de cada ciudad.</p>

<h2>2. Procesamiento y análisis</h2>
<h3>Limpieza</h3>
<p>El script <code>02_limpiar.py</code> aplica nueve pasos y registra las filas antes y después de cada uno.
El archivo pasó de <b>{num(resumen['registros_iniciales'])} a {num(resumen['registros_finales'])}
registros</b>. Los datos llegaron sin duplicados ni faltantes en las columnas clave; la reducción viene
del paso 6, que quita los {num(resumen['registros_eliminados'])} sismos de países vecinos que caen dentro
del rectángulo ({paises}).</p>
<table><thead><tr><th class="n">#</th><th>Paso</th><th class="n">Antes</th><th class="n">Después</th></tr></thead>
<tbody>{filas_limpieza}</tbody></table>
<p>Al final, el script comprueba con <code>assert</code> que no haya duplicados ni nulos en las columnas
clave, que todas las magnitudes estén entre {resumen['comprobaciones']['magnitud_min']:.1f} y
{resumen['comprobaciones']['magnitud_max']:.1f} y que todos los registros mencionen al Perú.</p>

<h3>Cálculos</h3>
<p><code>03_analizar.py</code> calcula estadísticas descriptivas: conteos y porcentajes por año, zona y
ciudad; media, mediana, desviación estándar, cuartiles y rango intercuartílico; y la correlación de
Pearson y Spearman entre profundidad y magnitud. La magnitud media es {g['magnitud_media']:.2f} (mediana
{g['magnitud_mediana']:.1f}, máxima {g['magnitud_max']:.1f}) y la profundidad mediana,
{g['profundidad_mediana_km']:.1f} km. Para explicar los picos de P1, el script cuenta las
<b>réplicas probables</b>: los sismos a menos de 300 km del sismo principal en los 90 días siguientes
(distancia de Haversine).</p>

<h3>Visualizaciones e interpretación</h3>
{figura("g1_sismos_por_anio.png", 1, "P1. Sismos por año, con la mediana y el umbral de año atípico.")}
<p><b>P1.</b> La cantidad anual es estable: mediana de {num(p1['mediana_anual'])} sismos por año (media
{num(p1['media_anual'], 1)}, desviación estándar {num(p1['desviacion_anual'], 1)}). Con la regla
Q3 + 1.5·IQR (umbral {num(p1['umbral_atipico'], 1)}) <b>solo {atipico['anio']} es atípico</b>, con
{num(atipico['sismos_del_anio'])} sismos: el {atipico['pct_del_anio']:.1f}% fueron réplicas probables del
terremoto de {escape(atipico['ciudad_principal'])} (M{atipico['magnitud_principal']:.1f}). Los siguientes años
más altos son {altos[0]['anio']} ({num(altos[0]['sismos_del_anio'])}; {escape(altos[0]['ciudad_principal'])},
M{altos[0]['magnitud_principal']:.1f}, {altos[0]['pct_del_anio']:.1f}% de réplicas) y {altos[1]['anio']}
({num(altos[1]['sismos_del_anio'])}; un sismo profundo de {altos[1]['profundidad_principal_km']:.0f} km con
solo {altos[1]['pct_del_anio']:.1f}% de réplicas).</p>

<div class="dos">
{figura("g2_mapa_epicentros.png", 2, "P2 y P4. Epicentros por zona; las estrellas son los sismos de magnitud 7 o más.")}
<div>
{figura("g3_top10_ciudades.png", 3, "P2. Las 10 ciudades de referencia con más sismos.")}
<p><b>P2.</b> La zona <b>Sur concentra el {zonas['Sur']['pct_del_total']:.1f}%</b> de los sismos, seguida del
Centro ({zonas['Centro']['pct_del_total']:.1f}%) y el Norte ({zonas['Norte']['pct_del_total']:.1f}%). Los
epicentros dibujan la costa, donde la placa de Nazca se hunde bajo la Sudamericana. Las 10 ciudades de
referencia con más sismos suman el {p2['pct_top10_del_total']:.1f}% del total; {top10_sur} están en el Sur
y la primera es {escape(top1['localidad'])} ({num(top1['sismos'])} sismos).</p>
</div>
</div>

{figura("g4_profundidad_por_zona.png", 4, "P3. Clase de profundidad por zona (izquierda) y distribución de la profundidad (derecha).")}
<p><b>P3.</b> Los sismos superficiales predominan en el Norte ({clase['Norte'][sup]:.1f}%) y el Centro
({clase['Centro'][sup]:.1f}%). El Sur tiene más sismos intermedios ({clase['Sur'][inter]:.1f}%) y la mayor
profundidad mediana ({prof['Sur']['profundidad_mediana_km']:.1f} km frente a
{prof['Norte']['profundidad_mediana_km']:.1f} km en el Norte). La magnitud mediana es similar en las tres
zonas (entre {min(medianas_mag):.1f} y {max(medianas_mag):.1f}) y la correlación entre profundidad y
magnitud es débil (Pearson {p3['correlacion_pearson_profundidad_magnitud']:.2f}; Spearman
{p3['correlacion_spearman_profundidad_magnitud']:.2f}).</p>

{figura("g6_perfil_profundidad.png", 5, "P4. Corte de profundidad por zona: longitud (de oeste a este) y profundidad.", "92%")}
<p><b>P4.</b> Hubo {p4['total_m7']} sismos de magnitud 7 o más: {p4['m7_por_zona']['Sur']} en el Sur,
{p4['m7_por_zona']['Centro']} en el Centro y {p4['m7_por_zona']['Norte']} en el Norte;
{p4['m7_por_clase_profundidad'][sup]} superficiales, {p4['m7_por_clase_profundidad'][inter]} intermedios y
{p4['m7_por_clase_profundidad'][profu]} profundos. El corte muestra que en las tres zonas los sismos se hacen
más profundos hacia el este: los M≥7 superficiales están del lado de la costa ({escape(ciudades_m7_sup)}),
los intermedios más al interior y los profundos, de más de 600 km, en {escape(ciudades_m7_prof)}.</p>

<h3>Herramientas</h3>
<p>Lenguaje <b>Python 3.14</b> con <b>pandas</b> y NumPy (limpieza y cálculos), <b>Matplotlib</b> (gráficos
para este informe), <b>Plotly</b> (gráficos interactivos de la página) y kaleido (exportar el mapa). El
desarrollo se hizo con el agente de programación <b>Claude Code</b>, usando la skill
<b>inicia-tu-proyecto-datos</b> para los archivos de arranque (<code>especificacion.md</code>,
<code>datos.md</code>, <code>AGENTS.md</code>, <code>memory.md</code>), la skill <b>Impeccable</b> para el
diseño de la página y una guía de visualización de datos para la paleta de colores. Con el navegador
integrado de Claude Code (MCP) se revisó la página publicada. El código se versionó con Git, se subió a
GitHub con GitHub CLI y la página se publicó con GitHub Pages.</p>

<h2>3. Hallazgos y limitaciones</h2>
<ol>
<li><b>El Sur es la zona con más sismos, aunque no concentra la mayoría de los más fuertes.</b> Tiene el
{zonas['Sur']['pct_del_total']:.1f}% de los sismos y {top10_sur} de las 10 ciudades de referencia con más
sismos. En los sismos fuertes su peso es menor: {p4['m7_por_zona']['Sur']} de los {p4['total_m7']} M≥7 y
{prof['Sur']['sismos_m6_o_mas']} de los {total_m6} M≥6, cerca de la mitad.</li>
<li><b>Los dos años con más sismos coinciden con grandes terremotos superficiales y sus réplicas.</b> Las
réplicas probables de {escape(atipico['ciudad_principal'])} {atipico['anio']} (M{atipico['magnitud_principal']:.1f})
y {escape(altos[0]['ciudad_principal'])} {altos[0]['anio']} (M{altos[0]['magnitud_principal']:.1f}) son el
{atipico['pct_del_anio']:.0f}% y el {altos[0]['pct_del_anio']:.0f}% de los sismos de su año. Tras el sismo
profundo de {altos[1]['anio']} ({altos[1]['profundidad_principal_km']:.0f} km) fueron solo el
{altos[1]['pct_del_anio']:.0f}%. Fuera de esos picos, el conteo anual es más alto desde {cambio['anio_corte']}
(mediana de {cambio['mediana_despues']:.0f} sismos por año frente a {cambio['mediana_antes']:.0f} en
{mensual['mes'].iloc[0][:4]}–{cambio['anio_corte'] - 1}); podría deberse a cambios en la detección, y este
análisis no permite confirmarlo.</li>
<li><b>La costa centro-sur es la prioridad para la preparación.</b> Frente a Ica y Arequipa
({escape(ciudades_m7_sup)}) ocurrieron los {len(m7_sup)} sismos M≥7 superficiales del periodo, y los dos más
fuertes dejaron más de un centenar de réplicas cada uno ({num(atipico['replicas_probables_en_el_anio'])} y
{num(altos[0]['replicas_probables_en_el_anio'])} réplicas probables). El Norte tiene la mayor proporción de
sismos superficiales ({clase['Norte'][sup]:.1f}%), pero ninguno de ellos llegó a magnitud 7.</li>
</ol>
<h3>Limitaciones</h3>
<ul>
<li><b>La detección cambia con el tiempo.</b> Desde {cambio['anio_corte']} el catálogo registra más sismos
por año. Podría deberse a cambios en la detección, pero este análisis no permite confirmarlo: la proporción de
sismos pequeños (M&lt;4.3) no aumentó ({cambio['pct_m_menor_4_3_antes']:.1f}% antes y
{cambio['pct_m_menor_4_3_despues']:.1f}% después). Comparar años distintos puede tener ese sesgo.</li>
<li><b>Las réplicas se estiman con una ventana fija</b> (90 días y 300 km), no con un método formal de
separación de réplicas (<i>declustering</i>): la relación entre un pico y su sismo principal es una asociación.</li>
<li><b>Las zonas se definen solo por latitud</b> y no distinguen costa, sierra y selva: por ejemplo,
{escape(ciudades_m7_prof)}, en la selva del sureste, queda en el {escape(m7_prof['zona'].iloc[0])}.</li>
<li><b>La ciudad de referencia es la localidad más cercana según el USGS</b>, no la ciudad afectada. En los
sismos en el mar es un pueblo costero, y algunos nombres se repiten: {escape(p2['ciudades_en_las_tres_zonas'][0])}
aparece en las tres zonas.</li>
<li><b>El catálogo tiene límites.</b> El USGS es internacional y el Instituto Geofísico del Perú (IGP)
registra más sismos pequeños. Las magnitudes mezclan escalas (la mayoría <i>mb</i>) y 2026 llega solo hasta
el 15/12.</li>
<li><b>{n_anios} años es poco para los grandes sismos.</b> Solo hubo {p4['total_m7']} de magnitud 7 o más, y
los terremotos grandes se repiten en escalas de décadas o siglos.</li>
<li><b>Se mide la amenaza, no el riesgo.</b> No se considera dónde vive la gente, el tipo de suelo ni la
calidad de las construcciones. Además, el análisis describe el pasado y no predice sismos.</li>
</ul>
<h3>Consideración ética</h3>
<p>Un análisis de sismos puede generar alarma o una falsa tranquilidad si se comunica mal. Por eso los
resultados se presentan sin alarmismo, citando la fuente, y aclarando dos cosas. Primero, una ciudad de
referencia con muchos sismos no es necesariamente un lugar más peligroso para vivir, y señalarla así
estigmatizaría a esa comunidad. Segundo, que una zona tenga menos sismos registrados no significa que esté
libre de riesgo: Lima, por ejemplo, es la ciudad más poblada del país. Los datos son públicos, no contienen
información personal, y el uso de IA en el proyecto queda declarado.</p>

<h2>4. Aprendizaje del curso y aporte de la IA</h2>
<p><b>Contribución del curso.</b> El curso me dio el recorrido completo de un proyecto de datos
(obtener, limpiar, analizar, visualizar y publicar) y el criterio para cada etapa: revisar tipos, faltantes
y duplicados antes de analizar; registrar cuántos registros quedan después de cada paso; usar estadísticas
descriptivas robustas como la mediana y el rango intercuartílico para identificar años atípicos; elegir el
gráfico según la pregunta, con título, ejes y fuente; y publicar el trabajo en un repositorio ordenado con
README, para que otra persona pueda revisarlo y reproducirlo.</p>
<p><b>Un aporte específico de la IA.</b> Antes de escribir el análisis de P1 pedí ver el código. La IA
propuso marcar como atípicos los años por encima de Q3 + 1.5·IQR y comprobar si los picos se explicaban por
réplicas. Con esa regla, {altos[0]['anio']} ({num(altos[0]['sismos_del_anio'])} sismos) no superaba el umbral
({num(p1['umbral_atipico'], 1)}), aunque fue el año del terremoto de {escape(altos[0]['ciudad_principal'])}. La IA
ofreció dos caminos: cambiar el criterio para que {altos[0]['anio']} entrara, o mantener la regla.</p>
<p><b>Qué acepté y qué modifiqué.</b> Decidí <b>mantener la regla del IQR</b> y mostrar los tres años con
más sismos como contexto, porque cambiar el criterio para obtener el resultado esperado no sería correcto.
También reescribí los hallazgos y las limitaciones con mis palabras; la IA revisó cada cifra contra los datos
y acepté tres ajustes, por ejemplo presentar la "mejor detección" desde {cambio['anio_corte']} como una
posibilidad no confirmada, porque la proporción de sismos pequeños no aumentó.</p>
<p><b>Cómo comprobé que el resultado era correcto.</b> Verifiqué que la descarga tuviera los mismos
{num(resumen['registros_iniciales'])} registros que reporta la API y que la suma del conteo anual diera
{num(g['total_sismos'])}, igual al total limpio. Al revisar las réplicas de {altos[1]['anio']} vimos que la
ventana de 90 días se cortaba el 31 de diciembre; se corrigió para buscar en todo el catálogo
({altos[1]['replicas_probables_90d']} réplicas en 90 días, {altos[1]['replicas_probables_en_el_anio']} dentro del
año). Todo el proceso quedó registrado en <code>memory.md</code>, con lo que pidió el usuario, lo que hizo la
IA, lo que se aceptó o cambió y cómo se comprobó.</p>

<h2>5. Enlaces del proyecto</h2>
<table class="enlaces">
<tr><td>Repositorio de GitHub (código y datos)</td><td><a href="{URL_REPO}">{URL_REPO}</a></td></tr>
<tr><td>Página publicada con los resultados</td><td><a href="{URL_PAGINA}">{URL_PAGINA}</a></td></tr>
<tr><td>Registro del trabajo con IA (<code>memory.md</code>)</td><td><a href="{URL_MEMORIA}">{URL_MEMORIA}</a></td></tr>
</table>
<p><b>Referencia.</b> U.S. Geological Survey. (2026). <i>Earthquake catalog (ComCat), FDSN Event Web
Service</i> [Conjunto de datos]. <a href="{URL_API}">{URL_API}</a></p>

<h2 style="break-before: page">Anexo. Video de presentación</h2>
<p>Enlace del video: {video}</p>
</body></html>
"""


def imprimir_pdf(html: Path, pdf: Path) -> None:
    edge = next((e for e in EDGE if e.exists()), None)
    if edge is None:
        print("  No se encontró Microsoft Edge: abre informe.html en el navegador e imprímelo como PDF.")
        return
    subprocess.run([str(edge), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", html.as_uri()], check=True, capture_output=True, timeout=120)
    paginas = pdf.read_bytes().count(b"/Type /Page") - pdf.read_bytes().count(b"/Type /Pages")
    print(f"  -> {pdf.relative_to(RAIZ)} ({paginas} páginas, {pdf.stat().st_size / 1024:,.0f} KB)")


def main() -> None:
    est = json.loads((OUTPUTS / "estadisticas.json").read_text(encoding="utf-8"))
    resumen = json.loads((OUTPUTS / "resumen_limpieza.json").read_text(encoding="utf-8"))
    m7 = pd.read_csv(OUTPUTS / "p4_sismos_m7.csv", encoding="utf-8-sig")
    mensual = pd.read_csv(OUTPUTS / "p1_conteo_mensual.csv", encoding="utf-8-sig")

    INFORME.mkdir(exist_ok=True)
    html = INFORME / "informe.html"
    html.write_text(construir_html(est, resumen, m7, mensual), encoding="utf-8")
    print(f"  -> {html.relative_to(RAIZ)}")
    imprimir_pdf(html, INFORME / "informe_sismos_peru.pdf")


if __name__ == "__main__":
    main()
