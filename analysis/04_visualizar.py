"""
Etapa 5 - Visualización.

Genera los gráficos de las preguntas P1-P4 a partir de los datos limpios y
de las tablas de outputs/ (creadas por 03_analizar.py):
  - outputs/graficos/*.png   -> imágenes para el informe PDF
  - outputs/graficos/*.html  -> versiones interactivas (Plotly) para la página
G1 (P1), G2 mapa (P2 y P4), G3 (P2), G4 y G5 (P3), G6 corte de profundidad (P4).

Ejecutar desde la raíz del proyecto:
    py analysis/04_visualizar.py
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # genera imágenes sin abrir ventanas
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO_CLEAN = RAIZ / "data" / "clean" / "sismos_peru_clean.csv"
OUTPUTS = RAIZ / "outputs"
GRAFICOS = OUTPUTS / "graficos"

FUENTE = "Fuente: USGS, catálogo ComCat (sismos M≥4, 2000–2026). Elaboración propia."

# Paleta: un color fijo por zona (siempre el mismo en todos los gráficos)
COLOR_ZONA = {"Norte": "#257de0", "Centro": "#f47230", "Sur": "#00b894"}
ORDEN_ZONAS = ["Norte", "Centro", "Sur"]
# Profundidad: un solo tono, de claro (superficial) a oscuro (profundo)
ORDEN_PROF = ["Superficial (<70 km)", "Intermedio (70-300 km)", "Profundo (>300 km)"]
COLOR_PROF = dict(zip(ORDEN_PROF, ["#84b9f3", "#257de0", "#0f4a96"]))
AZUL, NARANJA = "#257de0", "#f47230"
TINTA, TINTA_SEC, GRILLA = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.size": 10,
    "axes.edgecolor": TINTA_SEC,
    "axes.labelcolor": TINTA,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.color": TINTA_SEC,
    "ytick.color": TINTA_SEC,
    "figure.dpi": 110,
})


def pie_de_fuente(fig) -> None:
    fig.text(0.01, 0.01, FUENTE, fontsize=8, color=TINTA_SEC, ha="left", va="bottom")


def guardar_png(fig, nombre: str) -> None:
    fig.savefig(GRAFICOS / nombre, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  -> outputs/graficos/{nombre}")


def guardar_html(fig: go.Figure, nombre: str) -> None:
    fig.add_annotation(text=FUENTE, xref="paper", yref="paper", x=0, y=-0.16,
                       showarrow=False, font=dict(size=10, color=TINTA_SEC), xanchor="left")
    fig.update_layout(template="plotly_white", font=dict(family="Arial", color=TINTA),
                      margin=dict(l=60, r=30, t=80, b=90))
    fig.write_html(GRAFICOS / nombre, include_plotlyjs="cdn", full_html=True,
                   config={"displaylogo": False, "locale": "es"})
    print(f"  -> outputs/graficos/{nombre}")


# ---------------------------------------------------------------------------
# G1 - P1: sismos por año, años atípicos y sismo principal de los picos
# ---------------------------------------------------------------------------
def grafico_p1(est: dict) -> None:
    print("\n[G1] Sismos por año (P1)")
    conteo = pd.read_csv(OUTPUTS / "p1_conteo_anual.csv")
    picos = pd.read_csv(OUTPUTS / "p1_anios_con_mas_sismos.csv")
    mediana, umbral = est["p1"]["mediana_anual"], est["p1"]["umbral_atipico"]
    colores = [NARANJA if a else AZUL for a in conteo["atipico"]]

    def etiqueta(fila) -> str:
        tipo = "Año atípico" if fila["es_atipico"] else "Año alto"
        return (f"{tipo}: {fila['ciudad_principal']} M{fila['magnitud_principal']:.1f}\n"
                f"{fila['fecha_principal']} · {fila['pct_del_anio']:.0f}% réplicas")

    # --- PNG (Matplotlib) ---
    fig, ax = plt.subplots(figsize=(11, 5.2))
    ax.bar(conteo["anio"], conteo["sismos"], color=colores, width=0.8, zorder=2)
    ax.axhline(mediana, color=TINTA_SEC, lw=1.2, ls="--", zorder=3)
    ax.axhline(umbral, color=NARANJA, lw=1.2, ls=":", zorder=3)
    ax.text(conteo["anio"].max() + 0.6, mediana + 6, f"Mediana: {mediana:.0f}",
            va="bottom", fontsize=9, color=TINTA_SEC)
    ax.text(conteo["anio"].max() + 0.6, umbral + 6, f"Umbral atípico\n(Q3 + 1.5·IQR): {umbral:.0f}",
            va="bottom", fontsize=9, color=TINTA_SEC)
    # Posición (año, altura) del texto de cada pico, elegida para que no se crucen
    posiciones = {0: (2003.5, 505), 1: (2008.3, 430), 2: (2016.5, 430)}
    for i, fila in picos.iterrows():
        x_txt, y_txt = posiciones.get(i, (fila["anio"] + 2, fila["sismos_del_anio"] + 40))
        ax.annotate(etiqueta(fila), xy=(fila["anio"], fila["sismos_del_anio"]),
                    xytext=(x_txt, y_txt),
                    fontsize=8.5, color=TINTA,
                    arrowprops=dict(arrowstyle="-", color=TINTA_SEC, lw=0.8))
    ax.set_title("P1. ¿La cantidad anual de sismos es estable? Solo 2001 es atípico", loc="left")
    ax.set_xlabel("Año")
    ax.set_ylabel("Número de sismos (M≥4)")
    ax.set_xlim(conteo["anio"].min() - 0.8, conteo["anio"].max() + 4.5)
    ax.set_ylim(0, conteo["sismos"].max() * 1.18)
    ax.set_xticks(conteo["anio"][::2])
    ax.grid(axis="y", color=GRILLA, zorder=0)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=AZUL),
                       plt.Rectangle((0, 0), 1, 1, color=NARANJA)],
              labels=["Año dentro de lo normal", "Año atípico"],
              loc="upper right", frameon=False)
    pie_de_fuente(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    guardar_png(fig, "g1_sismos_por_anio.png")

    # --- HTML (Plotly) ---
    conteo["estado"] = conteo["atipico"].map({True: "Año atípico", False: "Dentro de lo normal"})
    fig = px.bar(conteo, x="anio", y="sismos", color="estado",
                 color_discrete_map={"Año atípico": NARANJA, "Dentro de lo normal": AZUL},
                 labels={"anio": "Año", "sismos": "Número de sismos (M≥4)", "estado": ""},
                 title="P1. Sismos por año: solo 2001 supera el umbral de año atípico")
    fig.update_traces(hovertemplate="Año %{x}<br>%{y} sismos<extra></extra>")
    fig.add_hline(y=mediana, line_dash="dash", line_color=TINTA_SEC,
                  annotation_text=f"Mediana: {mediana:.0f}", annotation_position="top left")
    fig.add_hline(y=umbral, line_dash="dot", line_color=NARANJA,
                  annotation_text=f"Umbral atípico (Q3 + 1.5·IQR): {umbral:.0f}",
                  annotation_position="top left")
    for _, fila in picos.iterrows():
        fig.add_annotation(x=fila["anio"], y=fila["sismos_del_anio"],
                           text=etiqueta(fila).replace("\n", "<br>"),
                           showarrow=True, arrowhead=0, ax=60, ay=-35,
                           font=dict(size=10), align="left", bgcolor="rgba(255,255,255,0.85)")
    fig.update_layout(legend=dict(orientation="h", y=1.08, x=0), bargap=0.15)
    guardar_html(fig, "g1_sismos_por_anio.html")


# ---------------------------------------------------------------------------
# G2 - P2 y P4: mapa de epicentros por zona con los M≥7 destacados
# ---------------------------------------------------------------------------
def figura_mapa(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    for zona in ORDEN_ZONAS:
        d = df[df["zona"] == zona]
        fig.add_trace(go.Scattergeo(
            lat=d["latitude"], lon=d["longitude"], mode="markers",
            name=f"{zona} ({len(d):,} sismos)",
            marker=dict(size=(d["mag"] - 3.4) * 4, color=COLOR_ZONA[zona], opacity=0.55,
                        line=dict(width=0.3, color="white")),
            customdata=d[["fecha_local", "mag", "depth", "localidad"]],
            hovertemplate=("%{customdata[3]}<br>%{customdata[0]|%d/%m/%Y}<br>"
                           "Magnitud %{customdata[1]}<br>Profundidad %{customdata[2]:.0f} km"
                           "<extra>" + zona + "</extra>"),
        ))
    m7 = df[df["mag"] >= 7]
    fig.add_trace(go.Scattergeo(
        lat=m7["latitude"], lon=m7["longitude"], mode="markers",
        name=f"Magnitud 7 o más ({len(m7)})",
        marker=dict(symbol="star", size=17, color=TINTA, line=dict(width=1.5, color="white")),
        customdata=m7[["fecha_local", "mag", "depth", "localidad"]],
        hovertemplate=("<b>M%{customdata[1]}</b> · %{customdata[3]}<br>"
                       "%{customdata[0]|%d/%m/%Y}<br>Profundidad %{customdata[2]:.0f} km"
                       "<extra>M≥7</extra>"),
    ))
    fig.update_geos(
        lataxis_range=[-19, 0.5], lonaxis_range=[-83, -67.5],
        showcountries=True, countrycolor="#9c9c9c", showcoastlines=True,
        coastlinecolor="#9c9c9c", showland=True, landcolor="#f9f9f9",
        showocean=True, oceancolor="#eef5fd", resolution=50,
    )
    fig.update_layout(
        title="P2 y P4. ¿Dónde ocurren los sismos? Epicentros por zona y sismos de magnitud 7 o más",
        legend=dict(orientation="v", x=0.01, y=0.02, bgcolor="rgba(255,255,255,0.85)"),
        height=720,
    )
    return fig


def grafico_mapa(df: pd.DataFrame) -> None:
    print("\n[G2] Mapa de epicentros (P2 y P4)")
    # PNG: se exporta la misma figura de Plotly con kaleido
    fig = figura_mapa(df)
    fig.add_annotation(text=FUENTE + " Tamaño del punto proporcional a la magnitud.",
                       xref="paper", yref="paper", x=0, y=-0.04, showarrow=False,
                       font=dict(size=11, color=TINTA_SEC), xanchor="left")
    fig.update_layout(template="plotly_white", font=dict(family="Arial", color=TINTA),
                      margin=dict(l=20, r=20, t=70, b=50), width=900, height=900)
    fig.write_image(GRAFICOS / "g2_mapa_epicentros.png", scale=2)
    print("  -> outputs/graficos/g2_mapa_epicentros.png")
    # HTML interactivo
    guardar_html(figura_mapa(df), "g2_mapa_epicentros.html")


# ---------------------------------------------------------------------------
# G3 - P2: top 10 ciudades de referencia (% del total)
# ---------------------------------------------------------------------------
def grafico_p2_ciudades(est: dict) -> None:
    print("\n[G3] Top 10 ciudades de referencia (P2)")
    top = pd.read_csv(OUTPUTS / "p2_top10_ciudades.csv").sort_values("sismos")
    zonas = {z["zona"]: z["pct_del_total"] for z in est["p2"]["por_zona"]}
    subtitulo = "  ·  ".join(f"{z}: {zonas[z]:.1f}%" for z in ORDEN_ZONAS)

    # --- PNG ---
    fig, ax = plt.subplots(figsize=(9, 5.4))
    barras = ax.barh(top["localidad"], top["sismos"],
                     color=[COLOR_ZONA[z] for z in top["zona"]], height=0.7, zorder=2)
    for barra, (_, fila) in zip(barras, top.iterrows()):
        ax.text(barra.get_width() + 3, barra.get_y() + barra.get_height() / 2,
                f"{fila['sismos']}  ({fila['pct_del_total']:.1f}%)",
                va="center", fontsize=9, color=TINTA)
    ax.set_title("P2. Ciudades de referencia con más sismos (top 10)", loc="left", pad=26)
    ax.text(0, 1.015, f"Porcentaje del total por zona → {subtitulo}. "
                     f"El top 10 suma {est['p2']['pct_top10_del_total']:.1f}%.",
            transform=ax.transAxes, fontsize=9, color=TINTA_SEC)
    ax.set_xlabel("Número de sismos (M≥4)")
    ax.set_ylabel("Ciudad de referencia (USGS)")
    ax.set_xlim(0, top["sismos"].max() * 1.25)
    ax.grid(axis="x", color=GRILLA, zorder=0)
    presentes = [z for z in ORDEN_ZONAS if z in set(top["zona"])]
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=COLOR_ZONA[z]) for z in presentes],
              labels=[f"Zona {z}" for z in presentes], loc="lower right", frameon=False)
    pie_de_fuente(fig)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    guardar_png(fig, "g3_top10_ciudades.png")

    # --- HTML ---
    fig = px.bar(top, x="sismos", y="localidad", color="zona", orientation="h",
                 color_discrete_map=COLOR_ZONA, category_orders={"zona": ORDEN_ZONAS},
                 text=top["pct_del_total"].map(lambda v: f"{v:.1f}%"),
                 custom_data=["pct_del_total", "zona"],
                 labels={"sismos": "Número de sismos (M≥4)",
                         "localidad": "Ciudad de referencia (USGS)", "zona": "Zona"},
                 title=f"P2. Top 10 ciudades de referencia · Por zona: {subtitulo}")
    fig.update_traces(textposition="outside",
                      hovertemplate="%{y}<br>%{x} sismos (%{customdata[0]:.1f}% del total)"
                                    "<br>Zona %{customdata[1]}<extra></extra>")
    fig.update_yaxes(categoryorder="array", categoryarray=top["localidad"].tolist())
    guardar_html(fig, "g3_top10_ciudades.html")


# ---------------------------------------------------------------------------
# G4 - P3: profundidad por zona (barras apiladas al 100 % y boxplot)
# ---------------------------------------------------------------------------
def grafico_p3(df: pd.DataFrame, est: dict) -> None:
    print("\n[G4] Profundidad por zona (P3)")
    pct = pd.read_csv(OUTPUTS / "p3_clase_profundidad_por_zona.csv").set_index("zona")
    pct = pct.reindex(ORDEN_ZONAS)
    r_p = est["p3"]["correlacion_pearson_profundidad_magnitud"]
    r_s = est["p3"]["correlacion_spearman_profundidad_magnitud"]

    # --- PNG: dos paneles ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5.2),
                                   gridspec_kw={"width_ratios": [1.1, 1]})
    izquierda = pd.Series(0.0, index=pct.index)
    for clase in ORDEN_PROF:
        ax1.barh(pct.index, pct[clase], left=izquierda, color=COLOR_PROF[clase],
                 edgecolor="white", linewidth=2, height=0.6, label=clase, zorder=2)
        for zona in pct.index:
            valor = pct.loc[zona, clase]
            if valor >= 5:
                ax1.text(izquierda[zona] + valor / 2, zona, f"{valor:.1f}%", ha="center",
                         va="center", fontsize=9,
                         color=TINTA if clase == ORDEN_PROF[0] else "white")
        izquierda += pct[clase]
    ax1.invert_yaxis()
    ax1.set_xlim(0, 100)
    ax1.set_xlabel("Porcentaje de sismos de la zona (%)")
    ax1.set_ylabel("Zona")
    ax1.set_title("¿En qué zona predominan los superficiales?", loc="left", fontsize=11)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3, frameon=False, fontsize=8.5)

    datos = [df.loc[df["zona"] == z, "depth"] for z in ORDEN_ZONAS]
    etiquetas = [f"{z}\nmediana {d.median():.0f} km" for z, d in zip(ORDEN_ZONAS, datos)]
    caja = ax2.boxplot(datos, tick_labels=etiquetas, patch_artist=True, widths=0.55,
                       medianprops=dict(color=TINTA, lw=1.5),
                       flierprops=dict(marker="o", markersize=3, alpha=0.3,
                                       markerfacecolor=TINTA_SEC, markeredgecolor="none"))
    for parche, zona in zip(caja["boxes"], ORDEN_ZONAS):
        parche.set_facecolor(COLOR_ZONA[zona])
        parche.set_alpha(0.75)
        parche.set_edgecolor("white")
    ax2.axhline(70, color=TINTA_SEC, lw=0.8, ls="--")
    ax2.set_yscale("log")
    ax2.set_yticks([1, 10, 33, 70, 100, 300, 700])
    ax2.get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax2.set_xlabel("Zona")
    ax2.set_ylabel("Profundidad del sismo (km, escala logarítmica)")
    ax2.set_title("Distribución de la profundidad (línea punteada: 70 km)", loc="left", fontsize=11)
    ax2.grid(axis="y", color=GRILLA, zorder=0)

    fig.suptitle("P3. ¿Qué tan profundos son los sismos en cada zona?", x=0.01, ha="left",
                 fontsize=13, fontweight="bold")
    fig.text(0.01, 0.045, f"Dato secundario: correlación profundidad–magnitud débil "
                          f"(Pearson {r_p:.2f}; Spearman {r_s:.2f}).",
             fontsize=8.5, color=TINTA_SEC)
    pie_de_fuente(fig)
    fig.tight_layout(rect=(0, 0.06, 1, 0.97))
    guardar_png(fig, "g4_profundidad_por_zona.png")

    # --- HTML: barras apiladas al 100 % ---
    largo = (pct.reset_index().melt(id_vars="zona", var_name="clase", value_name="pct"))
    fig = px.bar(largo, x="pct", y="zona", color="clase", orientation="h",
                 color_discrete_map=COLOR_PROF,
                 category_orders={"zona": ORDEN_ZONAS, "clase": ORDEN_PROF},
                 text=largo["pct"].map(lambda v: f"{v:.1f}%" if v >= 5 else ""),
                 labels={"pct": "Porcentaje de sismos de la zona (%)", "zona": "Zona",
                         "clase": "Profundidad"},
                 title="P3. Clase de profundidad por zona: los superficiales predominan "
                       "en el Norte y el Centro")
    fig.update_traces(marker_line_color="white", marker_line_width=2,
                      hovertemplate="%{y} · %{fullData.name}<br>%{x:.1f}% de los sismos<extra></extra>")
    fig.update_layout(barmode="stack", legend=dict(orientation="h", y=1.1, x=0), height=420)
    guardar_html(fig, "g4_profundidad_por_zona.html")

    # --- HTML: boxplot de profundidad ---
    fig = px.box(df, x="zona", y="depth", color="zona", color_discrete_map=COLOR_ZONA,
                 category_orders={"zona": ORDEN_ZONAS}, log_y=True, points=False,
                 labels={"zona": "Zona", "depth": "Profundidad (km, escala log.)"},
                 title="P3. Distribución de la profundidad por zona")
    fig.add_hline(y=70, line_dash="dash", line_color=TINTA_SEC,
                  annotation_text="70 km: límite superficial", annotation_position="top left")
    fig.update_layout(showlegend=False, height=460)
    guardar_html(fig, "g5_boxplot_profundidad.html")


# ---------------------------------------------------------------------------
# G6 - P4: corte de profundidad por zona (longitud vs. profundidad)
# ---------------------------------------------------------------------------
def etiquetas_m7(m7_zona: pd.DataFrame) -> list:
    """Una etiqueta por ciudad: si hay varios M≥7 en la misma ciudad se agrupan."""
    etiquetas = []
    for localidad, grupo in m7_zona.groupby("localidad", sort=False):
        lon, prof = grupo["longitude"].mean(), grupo["depth"].mean()
        if len(grupo) > 1:
            mags = f"M{grupo['mag'].min():.1f}–{grupo['mag'].max():.1f}"
            texto = f"{localidad} ×{len(grupo)}\n{mags}"
        else:
            fila = grupo.iloc[0]
            nombre = localidad if localidad != "Descripción regional" else "Sin ciudad"
            texto = f"{nombre}\nM{fila['mag']:.1f} · {fila['fecha_local'].year}"
        etiquetas.append((lon, prof, texto))
    etiquetas.sort(key=lambda e: e[0])  # de oeste a este
    return etiquetas


def grafico_p4_perfil(df: pd.DataFrame) -> None:
    print("\n[G6] Corte de profundidad por zona (P4)")
    m7 = df[df["mag"] >= 7]
    lon_min, lon_max, prof_max = -82.5, -68, 720
    titulo = ("P4. Corte de profundidad por zona: dónde y a qué profundidad "
              "ocurrieron los sismos de magnitud 7 o más")

    # --- PNG: tres paneles apilados (Norte, Centro, Sur) con el mismo eje ---
    fig, ejes = plt.subplots(3, 1, figsize=(11, 10), sharex=True, sharey=True)
    for ax, zona in zip(ejes, ORDEN_ZONAS):
        d = df[df["zona"] == zona]
        mz = m7[m7["zona"] == zona]
        ax.scatter(d["longitude"], d["depth"], s=7, color=COLOR_ZONA[zona], alpha=0.35,
                   linewidths=0, zorder=2)
        ax.scatter(mz["longitude"], mz["depth"], s=170, marker="*", color=TINTA,
                   edgecolors="white", linewidths=1, zorder=4)
        for limite in (70, 300):
            ax.axhline(limite, color=TINTA_SEC, lw=0.8, ls="--", zorder=1)
        # Nombre de cada clase de profundidad en el borde derecho
        for y, clase in ((35, "Superficial"), (185, "Intermedio"), (510, "Profundo")):
            ax.text(lon_max - 0.1, y, clase, ha="right", va="center", fontsize=8.5, color=TINTA_SEC,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
        # Etiquetas de los M≥7, alternando arriba y abajo para que no se crucen
        for i, (lon, prof, texto) in enumerate(etiquetas_m7(mz)):
            arriba = i % 2 == 0 or prof > 450  # los profundos, siempre arriba (abajo no hay espacio)
            ax.annotate(texto, xy=(lon, prof), xytext=(0, 14 if arriba else -14),
                        textcoords="offset points", ha="center",
                        va="bottom" if arriba else "top", fontsize=8, color=TINTA,
                        linespacing=1.1, zorder=5,
                        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
        ax.set_title(f"Zona {zona}: {len(d):,} sismos, {len(mz)} de magnitud 7 o más",
                     loc="left", fontsize=10.5)
        ax.set_ylabel("Profundidad (km)")
        ax.grid(color=GRILLA, zorder=0)
    ejes[0].set_ylim(prof_max, -170)  # eje invertido: más abajo = más profundo
    ejes[0].set_yticks([0, 70, 300, 600])
    ejes[0].set_xlim(lon_min, lon_max)
    ejes[-1].set_xlabel("Longitud (°)  ·  oeste: océano Pacífico y costa  →  este: Andes y selva")
    fig.suptitle(titulo, x=0.01, ha="left", fontsize=13, fontweight="bold")
    fig.text(0.01, 0.035, "Cada punto es un sismo; las estrellas negras son los sismos de magnitud 7 o más. "
                          "Líneas punteadas: 70 y 300 km.", fontsize=8.5, color=TINTA_SEC)
    pie_de_fuente(fig)
    fig.tight_layout(rect=(0, 0.05, 1, 0.97))
    guardar_png(fig, "g6_perfil_profundidad.png")

    # --- HTML: mismos tres paneles, con información al pasar el mouse ---
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.06,
                        subplot_titles=[f"Zona {z}: {(df['zona'] == z).sum():,} sismos, "
                                        f"{(m7['zona'] == z).sum()} de magnitud 7 o más"
                                        for z in ORDEN_ZONAS])
    for fila, zona in enumerate(ORDEN_ZONAS, start=1):
        d = df[df["zona"] == zona]
        mz = m7[m7["zona"] == zona]
        fig.add_trace(go.Scattergl(
            x=d["longitude"], y=d["depth"], mode="markers", name=zona, showlegend=False,
            marker=dict(size=4, color=COLOR_ZONA[zona], opacity=0.45),
            customdata=d[["fecha_local", "mag", "localidad"]],
            hovertemplate=("%{customdata[2]}<br>%{customdata[0]|%d/%m/%Y}<br>Magnitud %{customdata[1]}"
                           "<br>Profundidad %{y:.0f} km<extra>" + zona + "</extra>"),
        ), row=fila, col=1)
        fig.add_trace(go.Scatter(
            x=mz["longitude"], y=mz["depth"], mode="markers", showlegend=fila == 1,
            name="Magnitud 7 o más",
            marker=dict(symbol="star", size=16, color=TINTA, line=dict(width=1, color="white")),
            customdata=mz[["fecha_local", "mag", "localidad"]],
            hovertemplate=("<b>M%{customdata[1]}</b> · %{customdata[2]}<br>%{customdata[0]|%d/%m/%Y}"
                           "<br>Profundidad %{y:.0f} km<extra>M≥7</extra>"),
        ), row=fila, col=1)
        for i, (lon, prof, texto) in enumerate(etiquetas_m7(mz)):
            arriba = i % 2 == 0 or prof > 450
            fig.add_annotation(x=lon, y=prof, text=texto.replace("\n", "<br>"), showarrow=False,
                               yshift=24 if arriba else -24, font=dict(size=10),
                               bgcolor="rgba(255,255,255,0.85)", row=fila, col=1)
        for limite in (70, 300):
            fig.add_hline(y=limite, line_dash="dash", line_color=TINTA_SEC, line_width=1,
                          row=fila, col=1)
        fig.update_yaxes(title_text="Profundidad (km)", range=[prof_max, -170],
                         tickvals=[0, 70, 300, 600], row=fila, col=1)
    fig.update_xaxes(range=[lon_min, lon_max])
    fig.update_xaxes(title_text="Longitud (°) · oeste: océano Pacífico y costa → este: Andes y selva",
                     row=3, col=1)
    fig.update_layout(title=titulo, height=900,
                      legend=dict(orientation="h", x=1, xanchor="right", y=1.06))
    guardar_html(fig, "g6_perfil_profundidad.html")


def main() -> None:
    GRAFICOS.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(ARCHIVO_CLEAN, parse_dates=["fecha_local"])
    est = json.loads((OUTPUTS / "estadisticas.json").read_text(encoding="utf-8"))
    grafico_p1(est)
    grafico_mapa(df)
    grafico_p2_ciudades(est)
    grafico_p3(df, est)
    grafico_p4_perfil(df)


if __name__ == "__main__":
    main()
