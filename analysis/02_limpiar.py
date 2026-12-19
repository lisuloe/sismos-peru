"""
Etapa 3 - Limpieza de datos.

Lee el CSV crudo de data/raw/ (sin modificarlo), aplica las reglas de
limpieza de datos.md y guarda:
  - data/clean/sismos_peru_clean.csv   -> datos limpios
  - outputs/resumen_limpieza.json      -> filas antes y después de cada paso

Ejecutar desde la raíz del proyecto:
    py analysis/02_limpiar.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO_RAW = RAIZ / "data" / "raw" / "usgs_sismos_raw.csv"
ARCHIVO_CLEAN = RAIZ / "data" / "clean" / "sismos_peru_clean.csv"
ARCHIVO_RESUMEN = RAIZ / "outputs" / "resumen_limpieza.json"

COLUMNAS_CLAVE = ["time", "latitude", "longitude", "depth", "mag", "place"]
COLUMNAS_CALIDAD = ["nst", "gap", "dmin", "rms", "horizontalError",
                    "depthError", "magError", "magNst"]

# Límites del rectángulo de descarga (deben coincidir con 01_obtener.py)
LAT_MIN, LAT_MAX = -18.5, 0
LON_MIN, LON_MAX = -82, -68

# Lista donde se anota cada paso de limpieza
pasos = []


def registrar(paso: str, descripcion: str, antes: int, despues: int) -> None:
    """Guarda cuántas filas había antes y después de un paso y lo imprime."""
    pasos.append({
        "paso": paso,
        "descripcion": descripcion,
        "filas_antes": antes,
        "filas_despues": despues,
        "filas_eliminadas": antes - despues,
    })
    print(f"{paso:<28} {antes:>6} -> {despues:>6}  (eliminadas: {antes - despues})")


def extraer_localidad(place: str):
    """
    Obtiene la ciudad de referencia del texto 'place'.
    Ejemplo: '45 km SW of Ica, Peru' -> 'Ica'.
    Los sismos con nombre propio también tienen ciudad:
    '2007 Pisco, Peru Earthquake' -> 'Pisco'.
    Si es una descripción regional ('central Peru',
    'Peru-Ecuador border region'), devuelve NaN.
    """
    # Sismos con nombre propio: quitar el año y la palabra 'Earthquake'
    place = pd.Series([place]).str.replace(
        r"^\d{4}\s+(.+?)\s+Earthquake$", r"\1", regex=True).iloc[0]
    coincidencia = pd.Series([place]).str.extract(
        r"^(?:\d+(?:\.\d+)?\s*km\s+[NSEW]{1,3}\s+of\s+)?(.+?),\s*Peru$"
    ).iloc[0, 0]
    return coincidencia if isinstance(coincidencia, str) else np.nan


def asignar_zona(latitud: float) -> str:
    """Zona aproximada del Perú según la latitud del epicentro."""
    if latitud > -8:
        return "Norte"
    if latitud >= -14:
        return "Centro"
    return "Sur"


def main() -> None:
    # --- 0. Lectura del CSV crudo -------------------------------------------
    df = pd.read_csv(ARCHIVO_RAW)
    filas_iniciales = len(df)
    nulos_iniciales = {c: int(n) for c, n in df.isna().sum().items() if n > 0}
    print(f"Registros iniciales: {filas_iniciales}  |  columnas: {df.shape[1]}\n")

    # --- 1. Tipos de datos: fecha y números ----------------------------------
    antes = len(df)
    df["time"] = pd.to_datetime(df["time"], utc=True, errors="coerce")
    for col in ["latitude", "longitude", "depth", "mag"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    registrar("1_tipos", "Convierte 'time' a fecha UTC y las coordenadas, "
              "profundidad y magnitud a número (los valores inválidos quedan como nulos)",
              antes, len(df))

    # --- 2. Duplicados por id -----------------------------------------------
    antes = len(df)
    df = df.drop_duplicates(subset="id", keep="first")
    registrar("2_duplicados", "Elimina sismos repetidos según 'id'", antes, len(df))

    # --- 3. Valores faltantes en columnas clave -----------------------------
    antes = len(df)
    df = df.dropna(subset=COLUMNAS_CLAVE)
    registrar("3_faltantes", "Elimina filas sin fecha, coordenadas, "
              "profundidad, magnitud o lugar", antes, len(df))

    # --- 4. Solo terremotos --------------------------------------------------
    antes = len(df)
    df = df[df["type"] == "earthquake"]
    registrar("4_tipo_evento", "Conserva solo type == 'earthquake' "
              "(descarta explosiones de canteras u otros eventos)", antes, len(df))

    # --- 5. Formato de textos ------------------------------------------------
    antes = len(df)
    df["place"] = df["place"].str.strip().str.replace(r"\s+", " ", regex=True)
    df["magType"] = df["magType"].str.strip().str.lower()
    registrar("5_formato_texto", "Quita espacios extra en 'place' y pasa "
              "'magType' a minúsculas", antes, len(df))

    # --- 6. Filtro: solo sismos del Perú ------------------------------------
    antes = len(df)
    menciona_peru = df["place"].str.contains("peru", case=False)
    paises_descartados = (
        df.loc[~menciona_peru, "place"]
        .str.extract(r",\s*([^,]+)$")[0]
        .fillna("Otro")
        .value_counts()
        .to_dict()
    )
    df = df[menciona_peru].copy()
    registrar("6_filtro_peru", "Conserva los sismos cuyo 'place' menciona "
              "al Perú (incluye frontera y mar frente a la costa)", antes, len(df))

    # --- 7. Rangos válidos ---------------------------------------------------
    antes = len(df)
    en_rango = (
        (df["mag"] >= 4.0)
        & (df["depth"] >= 0)
        & df["latitude"].between(LAT_MIN, LAT_MAX)
        & df["longitude"].between(LON_MIN, LON_MAX)
    )
    df = df[en_rango]
    registrar("7_rangos", "Magnitud >= 4.0, profundidad >= 0 km y "
              "coordenadas dentro del rectángulo de descarga", antes, len(df))

    # --- 8. Columnas que no se usan -----------------------------------------
    antes = len(df)
    df = df.drop(columns=COLUMNAS_CALIDAD)
    registrar("8_columnas", f"Descarta {len(COLUMNAS_CALIDAD)} columnas de "
              "calidad de localización con muchos nulos que no responden la pregunta",
              antes, len(df))

    # --- 9. Variables derivadas ---------------------------------------------
    antes = len(df)
    # Perú no usa horario de verano: la hora local es siempre UTC-5
    df["fecha_local"] = (df["time"] - pd.Timedelta(hours=5)).dt.tz_localize(None)
    df["anio"] = df["fecha_local"].dt.year
    df["mes"] = df["fecha_local"].dt.month
    df["localidad"] = df["place"].apply(extraer_localidad)
    df["tiene_ciudad"] = df["localidad"].notna()
    df["localidad"] = df["localidad"].fillna("Descripción regional")
    df["zona"] = df["latitude"].apply(asignar_zona)
    df["clase_profundidad"] = pd.cut(
        df["depth"], bins=[-np.inf, 70, 300, np.inf], right=False,
        labels=["Superficial (<70 km)", "Intermedio (70-300 km)", "Profundo (>300 km)"],
    )
    df["rango_magnitud"] = pd.cut(
        df["mag"], bins=[4, 5, 6, 7, np.inf], right=False,
        labels=["4.0-4.9", "5.0-5.9", "6.0-6.9", "7.0 o más"],
    )
    registrar("9_derivadas", "Crea fecha_local (UTC-5), anio, mes, localidad, "
              "zona, clase_profundidad y rango_magnitud", antes, len(df))

    # --- Orden final y guardado ---------------------------------------------
    columnas_finales = [
        "id", "fecha_local", "time", "anio", "mes", "latitude", "longitude",
        "depth", "clase_profundidad", "mag", "magType", "rango_magnitud",
        "place", "localidad", "tiene_ciudad", "zona",
        "type", "status", "net", "updated", "locationSource", "magSource",
    ]
    df = df[columnas_finales].sort_values("fecha_local").reset_index(drop=True)
    df = df.rename(columns={"time": "time_utc"})

    ARCHIVO_CLEAN.parent.mkdir(parents=True, exist_ok=True)
    ARCHIVO_RESUMEN.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(ARCHIVO_CLEAN, index=False, encoding="utf-8-sig")  # utf-8-sig: Excel muestra bien las tildes

    # --- Comprobaciones finales (criterios de aceptación) -------------------
    comprobaciones = {
        "duplicados_por_id": int(df["id"].duplicated().sum()),
        "nulos_en_columnas_clave": int(df[["fecha_local", "latitude", "longitude",
                                           "depth", "mag", "place"]].isna().sum().sum()),
        "registros_sin_peru_en_place": int((~df["place"].str.contains("peru", case=False)).sum()),
        "magnitud_min": float(df["mag"].min()),
        "magnitud_max": float(df["mag"].max()),
        "profundidad_min_km": float(df["depth"].min()),
        "profundidad_max_km": float(df["depth"].max()),
        "fecha_local_min": str(df["fecha_local"].min()),
        "fecha_local_max": str(df["fecha_local"].max()),
    }
    assert comprobaciones["duplicados_por_id"] == 0
    assert comprobaciones["nulos_en_columnas_clave"] == 0
    assert comprobaciones["registros_sin_peru_en_place"] == 0
    assert comprobaciones["magnitud_min"] >= 4.0
    assert comprobaciones["profundidad_min_km"] >= 0

    resumen = {
        "registros_iniciales": filas_iniciales,
        "registros_finales": len(df),
        "registros_eliminados": filas_iniciales - len(df),
        "columnas_finales": len(df.columns),
        "nulos_iniciales_por_columna": nulos_iniciales,
        "paises_descartados": paises_descartados,
        "registros_con_ciudad_de_referencia": int(df["tiene_ciudad"].sum()),
        "registros_con_descripcion_regional": int((~df["tiene_ciudad"]).sum()),
        "pasos": pasos,
        "comprobaciones": comprobaciones,
    }
    ARCHIVO_RESUMEN.write_text(json.dumps(resumen, indent=2, ensure_ascii=False),
                               encoding="utf-8")

    print(f"\nRegistros finales: {len(df)} (de {filas_iniciales})")
    print(f"Países descartados: {paises_descartados}")
    print(f"Comprobaciones: {comprobaciones}")
    print(f"\nGuardado: {ARCHIVO_CLEAN.relative_to(RAIZ)}")
    print(f"Guardado: {ARCHIVO_RESUMEN.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
