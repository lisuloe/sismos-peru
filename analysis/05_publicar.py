"""
Etapa 6 - Publicación.

Arma la página web estática docs/index.html usando SOLO lo que generaron
los scripts anteriores en outputs/:
  - outputs/estadisticas.json        -> cifras de los textos
  - outputs/resumen_limpieza.json    -> tabla de limpieza (antes / después)
  - outputs/p4_sismos_m7.csv         -> tabla de sismos M>=7
  - outputs/graficos/*.html          -> gráficos interactivos (se copian a docs/graficos/)

GitHub Pages publica la carpeta docs/.

Ejecutar desde la raíz del proyecto:
    py analysis/05_publicar.py
"""

import json
import shutil
from html import escape
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
OUTPUTS = RAIZ / "outputs"
DOCS = RAIZ / "docs"

AUTOR = "Luis Rodríguez Ruiz"
CURSO = "Fundamentos de Ciencia de Datos · ISIL · 2026-20"
URL_REPO = "https://github.com/lisuloe/sismos-peru"
URL_API = "https://earthquake.usgs.gov/fdsnws/event/1/"


def num(valor, decimales=0) -> str:
    """Formatea números con separador de miles: 5849 -> 5,849."""
    return f"{valor:,.{decimales}f}"


def iframe(nombre: str, alto: int, titulo: str) -> str:
    return (f'<iframe src="graficos/{nombre}" title="{escape(titulo)}" '
            f'loading="lazy" scrolling="no" style="height:{alto}px"></iframe>')


def tabla_limpieza(resumen: dict) -> str:
    filas = "".join(
        f"<tr><td>{escape(p['paso'].split('_', 1)[0])}</td><td>{escape(p['descripcion'])}</td>"
        f"<td class='n'>{num(p['filas_antes'])}</td><td class='n'>{num(p['filas_despues'])}</td>"
        f"<td class='n'>{num(p['filas_eliminadas'])}</td></tr>"
        for p in resumen["pasos"])
    return ("<div class='tabla'><table><thead><tr><th>#</th><th>Paso de limpieza</th>"
            "<th class='n'>Antes</th><th class='n'>Después</th><th class='n'>Eliminadas</th>"
            f"</tr></thead><tbody>{filas}</tbody></table></div>")


def tabla_m7(m7: pd.DataFrame) -> str:
    filas = "".join(
        f"<tr><td>{escape(f['fecha_local'][:10])}</td><td class='n'><b>{f['magnitud']:.1f}</b></td>"
        f"<td class='n'>{f['profundidad_km']:.0f}</td><td>{escape(f['clase_profundidad'].split(' (')[0])}</td>"
        f"<td>{escape(f['zona'])}</td><td>{escape(f['place'])}</td></tr>"
        for _, f in m7.iterrows())
    return ("<div class='tabla'><table><thead><tr><th>Fecha (hora de Lima)</th><th class='n'>Magnitud</th>"
            "<th class='n'>Profundidad (km)</th><th>Clase</th><th>Zona</th><th>Ubicación (USGS)</th>"
            f"</tr></thead><tbody>{filas}</tbody></table></div>")


def construir_html(est: dict, resumen: dict, m7: pd.DataFrame) -> str:
    g, p1, p2, p3, p4 = est["general"], est["p1"], est["p2"], est["p3"], est["p4"]
    zonas = {z["zona"]: z for z in p2["por_zona"]}
    prof = {z["zona"]: z for z in p3["por_zona"]}
    clase = {z["zona"]: z for z in p3["pct_clase_por_zona"]}
    picos = p1["anios_con_mas_sismos"]
    atipico = next(p for p in picos if p["es_atipico"])
    altos = [p for p in picos if not p["es_atipico"]]
    top10_sur = sum(1 for c in p2["top10_ciudades"] if c["zona"] == "Sur")
    m7_sup = m7[m7["clase_profundidad"].str.startswith("Superficial")]
    ciudades_m7_sup = ", ".join(dict.fromkeys(m7_sup["localidad"]))
    zona_top = max(zonas.values(), key=lambda z: z["sismos"])
    total_m6 = sum(z["sismos_m6_o_mas"] for z in p3["por_zona"])
    medianas_mag = [z["magnitud_mediana"] for z in p3["por_zona"]]

    def frase_pico(p: dict) -> str:
        return (f"<b>{p['anio']}</b> ({num(p['sismos_del_anio'])} sismos): el principal fue el de "
                f"<b>{escape(p['ciudad_principal'])}</b> (M{p['magnitud_principal']:.1f}, "
                f"{p['fecha_principal']}, {p['profundidad_principal_km']:.0f} km de profundidad). "
                f"En los 90 días siguientes hubo {num(p['replicas_probables_en_el_anio'])} sismos a menos "
                f"de 300 km ({p['pct_del_anio']:.1f}% del año); sin ellos, el año habría tenido "
                f"{num(p['sismos_sin_replicas'])}.")

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sismos en el Perú, 2000–2026 · Análisis del catálogo USGS</title>
<meta name="description" content="Dónde, con qué frecuencia y con qué intensidad ocurren los sismos de magnitud 4 o más en el Perú (2000–2026).">
<link rel="stylesheet" href="estilos.css">
</head>
<body>
<header class="portada">
  <div class="contenedor">
    <p class="antetitulo">Proyecto de ciencia de datos · {CURSO}</p>
    <h1>Sismos en el Perú, 2000–2026</h1>
    <p class="pregunta">¿Dónde, con qué frecuencia y con qué intensidad ocurren los sismos de
    magnitud 4 o más en el Perú, y qué zonas concentran la mayor actividad?</p>
    <div class="cifras">
      <div><span>{num(g['total_sismos'])}</span>sismos de magnitud ≥ 4 analizados</div>
      <div><span>{zona_top['pct_del_total']:.0f}%</span>ocurrieron en la zona {zona_top['zona']}</div>
      <div><span>{p4['total_m7']}</span>sismos de magnitud 7 o más</div>
      <div><span>{atipico['anio']}</span>único año atípico (Arequipa M{atipico['magnitud_principal']:.1f})</div>
    </div>
  </div>
</header>

<nav class="indice"><div class="contenedor">
  <a href="#datos">Datos</a><a href="#limpieza">Limpieza</a><a href="#p1">P1 Años</a>
  <a href="#p2">P2 Zonas</a><a href="#p3">P3 Profundidad</a><a href="#p4">P4 M≥7</a>
  <a href="#hallazgos">Hallazgos</a><a href="#metodo">Método</a>
</div></nav>

<main class="contenedor">

<section id="datos">
  <h2>Pregunta, usuarios y datos</h2>
  <p><b>Para quién:</b> responsables de gestión del riesgo de desastres (INDECI, gobiernos regionales
  y municipales), directores de colegios y empresas que planifican simulacros o infraestructura.
  <b>Decisión que apoya:</b> en qué zonas priorizar la preparación (simulacros, señalización y revisión
  de edificaciones) según la frecuencia, la magnitud y la profundidad de los sismos registrados.</p>
  <p><b>Fuente:</b> catálogo de sismos <a href="{URL_API}">ComCat del Servicio Geológico de los
  Estados Unidos (USGS)</a>, descargado con un script de Python desde su API pública el 19/12/2026.
  Los datos son de dominio público, no requieren cuenta ni pago y no contienen datos personales.
  Periodo: {g['periodo']}. Variables principales: fecha y hora, latitud, longitud,
  profundidad (km), magnitud y lugar de referencia.</p>
</section>

<section id="limpieza">
  <h2>Limpieza de los datos</h2>
  <p>El archivo descargado tenía <b>{num(resumen['registros_iniciales'])} registros</b>; tras la limpieza
  quedaron <b>{num(resumen['registros_finales'])}</b>. Los datos del USGS llegan sin duplicados ni
  faltantes en las columnas clave; la principal reducción viene de quitar los
  {num(resumen['registros_eliminados'])} sismos de países vecinos que caen dentro del rectángulo de descarga.</p>
  {tabla_limpieza(resumen)}
</section>

<section id="p1">
  <h2>P1. ¿La cantidad anual de sismos es estable o hay años atípicos?</h2>
  {iframe("g1_sismos_por_anio.html", 520, "Sismos por año")}
  <div class="lectura">
    <p>El número de sismos por año es bastante estable: mediana de <b>{num(p1['mediana_anual'])}</b>
    y media de {num(p1['media_anual'], 1)} (desviación estándar {num(p1['desviacion_anual'], 1)}).
    Con la regla del rango intercuartílico (Q3 + 1.5·IQR = {num(p1['umbral_atipico'], 1)}),
    <b>solo {atipico['anio']} es un año atípico</b>.</p>
    <ul>
      <li>{frase_pico(atipico)}</li>
      {''.join(f'<li>{frase_pico(p)} No supera el umbral: es un año alto, no atípico.</li>' for p in altos)}
    </ul>
    <p>Los picos de {atipico['anio']} y {altos[0]['anio']} se explican en gran parte por las réplicas
    de un terremoto grande y superficial. El de {altos[1]['anio']} fue profundo y casi no tuvo réplicas:
    ese año fue alto por la suma de muchos sismos moderados.</p>
  </div>
</section>

<section id="p2">
  <h2>P2. ¿Qué zonas y ciudades de referencia concentran más sismos?</h2>
  {iframe("g2_mapa_epicentros.html", 760, "Mapa de epicentros")}
  {iframe("g3_top10_ciudades.html", 500, "Top 10 ciudades de referencia")}
  <div class="lectura">
    <p>La zona <b>Sur concentra el {zonas['Sur']['pct_del_total']:.1f}%</b> de los sismos
    ({num(zonas['Sur']['sismos'])}), seguida del Centro ({zonas['Centro']['pct_del_total']:.1f}%)
    y el Norte ({zonas['Norte']['pct_del_total']:.1f}%). Las 10 ciudades de referencia con más sismos
    suman el {p2['pct_top10_del_total']:.1f}% del total y <b>{top10_sur} de ellas están en el Sur</b>.
    En el mapa, los epicentros dibujan la costa: es la zona donde la placa de Nazca se hunde bajo
    la Sudamericana.</p>
    <p class="nota">La "ciudad de referencia" es la localidad más cercana que asigna el USGS, no
    necesariamente la ciudad afectada. Zonas por latitud del epicentro: Norte (&gt; −8°),
    Centro (−8° a −14°) y Sur (&lt; −14°).</p>
  </div>
</section>

<section id="p3">
  <h2>P3. ¿Qué tan profundos y fuertes son los sismos en cada zona?</h2>
  {iframe("g4_profundidad_por_zona.html", 440, "Clase de profundidad por zona")}
  {iframe("g5_boxplot_profundidad.html", 480, "Profundidad por zona")}
  <div class="lectura">
    <p>Los sismos superficiales (menos de 70 km) predominan en el <b>Norte
    ({clase['Norte']['Superficial (<70 km)']:.1f}%)</b> y el <b>Centro
    ({clase['Centro']['Superficial (<70 km)']:.1f}%)</b>. El Sur tiene más sismos intermedios
    ({clase['Sur']['Intermedio (70-300 km)']:.1f}%) y la mayor profundidad mediana
    ({prof['Sur']['profundidad_mediana_km']:.0f} km frente a {prof['Norte']['profundidad_mediana_km']:.0f} km
    en el Norte) y además concentra más sismos de magnitud 6 o más
    ({prof['Sur']['sismos_m6_o_mas']} de {total_m6}).
    La magnitud mediana es similar en las tres zonas (entre {min(medianas_mag):.1f} y {max(medianas_mag):.1f}).</p>
    <p class="nota">Dato secundario: la correlación entre profundidad y magnitud es débil
    (Pearson {p3['correlacion_pearson_profundidad_magnitud']:.2f}; Spearman
    {p3['correlacion_spearman_profundidad_magnitud']:.2f}); la profundidad casi no anticipa la fuerza de un sismo.</p>
  </div>
</section>

<section id="p4">
  <h2>P4. ¿Dónde y a qué profundidad ocurrieron los sismos de magnitud 7 o más?</h2>
  <p>Se registraron <b>{p4['total_m7']} sismos de magnitud 7 o más</b> (estrellas negras en el mapa de P2):
  {p4['m7_por_zona']['Sur']} en el Sur, {p4['m7_por_zona']['Centro']} en el Centro y
  {p4['m7_por_zona']['Norte']} en el Norte. Por profundidad, {p4['m7_por_clase_profundidad']['Superficial (<70 km)']}
  fueron superficiales, {p4['m7_por_clase_profundidad']['Intermedio (70-300 km)']} intermedios y
  {p4['m7_por_clase_profundidad']['Profundo (>300 km)']} profundos. <b>Todos los superficiales ocurrieron
  frente a la costa centro-sur</b> ({escape(ciudades_m7_sup)}).</p>
  {tabla_m7(m7)}
</section>

<section id="hallazgos">
  <h2>Hallazgos</h2>
  <ol class="hallazgos">
    <li><b>El Sur es la zona más activa.</b> Concentra el {zonas['Sur']['pct_del_total']:.1f}% de los sismos,
    {top10_sur} de las 10 ciudades de referencia con más sismos, {p4['m7_por_zona']['Sur']} de los
    {p4['total_m7']} sismos M≥7 y {prof['Sur']['sismos_m6_o_mas']} de los {total_m6} sismos M≥6.</li>
    <li><b>Los dos años más altos se explican por terremotos grandes y superficiales.</b> Las réplicas
    probables de Arequipa {atipico['anio']} y {escape(altos[0]['ciudad_principal'])} {altos[0]['anio']}
    representan el {atipico['pct_del_anio']:.0f}% y el {altos[0]['pct_del_anio']:.0f}% de los sismos de su año;
    las del sismo profundo de {altos[1]['anio']}, solo el {altos[1]['pct_del_anio']:.0f}%.</li>
    <li><b>La costa centro-sur es la prioridad para la preparación.</b> Allí ocurrieron los
    {len(m7_sup)} sismos M≥7 superficiales del periodo, el tipo de terremoto que en este análisis
    generó cientos de réplicas.</li>
  </ol>
  <h3>Limitaciones y consideraciones éticas</h3>
  <ul>
    <li>Las réplicas se estiman con una ventana fija (90 días y 300 km), no con un método formal
    de separación de réplicas (<i>declustering</i>): la relación pico–sismo principal es una asociación.</li>
    <li>Las zonas se definen solo por latitud: no distinguen costa, sierra y selva.</li>
    <li>Se usa el catálogo internacional del USGS; el Instituto Geofísico del Perú (IGP) registra
    más sismos pequeños. Las magnitudes mezclan escalas (mayoría <i>mb</i>) y 2026 llega al 15/12.</li>
    <li>Este análisis describe el pasado: <b>no predice sismos</b>. Los resultados deben comunicarse
    sin alarmismo y citando la fuente. Los datos no contienen información personal.</li>
  </ul>
</section>

<section id="metodo">
  <h2>Cómo se hizo</h2>
  <p>Todo el proceso es reproducible con cinco scripts de Python:
  obtener (<code>01_obtener.py</code>) → limpiar (<code>02_limpiar.py</code>) →
  analizar (<code>03_analizar.py</code>) → visualizar (<code>04_visualizar.py</code>) →
  publicar (<code>05_publicar.py</code>). Esta página se genera automáticamente a partir de los
  resultados del código. Librerías: pandas, NumPy, Matplotlib, Plotly y kaleido. El proyecto se
  estructuró con la skill <i>inicia-tu-proyecto-datos</i> y se desarrolló con apoyo de Claude Code,
  revisando cada etapa.</p>
  <p><a class="boton" href="{URL_REPO}">Ver código y datos en GitHub</a></p>
</section>

</main>

<footer><div class="contenedor">
  <p><b>Fuente:</b> U.S. Geological Survey. (2026). <i>Earthquake catalog (ComCat), FDSN Event Web
  Service</i> [Conjunto de datos]. <a href="{URL_API}">{URL_API}</a></p>
  <p>{AUTOR} · Trabajo final · {CURSO}</p>
</div></footer>
</body>
</html>
"""


ESTILOS = """
:root {
  --tinta: #191919; --tinta-sec: #5c5c5c; --fondo: #f9f9f9; --superficie: #ffffff;
  --borde: #e3e3e3; --acento: #257de0; --acento-osc: #0f4a96; --sur: #00b894;
}
* { box-sizing: border-box; }
body { margin: 0; font-family: "Segoe UI", system-ui, -apple-system, Arial, sans-serif;
       color: var(--tinta); background: var(--fondo); line-height: 1.6; font-size: 17px; }
.contenedor { max-width: 1080px; margin: 0 auto; padding: 0 24px; }
a { color: var(--acento-osc); }
.portada { background: linear-gradient(135deg, #0e3d7e 0%, #1b64be 100%); color: #fff; padding: 56px 0 44px; }
.antetitulo { text-transform: uppercase; letter-spacing: .08em; font-size: 13px; opacity: .85; margin: 0; }
h1 { font-size: clamp(32px, 5vw, 50px); line-height: 1.1; margin: 10px 0 14px; }
.pregunta { font-size: 20px; max-width: 760px; margin: 0 0 32px; opacity: .95; }
.cifras { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; }
.cifras div { background: rgba(255,255,255,.12); border-radius: 10px; padding: 16px 18px; font-size: 14px; }
.cifras span { display: block; font-size: 34px; font-weight: 700; line-height: 1.1; margin-bottom: 4px; }
.indice { position: sticky; top: 0; background: var(--superficie); border-bottom: 1px solid var(--borde); z-index: 10; }
.indice .contenedor { display: flex; gap: 20px; overflow-x: auto; padding-top: 12px; padding-bottom: 12px; }
.indice a { text-decoration: none; color: var(--tinta-sec); font-size: 14px; white-space: nowrap; }
.indice a:hover { color: var(--acento-osc); }
section { background: var(--superficie); border: 1px solid var(--borde); border-radius: 12px;
          padding: 28px 32px; margin: 28px 0; }
h2 { font-size: 25px; margin: 0 0 16px; line-height: 1.25; }
h3 { font-size: 19px; margin: 26px 0 8px; }
iframe { width: 100%; border: 0; display: block; margin: 8px 0 16px; }
.lectura { border-left: 4px solid var(--acento); padding-left: 18px; }
.nota { color: var(--tinta-sec); font-size: 15px; }
.tabla { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; font-size: 15px; margin-top: 8px; }
th, td { padding: 9px 12px; border-bottom: 1px solid var(--borde); text-align: left; vertical-align: top; }
th { background: #f1f5fb; font-weight: 600; }
td.n, th.n { text-align: right; font-variant-numeric: tabular-nums; }
tbody tr:hover { background: #f7faff; }
.hallazgos li { margin-bottom: 10px; }
code { background: #f1f1f1; padding: 1px 6px; border-radius: 4px; font-size: 15px; }
.boton { display: inline-block; background: var(--acento-osc); color: #fff; padding: 10px 18px;
         border-radius: 8px; text-decoration: none; font-weight: 600; }
.boton:hover { background: var(--acento); }
footer { color: var(--tinta-sec); font-size: 14px; padding: 12px 0 40px; }
@media (max-width: 640px) { section { padding: 20px 18px; } body { font-size: 16px; } }
"""


def main() -> None:
    est = json.loads((OUTPUTS / "estadisticas.json").read_text(encoding="utf-8"))
    resumen = json.loads((OUTPUTS / "resumen_limpieza.json").read_text(encoding="utf-8"))
    m7 = pd.read_csv(OUTPUTS / "p4_sismos_m7.csv", encoding="utf-8-sig")

    # Copia los gráficos interactivos generados por 04_visualizar.py
    destino = DOCS / "graficos"
    destino.mkdir(parents=True, exist_ok=True)
    for archivo in sorted((OUTPUTS / "graficos").glob("*.html")):
        shutil.copy2(archivo, destino / archivo.name)
        print(f"  copiado: docs/graficos/{archivo.name}")

    (DOCS / "estilos.css").write_text(ESTILOS.strip() + "\n", encoding="utf-8")
    (DOCS / "index.html").write_text(construir_html(est, resumen, m7), encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")  # GitHub Pages sirve los archivos tal cual
    print("  -> docs/index.html")
    print("  -> docs/estilos.css")


if __name__ == "__main__":
    main()
