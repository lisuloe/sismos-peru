"""
Etapa 6 - Publicación.

Arma la página web estática en docs/ usando SOLO lo que generaron los
scripts anteriores en outputs/:
  - outputs/estadisticas.json        -> cifras de los textos
  - outputs/resumen_limpieza.json    -> tabla de limpieza (antes / después)
  - outputs/p1_conteo_mensual.csv    -> sismograma de la cabecera
  - outputs/p4_sismos_m7.csv         -> tabla de sismos M>=7
  - outputs/graficos/*.html          -> gráficos interactivos (se copian a docs/graficos/)

La página tiene una vista por sección (Inicio, Datos, P1-P4, Hallazgos,
Método) con pestañas y botones Anterior / Siguiente. GitHub Pages publica docs/.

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

AUTOR = "Luis Leoncio Rodríguez Ruiz"
CURSO = "Fundamentos de Ciencia de Datos · ISIL · 2026-20"
URL_REPO = "https://github.com/lisuloe/sismos-peru"
URL_API = "https://earthquake.usgs.gov/fdsnws/event/1/"

# Orden de las vistas: (id, texto de la pestaña, título completo)
VISTAS = [
    ("inicio", "Inicio", "Inicio"),
    ("datos", "Datos", "Datos y limpieza"),
    ("p1", "P1 · Años", "P1. Años atípicos"),
    ("p2", "P2 · Zonas", "P2. Zonas y ciudades"),
    ("p3", "P3 · Profundidad", "P3. Profundidad por zona"),
    ("p4", "P4 · M≥7", "P4. Sismos de magnitud 7 o más"),
    ("hallazgos", "Hallazgos", "Hallazgos y limitaciones"),
    ("metodo", "Método", "Cómo se hizo"),
]

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "set", "oct", "nov", "dic"]


def num(valor, decimales=0) -> str:
    """Formatea números con separador de miles: 5849 -> 5,849."""
    return f"{valor:,.{decimales}f}"


def grafico(nombre: str, alto: int, titulo: str) -> str:
    """Gráfico interactivo: el iframe se carga cuando se abre su vista (data-src)."""
    return (f'<figure class="grafico"><iframe data-src="graficos/{nombre}" title="{escape(titulo)}" '
            f'scrolling="no" style="height:{alto}px"></iframe>'
            f'<noscript><a href="graficos/{nombre}">Abrir el gráfico: {escape(titulo)}</a></noscript></figure>')


# ---------------------------------------------------------------------------
# Sismograma: cada trazo es un mes; su amplitud = número de sismos de ese mes
# ---------------------------------------------------------------------------
def sismograma(mensual: pd.DataFrame, picos: list) -> str:
    ancho, alto, centro, amp_max = 1000, 168, 78, 64
    x0, x1 = 14, 986
    maximo = mensual["sismos"].max()
    n = len(mensual)
    paso = (x1 - x0) / (n - 1)

    puntos = [f"{x0:.1f},{centro}"]
    for i, cantidad in enumerate(mensual["sismos"]):
        x = x0 + i * paso
        a = max(1.2, amp_max * cantidad / maximo)
        puntos.append(f"{x - paso / 4:.1f},{centro - a:.1f}")
        puntos.append(f"{x + paso / 4:.1f},{centro + a * 0.82:.1f}")
    puntos.append(f"{x1:.1f},{centro}")

    # Marcas de año cada 5 años
    marcas = []
    for i, mes in enumerate(mensual["mes"]):
        anio, m = mes.split("-")
        if m == "01" and int(anio) % 5 == 0:
            x = x0 + i * paso
            marcas.append(f'<line x1="{x:.1f}" y1="{alto - 22}" x2="{x:.1f}" y2="{alto - 16}" class="marca"/>'
                          f'<text x="{x:.1f}" y="{alto - 4}" class="anio">{anio}</text>')

    # Anotar los dos meses con más sismos con su sismo principal
    por_mes = {p["fecha_principal"][6:] + "-" + p["fecha_principal"][3:5]: p for p in picos}
    notas, textos = [], []
    for lado, (_, fila) in zip(("start", "start"), mensual.nlargest(2, "sismos").iterrows()):
        i = int(fila.name)
        x = x0 + i * paso
        y = centro - amp_max * fila["sismos"] / maximo
        anio, m = fila["mes"].split("-")
        p = por_mes.get(fila["mes"])
        detalle = f" · {p['ciudad_principal']} M{p['magnitud_principal']:.1f}" if p else ""
        texto = f"{MESES[int(m) - 1]} {anio}{detalle} · {num(fila['sismos'])} sismos en el mes"
        textos.append(texto)
        notas.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" class="pico"/>'
            f'<text x="{x + 9:.1f}" y="{y + 4:.1f}" text-anchor="{lado}" class="nota-pico">{escape(texto)}</text>')

    descripcion = (f"Sismograma de los sismos de magnitud 4 o más en el Perú por mes, de "
                   f"{mensual['mes'].iloc[0]} a {mensual['mes'].iloc[-1]}. Picos: {'; '.join(textos)}.")
    svg = (f'<svg class="sismograma" viewBox="0 0 {ancho} {alto}" role="img" aria-label="{escape(descripcion)}">'
           f'<line x1="{x0}" y1="{centro}" x2="{x1}" y2="{centro}" class="base"/>'
           f'<polyline points="{" ".join(puntos)}" class="traza" pathLength="1"/>'
           f'{"".join(marcas)}{"".join(notas)}</svg>')
    # En pantallas angostas las notas del SVG se ocultan y se muestran en texto
    picos_texto = f'<span class="picos-movil">Picos: {escape("; ".join(textos))}. </span>'
    return svg, picos_texto


def tabla_limpieza(resumen: dict) -> str:
    filas = "".join(
        f"<tr><td class='n'>{escape(p['paso'].split('_', 1)[0])}</td><td>{escape(p['descripcion'])}</td>"
        f"<td class='n'>{num(p['filas_antes'])}</td><td class='n'>{num(p['filas_despues'])}</td>"
        f"<td class='n{' destaca' if p['filas_eliminadas'] else ''}'>{num(p['filas_eliminadas'])}</td></tr>"
        for p in resumen["pasos"])
    return ("<div class='tabla'><table><thead><tr><th class='n'>#</th><th>Paso de limpieza</th>"
            "<th class='n'>Antes</th><th class='n'>Después</th><th class='n'>Eliminadas</th>"
            f"</tr></thead><tbody>{filas}</tbody></table></div>")


def tabla_m7(m7: pd.DataFrame) -> str:
    filas = "".join(
        f"<tr><td>{escape(f['fecha_local'][:10])}</td><td class='n'><b>{f['magnitud']:.1f}</b></td>"
        f"<td class='n'>{f['profundidad_km']:.0f}</td><td>{escape(f['clase_profundidad'].split(' (')[0])}</td>"
        f"<td>{escape(f['zona'])}</td><td>{escape(f['place'])}</td></tr>"
        for _, f in m7.iterrows())
    return ("<div class='tabla'><table><thead><tr><th>Fecha (Lima)</th><th class='n'>Magnitud</th>"
            "<th class='n'>Profundidad (km)</th><th>Clase</th><th>Zona</th><th>Ubicación (USGS)</th>"
            f"</tr></thead><tbody>{filas}</tbody></table></div>")


def navegacion_vista(indice: int) -> str:
    """Botones Anterior / Siguiente al final de cada vista."""
    partes = []
    if indice > 0:
        vid, _, titulo = VISTAS[indice - 1]
        partes.append(f'<a class="ant" href="#{vid}"><span>Anterior</span>{escape(titulo)}</a>')
    else:
        partes.append("<span></span>")
    if indice < len(VISTAS) - 1:
        vid, _, titulo = VISTAS[indice + 1]
        partes.append(f'<a class="sig" href="#{vid}"><span>Siguiente</span>{escape(titulo)}</a>')
    return f'<nav class="pasos" aria-label="Navegación entre secciones">{"".join(partes)}</nav>'


def construir_html(est: dict, resumen: dict, m7: pd.DataFrame, mensual: pd.DataFrame) -> str:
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
    m7_prof = m7[m7["clase_profundidad"].str.startswith("Profundo")]
    ciudades_m7_prof = ", ".join(dict.fromkeys(m7_prof["localidad"]))
    total_m6 = sum(z["sismos_m6_o_mas"] for z in p3["por_zona"])
    medianas_mag = [z["magnitud_mediana"] for z in p3["por_zona"]]
    sup = "Superficial (<70 km)"
    svg_sismo, picos_movil = sismograma(mensual, picos)
    cambio = p1["cambio_desde_2013"]
    zona_m7_prof = m7_prof["zona"].iloc[0]
    nombre_repetido = p2["ciudades_en_las_tres_zonas"][0]
    n_anios = mensual["mes"].str[:4].nunique()

    # Comprobaciones: si los datos cambian y una frase deja de ser cierta, el script se detiene
    assert 2 * p4["m7_por_zona"]["Sur"] < p4["total_m7"], "El Sur ya tiene la mayoría de los M≥7"
    assert 2 * prof["Sur"]["sismos_m6_o_mas"] < total_m6, "El Sur ya tiene la mayoría de los M≥6"
    assert cambio["mediana_despues"] > cambio["mediana_antes"], "El conteo no subió desde 2013"
    assert min(atipico["replicas_probables_en_el_anio"], altos[0]["replicas_probables_en_el_anio"]) > 100
    assert clase["Norte"][sup] == max(c[sup] for c in clase.values()), "El Norte no es el más superficial"
    assert not ((m7_sup["zona"] == "Norte").any()), "Hay un M≥7 superficial en el Norte"
    assert m7_prof["zona"].nunique() == 1 and m7_prof["localidad"].nunique() == 1

    def frase_pico(p: dict) -> str:
        return (f"<b>{p['anio']}</b> · {num(p['sismos_del_anio'])} sismos. Sismo principal: "
                f"<b>{escape(p['ciudad_principal'])}</b>, M{p['magnitud_principal']:.1f}, "
                f"{p['fecha_principal']}, a {p['profundidad_principal_km']:.0f} km de profundidad. "
                f"En los 90 días siguientes hubo {num(p['replicas_probables_en_el_anio'])} sismos a menos "
                f"de 300 km ({p['pct_del_anio']:.1f}% del año); sin ellos, el año habría tenido "
                f"{num(p['sismos_sin_replicas'])}.")

    pestanas = "".join(f'<a href="#{vid}" data-vista="{vid}">{escape(texto)}</a>'
                       for vid, texto, _ in VISTAS)

    contenido = {}

    contenido["inicio"] = f"""
      <h2>La respuesta corta</h2>
      <ol class="respuesta">
        <li><a href="#p2">El Sur concentra la actividad.</a> Allí ocurrió el {zonas['Sur']['pct_del_total']:.1f}%
        de los {num(g['total_sismos'])} sismos de magnitud 4 o más registrados entre 2000 y 2026,
        y {p4['m7_por_zona']['Sur']} de los {p4['total_m7']} de magnitud 7 o más.</li>
        <li><a href="#p1">La cantidad anual es estable, salvo {atipico['anio']}.</a> La mediana es de
        {num(p1['mediana_anual'])} sismos por año; {atipico['anio']} superó el umbral de año atípico por las
        réplicas del terremoto de Arequipa (M{atipico['magnitud_principal']:.1f}).</li>
        <li><a href="#p4">Los terremotos grandes y superficiales están frente a la costa centro-sur.</a>
        Los {len(m7_sup)} sismos M≥7 de menos de 70 km ocurrieron allí: {escape(ciudades_m7_sup)}.</li>
      </ol>
      <h3>Para quién es este análisis</h3>
      <p>Para quienes gestionan el riesgo de desastres (INDECI, gobiernos regionales y municipales),
      directores de colegios y empresas que planifican simulacros o infraestructura. Ayuda a decidir
      <b>en qué zonas priorizar la preparación</b> según la frecuencia, la magnitud y la profundidad
      de los sismos registrados.</p>
      <table class="ficha">
        <tr><th>Fuente</th><td>USGS, catálogo ComCat (dominio público)</td></tr>
        <tr><th>Periodo</th><td>{g['periodo']}</td></tr>
        <tr><th>Registros</th><td>{num(resumen['registros_iniciales'])} descargados → {num(resumen['registros_finales'])} tras la limpieza</td></tr>
        <tr><th>Herramientas</th><td>Python: pandas, Matplotlib, Plotly</td></tr>
      </table>"""

    contenido["datos"] = f"""
      <h2>Datos y limpieza</h2>
      <p>Los datos provienen del catálogo de sismos <a href="{URL_API}">ComCat del Servicio Geológico de
      los Estados Unidos (USGS)</a> y se descargaron con un script de Python desde su API pública el
      19/12/2026. Son de dominio público, no requieren cuenta ni pago y no contienen datos personales.
      Variables principales: fecha y hora, latitud, longitud, profundidad (km), magnitud y lugar de referencia.</p>
      <p>El archivo descargado tenía <b>{num(resumen['registros_iniciales'])} registros</b> y tras la limpieza
      quedaron <b>{num(resumen['registros_finales'])}</b>. Los datos del USGS llegan sin duplicados ni
      faltantes en las columnas clave; la reducción viene de quitar los {num(resumen['registros_eliminados'])}
      sismos de países vecinos que caen dentro del rectángulo de descarga.</p>
      {tabla_limpieza(resumen)}"""

    contenido["p1"] = f"""
      <h2>P1. ¿La cantidad anual de sismos es estable o hay años atípicos?</h2>
      <p class="entrada">Es estable: mediana de <b>{num(p1['mediana_anual'])}</b> sismos por año y media de
      {num(p1['media_anual'], 1)} (desviación estándar {num(p1['desviacion_anual'], 1)}). Con la regla
      Q3 + 1.5·IQR (umbral {num(p1['umbral_atipico'], 1)}), <b>solo {atipico['anio']} es atípico</b>.</p>
      {grafico("g1_sismos_por_anio.html", 520, "Sismos por año")}
      <ul class="lista">
        <li>{frase_pico(atipico)}</li>
        {''.join(f'<li>{frase_pico(p)} No supera el umbral: es un año alto, no atípico.</li>' for p in altos)}
      </ul>
      <p>Los picos de {atipico['anio']} y {altos[0]['anio']} se explican en gran parte por las réplicas de un
      terremoto grande y superficial. El de {altos[1]['anio']} fue profundo y casi no tuvo réplicas: ese año
      fue alto por la suma de muchos sismos moderados.</p>"""

    contenido["p2"] = f"""
      <h2>P2. ¿Qué zonas y ciudades de referencia concentran más sismos?</h2>
      <p class="entrada">La zona <b>Sur concentra el {zonas['Sur']['pct_del_total']:.1f}%</b> de los sismos
      ({num(zonas['Sur']['sismos'])}), seguida del Centro ({zonas['Centro']['pct_del_total']:.1f}%) y el
      Norte ({zonas['Norte']['pct_del_total']:.1f}%).</p>
      {grafico("g2_mapa_epicentros.html", 760, "Mapa de epicentros")}
      <p>En el mapa, los epicentros dibujan la costa: es la zona donde la placa de Nazca se hunde bajo la
      Sudamericana. Las estrellas negras son los {p4['total_m7']} sismos de magnitud 7 o más.</p>
      {grafico("g3_top10_ciudades.html", 500, "Top 10 ciudades de referencia")}
      <p>Las 10 ciudades de referencia con más sismos suman el {p2['pct_top10_del_total']:.1f}% del total y
      <b>{top10_sur} de ellas están en el Sur</b>.</p>
      <p class="nota">La "ciudad de referencia" es la localidad más cercana que asigna el USGS, no
      necesariamente la ciudad afectada. Zonas por latitud del epicentro: Norte (&gt; −8°),
      Centro (−8° a −14°) y Sur (&lt; −14°).</p>"""

    contenido["p3"] = f"""
      <h2>P3. ¿Qué tan profundos y fuertes son los sismos en cada zona?</h2>
      <p class="entrada">Los superficiales (menos de 70 km) predominan en el <b>Norte
      ({clase['Norte'][sup]:.1f}%)</b> y el <b>Centro ({clase['Centro'][sup]:.1f}%)</b>.</p>
      {grafico("g4_profundidad_por_zona.html", 440, "Clase de profundidad por zona")}
      {grafico("g5_boxplot_profundidad.html", 480, "Profundidad por zona")}
      <p>El Sur tiene más sismos intermedios ({clase['Sur']['Intermedio (70-300 km)']:.1f}%) y la mayor
      profundidad mediana ({prof['Sur']['profundidad_mediana_km']:.0f} km frente a
      {prof['Norte']['profundidad_mediana_km']:.0f} km en el Norte), y además concentra más sismos de
      magnitud 6 o más ({prof['Sur']['sismos_m6_o_mas']} de {total_m6}). La magnitud mediana es similar
      en las tres zonas (entre {min(medianas_mag):.1f} y {max(medianas_mag):.1f}).</p>
      <p class="nota">Dato secundario: la correlación entre profundidad y magnitud es débil
      (Pearson {p3['correlacion_pearson_profundidad_magnitud']:.2f}; Spearman
      {p3['correlacion_spearman_profundidad_magnitud']:.2f}); la profundidad casi no anticipa la fuerza de un sismo.</p>"""

    contenido["p4"] = f"""
      <h2>P4. ¿Dónde y a qué profundidad ocurrieron los sismos de magnitud 7 o más?</h2>
      <p class="entrada">Hubo <b>{p4['total_m7']} sismos de magnitud 7 o más</b>:
      {p4['m7_por_zona']['Sur']} en el Sur, {p4['m7_por_zona']['Centro']} en el Centro y
      {p4['m7_por_zona']['Norte']} en el Norte. {p4['m7_por_clase_profundidad'][sup]} fueron superficiales,
      {p4['m7_por_clase_profundidad']['Intermedio (70-300 km)']} intermedios y
      {p4['m7_por_clase_profundidad']['Profundo (>300 km)']} profundos.</p>
      <p><b>Todos los superficiales ocurrieron frente a la costa centro-sur</b> ({escape(ciudades_m7_sup)}).
      En el <a href="#p2">mapa de P2</a> aparecen como estrellas negras.</p>
      <h3>Corte de profundidad</h3>
      <p>Este gráfico mira el país "de perfil": de oeste (mar) a este (selva) en el eje horizontal y la
      profundidad hacia abajo. En las tres zonas los sismos se hacen más profundos hacia el este, porque
      siguen a la placa de Nazca que se hunde bajo el continente. Los M≥7 superficiales están en el lado
      de la costa; los intermedios, más al interior; y los {len(m7_prof)} profundos
      ({escape(ciudades_m7_prof)}) en el extremo este.</p>
      {grafico("g6_perfil_profundidad.html", 900, "Corte de profundidad por zona")}
      <p class="nota">Pasa el mouse sobre una estrella para ver la fecha, la magnitud y la profundidad.
      Las zonas se separan por latitud, así que cada panel es una franja del país vista de lado.</p>
      <h3>Los {p4['total_m7']} sismos de magnitud 7 o más</h3>
      {tabla_m7(m7)}"""

    contenido["hallazgos"] = f"""
      <h2>Hallazgos</h2>
      <ol class="respuesta">
        <li><b>El Sur es la zona con más sismos, aunque no concentra la mayoría de los más fuertes.</b>
        Tiene el {zonas['Sur']['pct_del_total']:.1f}% de los sismos y {top10_sur} de las 10 ciudades de
        referencia con más sismos. En los sismos fuertes su peso es menor: {p4['m7_por_zona']['Sur']} de los
        {p4['total_m7']} M≥7 y {prof['Sur']['sismos_m6_o_mas']} de los {total_m6} M≥6, cerca de la mitad.</li>
        <li><b>Los dos años con más sismos coinciden con grandes terremotos superficiales y sus réplicas.</b>
        Las réplicas probables de {escape(atipico['ciudad_principal'])} {atipico['anio']}
        (M{atipico['magnitud_principal']:.1f}) y {escape(altos[0]['ciudad_principal'])} {altos[0]['anio']}
        (M{altos[0]['magnitud_principal']:.1f}) son el {atipico['pct_del_anio']:.0f}% y el
        {altos[0]['pct_del_anio']:.0f}% de los sismos de su año. Tras el sismo profundo de {altos[1]['anio']}
        ({altos[1]['profundidad_principal_km']:.0f} km) fueron solo el {altos[1]['pct_del_anio']:.0f}%.
        Fuera de esos picos, el conteo anual es más alto desde {cambio['anio_corte']} (mediana de
        {cambio['mediana_despues']:.0f} sismos por año frente a {cambio['mediana_antes']:.0f} en
        {mensual['mes'].iloc[0][:4]}–{cambio['anio_corte'] - 1});
        podría deberse a cambios en la detección, y este análisis no permite confirmarlo.</li>
        <li><b>La costa centro-sur es la prioridad para la preparación.</b> Frente a Ica y Arequipa
        ({escape(ciudades_m7_sup)}) ocurrieron los {len(m7_sup)} sismos M≥7 superficiales del periodo, y los
        dos más fuertes dejaron más de un centenar de réplicas cada uno
        ({num(atipico['replicas_probables_en_el_anio'])} y {num(altos[0]['replicas_probables_en_el_anio'])}
        réplicas probables). El Norte tiene la mayor proporción de sismos superficiales
        ({clase['Norte'][sup]:.1f}%), pero ninguno de ellos llegó a magnitud 7.</li>
      </ol>
      <h3>Limitaciones</h3>
      <ul class="lista">
        <li><b>La detección cambia con el tiempo.</b> Desde {cambio['anio_corte']} el catálogo registra más
        sismos por año que en la década anterior. Podría deberse a cambios en la detección, pero este análisis
        no permite confirmarlo: la proporción de sismos pequeños (M&lt;4.3) no aumentó
        ({cambio['pct_m_menor_4_3_antes']:.1f}% antes y {cambio['pct_m_menor_4_3_despues']:.1f}% después).
        Por eso, comparar años distintos puede tener ese sesgo.</li>
        <li><b>Las réplicas se estiman con una ventana fija</b> (90 días y 300 km), no con un método formal de
        separación de réplicas (<i>declustering</i>). La relación entre un pico y su sismo principal es una
        asociación.</li>
        <li><b>Las zonas se definen solo por latitud</b> y no distinguen costa, sierra y selva. Por ejemplo,
        {escape(ciudades_m7_prof)}, en la selva del sureste, queda en el {escape(zona_m7_prof)}.</li>
        <li><b>La "ciudad de referencia" es la localidad más cercana según el USGS</b>, no la ciudad afectada.
        En los sismos en el mar es un pueblo costero, y algunos nombres se repiten en el país: por ejemplo,
        {escape(nombre_repetido)} aparece en las tres zonas.</li>
        <li><b>El catálogo tiene límites.</b> El USGS es internacional y el Instituto Geofísico del Perú (IGP)
        registra más sismos pequeños. Las magnitudes mezclan escalas (la mayoría <i>mb</i>) y 2026 llega solo
        hasta el 15/12.</li>
        <li><b>{n_anios} años es poco para los grandes sismos.</b> Solo hubo {p4['total_m7']} de magnitud 7 o
        más, y los terremotos grandes se repiten en escalas de décadas o siglos.</li>
        <li><b>Se mide la amenaza, no el riesgo.</b> El análisis no considera dónde vive la gente, ni el tipo
        de suelo, ni la calidad de las construcciones. Además, describe el pasado y <b>no predice sismos</b>.</li>
      </ul>
      <h3>Consideración ética</h3>
      <p>Un análisis de sismos puede generar alarma o una falsa tranquilidad si se comunica mal. Por eso los
      resultados se presentan sin alarmismo, citando la fuente, y aclarando dos cosas. Primero, una ciudad de
      referencia con muchos sismos no es necesariamente un lugar más peligroso para vivir, y señalarla así
      estigmatizaría a esa comunidad. Segundo, que una zona tenga menos sismos registrados no significa que
      esté libre de riesgo: Lima, por ejemplo, es la ciudad más poblada del país. Los datos son públicos, no
      contienen información personal, y el uso de IA en el proyecto queda declarado.</p>"""

    contenido["metodo"] = f"""
      <h2>Cómo se hizo</h2>
      <p>Todo el proceso es reproducible con cinco scripts de Python, uno por etapa:</p>
      <table class="ficha">
        <tr><th>1. Obtener</th><td><code>01_obtener.py</code> descarga el catálogo desde la API del USGS</td></tr>
        <tr><th>2. Limpiar</th><td><code>02_limpiar.py</code> aplica 9 pasos y registra las filas antes y después</td></tr>
        <tr><th>3. Analizar</th><td><code>03_analizar.py</code> calcula las estadísticas de P1 a P4</td></tr>
        <tr><th>4. Visualizar</th><td><code>04_visualizar.py</code> genera los gráficos (PNG e interactivos)</td></tr>
        <tr><th>5. Publicar</th><td><code>05_publicar.py</code> arma esta página con los resultados del código</td></tr>
      </table>
      <p>Librerías: pandas, NumPy, Matplotlib, Plotly y kaleido. El proyecto se estructuró con la skill
      <i>inicia-tu-proyecto-datos</i>, el diseño de la página siguió la skill <i>Impeccable</i> y el
      desarrollo se hizo con apoyo de Claude Code, revisando cada etapa.</p>
      <p><a class="boton" href="{URL_REPO}">Ver código y datos en GitHub</a></p>
      <p class="nota">Cita de la fuente (APA): U.S. Geological Survey. (2026). <i>Earthquake catalog (ComCat),
      FDSN Event Web Service</i> [Conjunto de datos]. <a href="{URL_API}">{URL_API}</a></p>"""

    vistas_html = "".join(
        f'<section class="vista" id="{vid}" aria-label="{escape(titulo)}">{contenido[vid]}'
        f'{navegacion_vista(i)}</section>'
        for i, (vid, _, titulo) in enumerate(VISTAS))

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sismos en el Perú, 2000–2026 · Análisis del catálogo USGS</title>
<meta name="description" content="Dónde, con qué frecuencia y con qué intensidad ocurren los sismos de magnitud 4 o más en el Perú (2000–2026).">
<link rel="stylesheet" href="estilos.css">
<script>document.documentElement.classList.add("js");</script>
</head>
<body>
<header class="cabecera">
  <div class="contenedor">
    <h1>Sismos en el Perú, 2000–2026</h1>
    <p class="pregunta">¿Dónde, con qué frecuencia y con qué intensidad ocurren los sismos de magnitud 4
    o más en el Perú, y qué zonas concentran la mayor actividad?</p>
  </div>
  <div class="registro">
    {svg_sismo}
    <p class="contenedor pie-registro">Cada trazo es un mes: su amplitud es el número de sismos de magnitud
    4 o más registrados en el Perú ese mes. {picos_movil}Fuente: USGS.</p>
  </div>
</header>
<nav class="pestanas" aria-label="Secciones"><div class="contenedor">{pestanas}</div></nav>
<main class="contenedor">{vistas_html}</main>
<footer><div class="contenedor">
  <p>{AUTOR} · Trabajo final · {CURSO} · Datos: U.S. Geological Survey (dominio público) ·
  <a href="{URL_REPO}">Repositorio</a></p>
</div></footer>
<script src="app.js"></script>
</body>
</html>
"""


ESTILOS = """
:root {
  --tinta: #10233f; --texto: #1c2533; --texto-sec: #475266; --acento: #0f4a96; --acento-claro: #257de0;
  --papel: #f2f5f9; --reticula: rgba(16, 35, 63, 0.07); --superficie: #ffffff; --borde: #dfe5ee;
  --pico: #f47230; --ease: cubic-bezier(0.16, 1, 0.3, 1);
}
* { box-sizing: border-box; }
html { scroll-padding-top: 64px; }
body { margin: 0; font-family: "Segoe UI Variable Text", "Segoe UI", system-ui, -apple-system, "Helvetica Neue", Arial, sans-serif;
       color: var(--texto); background: var(--superficie); line-height: 1.6; font-size: 17px; }
::selection { background: #cfe0f6; color: var(--tinta); }
a { color: var(--acento); text-underline-offset: 3px; text-decoration-thickness: 1px; }
a:hover { text-decoration-thickness: 2px; }
:focus-visible { outline: 2px solid var(--acento-claro); outline-offset: 3px; border-radius: 3px; }
.contenedor { max-width: 1120px; margin: 0 auto; padding: 0 28px; }

/* Cabecera: papel de sismógrafo con retícula */
.cabecera { background-color: var(--papel);
  background-image: linear-gradient(var(--reticula) 1px, transparent 1px),
                    linear-gradient(90deg, var(--reticula) 1px, transparent 1px);
  background-size: 24px 24px; border-bottom: 1px solid var(--borde); padding-top: 44px; }
h1 { font-family: "Segoe UI Variable Display", "Segoe UI", system-ui, sans-serif; color: var(--tinta);
     font-size: clamp(34px, 5.2vw, 58px); line-height: 1.05; letter-spacing: -0.025em; margin: 0 0 14px;
     text-wrap: balance; }
.pregunta { font-size: clamp(18px, 2vw, 21px); color: var(--texto); max-width: 62ch; margin: 0; text-wrap: pretty; }
.registro { margin-top: 18px; }
.sismograma { display: block; width: 100%; max-width: 1240px; height: auto; margin: 0 auto; overflow: visible; }
.sismograma .base { stroke: var(--borde); stroke-width: 1; }
.sismograma .traza { fill: none; stroke: var(--tinta); stroke-width: 1.1; stroke-linejoin: round;
                     stroke-dasharray: 1; stroke-dashoffset: 0; }
.js .sismograma .traza { animation: trazar 2.6s var(--ease) both; }
@keyframes trazar { from { stroke-dashoffset: 1; } to { stroke-dashoffset: 0; } }
.sismograma .marca { stroke: var(--texto-sec); stroke-width: 1; }
.sismograma .anio { font-size: 12px; fill: var(--texto-sec); text-anchor: middle; font-variant-numeric: tabular-nums; }
.sismograma .pico { fill: var(--pico); stroke: var(--superficie); stroke-width: 1.5; }
.sismograma .nota-pico { font-size: 12.5px; fill: var(--tinta); font-weight: 600; }
.picos-movil { display: none; }
.pie-registro { font-size: 13.5px; color: var(--texto-sec); margin: 6px auto 0; padding-bottom: 14px; }

/* Pestañas */
.pestanas { position: sticky; top: 0; z-index: 20; background: rgba(255, 255, 255, 0.96);
            border-bottom: 1px solid var(--borde); }
.pestanas .contenedor { display: flex; gap: 4px; overflow-x: auto; scrollbar-width: thin; }
.pestanas a { flex: none; padding: 14px 12px 12px; color: var(--texto-sec); text-decoration: none; font-size: 15px;
              border-bottom: 2px solid transparent; white-space: nowrap; transition: color .2s, border-color .2s; }
.pestanas a:hover { color: var(--tinta); }
.pestanas a[aria-current="page"] { color: var(--tinta); font-weight: 600; border-bottom-color: var(--acento); }

/* Vistas */
main { padding-top: 12px; padding-bottom: 32px; }
.vista { padding: 28px 0 8px; }
.js .vista { display: none; }
.js .vista.activa { display: block; animation: entrar .45s var(--ease) both; }
@keyframes entrar { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
h2 { font-size: clamp(25px, 3vw, 32px); line-height: 1.2; letter-spacing: -0.015em; color: var(--tinta);
     margin: 0 0 14px; max-width: 38ch; text-wrap: balance; }
h3 { font-size: 20px; color: var(--tinta); margin: 36px 0 8px; }
p, .lista, .respuesta { max-width: 72ch; }
.entrada { font-size: 19px; }
.nota { color: var(--texto-sec); font-size: 15px; }
.grafico { margin: 22px 0 20px; border: 1px solid var(--borde); border-radius: 10px; padding: 8px 6px 0;
           background: var(--superficie); }
.grafico iframe { display: block; width: 100%; border: 0; }
.respuesta { padding-left: 1.4em; }
.respuesta li { margin-bottom: 14px; padding-left: 4px; }
.respuesta li::marker { color: var(--acento); font-weight: 700; }
.respuesta a { font-weight: 600; }
.lista li { margin-bottom: 10px; }

/* Tablas */
.tabla { overflow-x: auto; margin: 18px 0; border: 1px solid var(--borde); border-radius: 10px; }
table { border-collapse: collapse; width: 100%; font-size: 15px; }
th, td { padding: 9px 14px; border-bottom: 1px solid var(--borde); text-align: left; vertical-align: top; }
tbody tr:last-child td { border-bottom: 0; }
thead th { background: var(--papel); color: var(--tinta); font-weight: 600; }
td.n, th.n { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
td.destaca { color: var(--tinta); font-weight: 700; }
.ficha { max-width: 760px; margin: 18px 0; border-top: 2px solid var(--tinta); }
.ficha th { width: 9.5em; color: var(--tinta); font-weight: 600; background: none; }
code { font-family: Consolas, "Cascadia Mono", monospace; font-size: 14.5px; background: var(--papel);
       padding: 1px 6px; border-radius: 4px; }
.boton { display: inline-block; background: var(--tinta); color: #fff; padding: 11px 18px; border-radius: 8px;
         text-decoration: none; font-weight: 600; transition: background .2s; }
.boton:hover { background: var(--acento); }

/* Anterior / Siguiente */
.pasos { display: flex; justify-content: space-between; gap: 16px; margin-top: 40px; padding-top: 20px;
         border-top: 1px solid var(--borde); }
.pasos a { display: flex; flex-direction: column; text-decoration: none; color: var(--tinta); font-weight: 600;
           padding: 10px 14px; border: 1px solid var(--borde); border-radius: 8px; min-width: 200px;
           transition: border-color .2s, background .2s; }
.pasos a:hover { border-color: var(--acento); background: var(--papel); }
.pasos a span { font-size: 13px; font-weight: 400; color: var(--texto-sec); }
.pasos .sig { text-align: right; margin-left: auto; }
footer { border-top: 1px solid var(--borde); color: var(--texto-sec); font-size: 14px; padding: 8px 0 32px; }

@media (max-width: 640px) {
  .contenedor { padding: 0 18px; }
  body { font-size: 16px; }
  .sismograma .nota-pico { display: none; }
  .sismograma .anio { font-size: 26px; }
  .picos-movil { display: inline; color: var(--tinta); }
  .pasos a { min-width: 0; flex: 1; }
}
@media (prefers-reduced-motion: reduce) {
  .js .sismograma .traza, .js .vista.activa { animation: none; }
}
"""


APP_JS = """
// Muestra una sección a la vez según el enlace (#inicio, #p1...).
(function () {
  var vistas = Array.prototype.slice.call(document.querySelectorAll(".vista"));
  var pestanas = Array.prototype.slice.call(document.querySelectorAll(".pestanas a"));
  var cabecera = document.querySelector(".cabecera");
  var ids = vistas.map(function (v) { return v.id; });

  function mostrar(id, desplazar) {
    if (ids.indexOf(id) === -1) { id = ids[0]; }
    vistas.forEach(function (v) {
      var activa = v.id === id;
      v.classList.toggle("activa", activa);
      if (activa) {
        // Carga los gráficos interactivos solo cuando se abre la sección
        v.querySelectorAll("iframe[data-src]").forEach(function (f) {
          if (!f.getAttribute("src")) { f.setAttribute("src", f.getAttribute("data-src")); }
        });
      }
    });
    pestanas.forEach(function (a) {
      if (a.getAttribute("data-vista") === id) {
        a.setAttribute("aria-current", "page");
        a.scrollIntoView({ block: "nearest", inline: "nearest" });
      } else {
        a.removeAttribute("aria-current");
      }
    });
    var titulo = document.querySelector("#" + id + " h2");
    document.title = (titulo ? titulo.textContent + " · " : "") + "Sismos en el Perú, 2000–2026";
    // Al cambiar de sección, vuelve al inicio del contenido (justo bajo la cabecera)
    var inicio = cabecera.offsetHeight;
    if (desplazar && window.scrollY > inicio) {
      window.scrollTo({ top: inicio, behavior: "auto" });
    }
  }

  window.addEventListener("hashchange", function () { mostrar(location.hash.slice(1), true); });
  mostrar(location.hash.slice(1), false);
})();
"""


def main() -> None:
    est = json.loads((OUTPUTS / "estadisticas.json").read_text(encoding="utf-8"))
    resumen = json.loads((OUTPUTS / "resumen_limpieza.json").read_text(encoding="utf-8"))
    m7 = pd.read_csv(OUTPUTS / "p4_sismos_m7.csv", encoding="utf-8-sig")
    mensual = pd.read_csv(OUTPUTS / "p1_conteo_mensual.csv", encoding="utf-8-sig")

    # Copia los gráficos interactivos generados por 04_visualizar.py
    destino = DOCS / "graficos"
    destino.mkdir(parents=True, exist_ok=True)
    for archivo in sorted((OUTPUTS / "graficos").glob("*.html")):
        shutil.copy2(archivo, destino / archivo.name)
        print(f"  copiado: docs/graficos/{archivo.name}")

    (DOCS / "estilos.css").write_text(ESTILOS.strip() + "\n", encoding="utf-8")
    (DOCS / "app.js").write_text(APP_JS.strip() + "\n", encoding="utf-8")
    (DOCS / "index.html").write_text(construir_html(est, resumen, m7, mensual), encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")  # GitHub Pages sirve los archivos tal cual
    print("  -> docs/index.html, docs/estilos.css, docs/app.js")


if __name__ == "__main__":
    main()
