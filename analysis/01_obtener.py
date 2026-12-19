"""
Etapa 2 - Obtención de datos.

Descarga el catálogo de sismos del USGS (API FDSN) para la zona del Perú
y lo guarda SIN MODIFICAR en data/raw/. También guarda un archivo con los
metadatos de la descarga (URL, fecha, filas y columnas).

Ejecutar desde la raíz del proyecto:
    py analysis/01_obtener.py
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd

# Carpetas del proyecto (relativas a este archivo)
RAIZ = Path(__file__).resolve().parent.parent
CARPETA_RAW = RAIZ / "data" / "raw"
ARCHIVO_RAW = CARPETA_RAW / "usgs_sismos_raw.csv"
ARCHIVO_META = CARPETA_RAW / "metadata_descarga.json"

# Parámetros de la consulta.
# El rectángulo cubre todo el Perú (y también partes de países vecinos,
# que se filtran en la etapa de limpieza).
# endtime es exclusivo: "2026-12-19" incluye todo el 18/12/2026.
PARAMETROS = {
    "format": "csv",
    "starttime": "2000-01-01",
    "endtime": "2026-12-19",
    "minlatitude": -18.5,
    "maxlatitude": 0,
    "minlongitude": -82,
    "maxlongitude": -68,
    "minmagnitude": 4,
    "orderby": "time-asc",
}
URL_BASE = "https://earthquake.usgs.gov/fdsnws/event/1/query"


def descargar() -> str:
    """Descarga el CSV y lo guarda tal cual llega del servidor."""
    url = f"{URL_BASE}?{urlencode(PARAMETROS)}"
    print(f"Descargando: {url}")
    with urlopen(url, timeout=120) as respuesta:
        contenido = respuesta.read()

    CARPETA_RAW.mkdir(parents=True, exist_ok=True)
    ARCHIVO_RAW.write_bytes(contenido)
    print(f"Guardado en: {ARCHIVO_RAW.relative_to(RAIZ)}")
    return url


def guardar_metadatos(url: str) -> None:
    """Lee el CSV descargado y registra cuántas filas y columnas tiene."""
    df = pd.read_csv(ARCHIVO_RAW)
    metadatos = {
        "fuente": "U.S. Geological Survey (USGS) - FDSN Event Web Service",
        "url": url,
        "fecha_descarga_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "filas": int(df.shape[0]),
        "columnas": int(df.shape[1]),
        "nombres_columnas": list(df.columns),
        "primer_sismo_utc": df["time"].min(),
        "ultimo_sismo_utc": df["time"].max(),
    }
    ARCHIVO_META.write_text(json.dumps(metadatos, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Filas: {metadatos['filas']} | Columnas: {metadatos['columnas']}")
    print(f"Periodo: {metadatos['primer_sismo_utc']} -> {metadatos['ultimo_sismo_utc']}")


if __name__ == "__main__":
    url_usada = descargar()
    guardar_metadatos(url_usada)
