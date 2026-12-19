"""
Etapa 4 - Análisis.

Lee los datos limpios y responde con números las 4 preguntas de análisis.
Guarda las tablas en outputs/ (CSV) y las cifras clave en
outputs/estadisticas.json, que luego usan los gráficos y la página.

Ejecutar desde la raíz del proyecto:
    py analysis/03_analizar.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO_CLEAN = RAIZ / "data" / "clean" / "sismos_peru_clean.csv"
OUTPUTS = RAIZ / "outputs"

ORDEN_ZONAS = ["Norte", "Centro", "Sur"]
ORDEN_PROFUNDIDAD = ["Superficial (<70 km)", "Intermedio (70-300 km)", "Profundo (>300 km)"]

DIAS_VENTANA = 90   # días después del sismo principal para contar réplicas probables
RADIO_KM = 300      # distancia máxima al epicentro principal
ANIO_CORTE = 2013   # desde este año el conteo anual es más alto (ver gráfico G1)
ANIO_INCOMPLETO = 2026  # el catálogo llega solo al 15/12/2026


def distancia_km(lat1, lon1, lat2, lon2):
    """Distancia en km entre dos puntos de la Tierra (fórmula de Haversine)."""
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 6371 * 2 * np.arcsin(np.sqrt(a))


def guardar(tabla: pd.DataFrame, nombre: str) -> None:
    tabla.to_csv(OUTPUTS / nombre, index=False, encoding="utf-8-sig")  # utf-8-sig: Excel muestra bien las tildes
    print(f"  -> outputs/{nombre}")


# ---------------------------------------------------------------------------
# Estadísticas descriptivas generales
# ---------------------------------------------------------------------------
def estadisticas_generales(df: pd.DataFrame) -> dict:
    print("\n[General] Estadísticas descriptivas de magnitud y profundidad")
    tabla = df[["mag", "depth"]].describe().round(2)
    tabla.index.name = "estadistico"
    guardar(tabla.reset_index().rename(columns={"mag": "magnitud", "depth": "profundidad_km"}),
            "estadisticas_generales.csv")
    return {
        "total_sismos": int(len(df)),
        "periodo": f"{df['fecha_local'].min():%d/%m/%Y} - {df['fecha_local'].max():%d/%m/%Y}",
        "magnitud_media": round(df["mag"].mean(), 2),
        "magnitud_mediana": round(df["mag"].median(), 2),
        "magnitud_max": float(df["mag"].max()),
        "profundidad_media_km": round(df["depth"].mean(), 1),
        "profundidad_mediana_km": round(df["depth"].median(), 1),
        "sismos_por_rango_magnitud": df["rango_magnitud"].value_counts().sort_index().to_dict(),
    }


# ---------------------------------------------------------------------------
# P1. ¿La cantidad anual de sismos es estable o hay años atípicos?
#     ¿Qué sismo principal explica cada pico?
# ---------------------------------------------------------------------------
def pregunta_1(df: pd.DataFrame) -> dict:
    print("\n[P1] Conteo anual, años atípicos (IQR) y sismo principal de los picos")
    conteo = df.groupby("anio").size().rename("sismos").reset_index()

    media = conteo["sismos"].mean()
    mediana = conteo["sismos"].median()
    desv = conteo["sismos"].std()
    q1 = conteo["sismos"].quantile(0.25)
    q3 = conteo["sismos"].quantile(0.75)
    iqr = q3 - q1
    umbral = q3 + 1.5 * iqr  # mismo criterio que los puntos atípicos del boxplot

    conteo["atipico"] = conteo["sismos"] > umbral
    guardar(conteo, "p1_conteo_anual.csv")

    # Conteo mensual (incluye los meses sin sismos), usado en el sismograma de la página
    meses = pd.period_range("2000-01", df["fecha_local"].max().strftime("%Y-%m"), freq="M")
    mensual = (df["fecha_local"].dt.to_period("M").value_counts()
               .reindex(meses, fill_value=0).rename("sismos").rename_axis("mes").reset_index())
    mensual["mes"] = mensual["mes"].astype(str)
    guardar(mensual, "p1_conteo_mensual.csv")

    # Los 3 años con más sismos: el atípico (si lo hay) y los "años altos" como contexto
    filas = []
    for anio in conteo.nlargest(3, "sismos")["anio"]:
        del_anio = df[df["anio"] == anio]
        principal = del_anio.loc[del_anio["mag"].idxmax()]

        # Sismos cercanos en los 90 días siguientes (probables réplicas).
        # Se buscan en TODO el catálogo para no cortar la ventana el 31/12.
        dias = (df["fecha_local"] - principal["fecha_local"]).dt.days
        km = distancia_km(principal["latitude"], principal["longitude"],
                          df["latitude"], df["longitude"])
        cercanos = df[(dias >= 0) & (dias <= DIAS_VENTANA) & (km <= RADIO_KM)]
        cercanos_en_anio = cercanos[cercanos["anio"] == anio]
        sin_ventana = len(del_anio) - len(cercanos_en_anio)

        filas.append({
            "anio": int(anio),
            "sismos_del_anio": len(del_anio),
            "es_atipico": bool(len(del_anio) > umbral),
            "fecha_principal": principal["fecha_local"].strftime("%d/%m/%Y"),
            "magnitud_principal": float(principal["mag"]),
            "profundidad_principal_km": float(principal["depth"]),
            "ciudad_principal": principal["localidad"],
            "zona_principal": principal["zona"],
            "replicas_probables_90d": len(cercanos),
            "replicas_probables_en_el_anio": len(cercanos_en_anio),
            "pct_del_anio": round(100 * len(cercanos_en_anio) / len(del_anio), 1),
            "sismos_sin_replicas": sin_ventana,
            "sigue_atipico_sin_replicas": bool(sin_ventana > umbral),
        })
    picos = pd.DataFrame(filas)
    guardar(picos, "p1_anios_con_mas_sismos.csv")

    # Cambio de nivel desde 2013: mediana anual antes y después, sin los dos años
    # con más sismos (2001 y 2007, inflados por réplicas) ni 2026 (incompleto).
    excluidos = conteo.nlargest(2, "sismos")["anio"].tolist() + [ANIO_INCOMPLETO]
    base = conteo[~conteo["anio"].isin(excluidos)]
    antes = base[base["anio"] < ANIO_CORTE]["sismos"]
    despues = base[base["anio"] >= ANIO_CORTE]["sismos"]
    # Si fuera solo mejor detección, esperaríamos más sismos pequeños: se compara su proporción
    pequenos_antes = 100 * (df.loc[df["anio"] < ANIO_CORTE, "mag"] < 4.3).mean()
    pequenos_despues = 100 * (df.loc[df["anio"] >= ANIO_CORTE, "mag"] < 4.3).mean()
    cambio = {
        "anio_corte": ANIO_CORTE,
        "anios_excluidos": [int(a) for a in excluidos],
        "mediana_antes": float(antes.median()),
        "mediana_despues": float(despues.median()),
        "pct_m_menor_4_3_antes": round(pequenos_antes, 1),
        "pct_m_menor_4_3_despues": round(pequenos_despues, 1),
    }
    print(f"  Mediana anual {conteo['anio'].min()}-{ANIO_CORTE - 1}: {cambio['mediana_antes']:.0f} · "
          f"{ANIO_CORTE}-{ANIO_INCOMPLETO - 1}: {cambio['mediana_despues']:.0f} (sin {excluidos})")

    return {
        "media_anual": round(media, 1),
        "mediana_anual": float(mediana),
        "desviacion_anual": round(desv, 1),
        "q1": float(q1), "q3": float(q3), "iqr": float(iqr),
        "umbral_atipico": round(umbral, 1),
        "anio_min": int(conteo.loc[conteo["sismos"].idxmin(), "anio"]),
        "sismos_anio_min": int(conteo["sismos"].min()),
        "anios_atipicos": conteo.loc[conteo["atipico"], "anio"].astype(int).tolist(),
        "anios_con_mas_sismos": filas,
        "cambio_desde_2013": cambio,
        "nota": "2026 llega hasta el 15/12/2026 (año casi completo).",
    }


# ---------------------------------------------------------------------------
# P2. ¿Qué zonas y ciudades de referencia concentran más sismos,
#     y cuál es su porcentaje del total?
# ---------------------------------------------------------------------------
def pregunta_2(df: pd.DataFrame) -> dict:
    print("\n[P2] Sismos y porcentaje por zona y top 10 de ciudades de referencia")
    total = len(df)

    por_zona = (df["zona"].value_counts().reindex(ORDEN_ZONAS)
                .rename("sismos").rename_axis("zona").reset_index())
    por_zona["pct_del_total"] = (100 * por_zona["sismos"] / total).round(1)
    guardar(por_zona, "p2_por_zona.csv")

    con_ciudad = df[df["tiene_ciudad"]]
    top10 = (con_ciudad.groupby(["localidad", "zona"]).size()
             .rename("sismos").reset_index()
             .sort_values("sismos", ascending=False).head(10))
    top10["pct_del_total"] = (100 * top10["sismos"] / total).round(1)
    guardar(top10, "p2_top10_ciudades.csv")

    return {
        "por_zona": por_zona.to_dict(orient="records"),
        "top10_ciudades": top10.to_dict(orient="records"),
        "pct_top10_del_total": round(top10["pct_del_total"].sum(), 1),
        "ciudades_distintas": int(con_ciudad["localidad"].nunique()),
        "sismos_sin_ciudad": int((~df["tiene_ciudad"]).sum()),
        # Nombres de ciudad que aparecen en las tres zonas: son lugares distintos con el mismo nombre
        "ciudades_en_las_tres_zonas": sorted(
            con_ciudad.groupby("localidad")["zona"].nunique().loc[lambda s: s == 3].index.tolist()),
    }


# ---------------------------------------------------------------------------
# P3. ¿Qué tan profundos y fuertes son los sismos en cada zona,
#     y en cuál predominan los superficiales?
# ---------------------------------------------------------------------------
def pregunta_3(df: pd.DataFrame) -> dict:
    print("\n[P3] Profundidad y magnitud por zona; % por clase de profundidad")
    por_zona = df.groupby("zona").agg(
        sismos=("id", "size"),
        profundidad_p25_km=("depth", lambda s: s.quantile(0.25)),
        profundidad_mediana_km=("depth", "median"),
        profundidad_p75_km=("depth", lambda s: s.quantile(0.75)),
        magnitud_media=("mag", "mean"),
        magnitud_mediana=("mag", "median"),
        sismos_m6_o_mas=("mag", lambda s: int((s >= 6).sum())),
    ).reindex(ORDEN_ZONAS).round(2).reset_index()
    guardar(por_zona, "p3_por_zona.csv")

    clase_por_zona = (pd.crosstab(df["zona"], df["clase_profundidad"], normalize="index")
                      .mul(100).round(1)
                      .reindex(index=ORDEN_ZONAS, columns=ORDEN_PROFUNDIDAD)
                      .reset_index())
    guardar(clase_por_zona, "p3_clase_profundidad_por_zona.csv")

    zona_mas_superficial = clase_por_zona.set_index("zona")["Superficial (<70 km)"].idxmax()

    # Dato secundario: relación entre profundidad y magnitud
    pearson = df["depth"].corr(df["mag"], method="pearson")
    spearman = df["depth"].corr(df["mag"], method="spearman")
    mag_por_clase = (df.groupby("clase_profundidad", observed=True)["mag"]
                     .agg(["size", "median", "mean"]).round(2)
                     .reindex(ORDEN_PROFUNDIDAD).reset_index())
    guardar(mag_por_clase, "p3_magnitud_por_clase_profundidad.csv")

    return {
        "por_zona": por_zona.to_dict(orient="records"),
        "pct_clase_por_zona": clase_por_zona.to_dict(orient="records"),
        "zona_con_mas_superficiales": zona_mas_superficial,
        "pct_superficiales_total": round(100 * (df["clase_profundidad"] == ORDEN_PROFUNDIDAD[0]).mean(), 1),
        "correlacion_pearson_profundidad_magnitud": round(pearson, 3),
        "correlacion_spearman_profundidad_magnitud": round(spearman, 3),
        "magnitud_por_clase_profundidad": mag_por_clase.to_dict(orient="records"),
    }


# ---------------------------------------------------------------------------
# P4. ¿Dónde y a qué profundidad ocurrieron los sismos de magnitud 7 o más?
# ---------------------------------------------------------------------------
def pregunta_4(df: pd.DataFrame) -> dict:
    print("\n[P4] Sismos de magnitud 7 o más")
    m7 = (df[df["mag"] >= 7]
          .sort_values("fecha_local")
          [["fecha_local", "mag", "depth", "clase_profundidad", "zona",
            "localidad", "place", "latitude", "longitude", "id"]]
          .rename(columns={"mag": "magnitud", "depth": "profundidad_km"}))
    m7["fecha_local"] = m7["fecha_local"].dt.strftime("%d/%m/%Y %H:%M")
    guardar(m7, "p4_sismos_m7.csv")

    return {
        "total_m7": int(len(m7)),
        "m7_por_zona": m7["zona"].value_counts().reindex(ORDEN_ZONAS, fill_value=0).to_dict(),
        "m7_por_clase_profundidad": m7["clase_profundidad"].value_counts()
                                     .reindex(ORDEN_PROFUNDIDAD, fill_value=0).to_dict(),
        "m7_mas_fuerte": m7.loc[m7["magnitud"].idxmax(), ["fecha_local", "magnitud", "localidad"]].to_dict(),
    }


def main() -> None:
    df = pd.read_csv(ARCHIVO_CLEAN, parse_dates=["fecha_local"])
    OUTPUTS.mkdir(exist_ok=True)
    print(f"Datos limpios: {len(df)} sismos")

    estadisticas = {
        "fuente": "U.S. Geological Survey (USGS), catálogo ComCat",
        "general": estadisticas_generales(df),
        "p1": pregunta_1(df),
        "p2": pregunta_2(df),
        "p3": pregunta_3(df),
        "p4": pregunta_4(df),
    }
    (OUTPUTS / "estadisticas.json").write_text(
        json.dumps(estadisticas, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    print("\n  -> outputs/estadisticas.json")


if __name__ == "__main__":
    main()
