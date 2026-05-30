"""
data_loader.py
Carga cacheada y preprocesado del dataset:
  - UNESCO World Heritage Sites (unesco_world_heritage.csv)
"""
import os
import pandas as pd
import streamlit as st

DATA_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# --------------------------------------------------------------------------- #
# UNESCO World Heritage
# --------------------------------------------------------------------------- #
@st.cache_data(show_spinner=False)
def load_unesco() -> pd.DataFrame:
    path = os.path.join(DATA_DIR, "unesco_world_heritage.csv")
    df = pd.read_csv(path, encoding="utf-8", on_bad_lines="skip")

    # Limpiar columnas
    df["date_inscribed"] = pd.to_numeric(df["date_inscribed"], errors="coerce")
    df["latitude"]  = pd.to_numeric(df["latitude"],  errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
    df = df.dropna(subset=["latitude", "longitude", "date_inscribed"])

    # Normalizar categorías
    df["category"] = df["category"].str.strip()

    # Extraer el primer país del campo 'states' (puede ser lista separada por comas)
    df["primary_country"] = df["states"].str.split(",").str[0].str.strip()
    df["country_en"] = df["primary_country"]

    # Diccionario de traducción y simplificación de nombres de países para evitar textos largos y cortados
    COUNTRY_MAPPING = {
        "United Kingdom of Great Britain and Northern Ireland": "Reino Unido",
        "Russian Federation": "Rusia",
        "Iran (Islamic Republic of)": "Irán",
        "United States of America": "EE. UU.",
        "Republic of Korea": "Corea del Sur",
        "Czechia": "Chequia",
        "Türkiye": "Turquía",
        "China": "China",
        "Italy": "Italia",
        "Germany": "Alemania",
        "France": "Francia",
        "Spain": "España",
        "India": "India",
        "Mexico": "México",
        "Japan": "Japón",
        "Brazil": "Brasil",
        "Australia": "Australia",
        "Canada": "Canadá",
        "Greece": "Grecia",
        "Portugal": "Portugal",
        "Egypt": "Egipto",
        "Peru": "Perú",
        "Netherlands": "Países Bajos",
        "Belgium": "Bélgica",
        "Switzerland": "Suiza",
        "Sweden": "Suecia",
        "Poland": "Polonia",
        "Austria": "Austria",
        "Ukraine": "Ucrania",
        "South Africa": "Sudáfrica",
        "Viet Nam": "Vietnam",
        "Syrian Arab Republic": "Siria",
        "Venezuela (Bolivarian Republic of)": "Venezuela",
        "Bolivia (Plurinational State of)": "Bolivia",
        "Tanzania, United Republic of": "Tanzania",
        "Lao People's Democratic Republic": "Laos"
    }
    df["primary_country"] = df["primary_country"].replace(COUNTRY_MAPPING)

    # Normalizar campo 'danger'
    df["in_danger"] = df["danger"].apply(
        lambda x: True if str(x).startswith("Y") or str(x) == "1" else False
    )

    # Limpiar descripción (recortar)
    df["short_description"] = df["short_description"].astype(str).str[:1000]

    # Obtener región simple
    df["region_simple"] = df["region"].str.split(",").str[0].str.strip()

    return df
