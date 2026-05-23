"""
Feature engineering & pelabelan.

Menambahkan kolom turunan:
- aqi      : nilai AQI hasil konversi dari gas_ppm
- category : label kategori (Good/Moderate/dst) -> ini target model klasifikasi

Fungsi add_aqi() dipakai modul training dan EDA.
"""
import pandas as pd

from src.config import CONFIG
from src.aqi import ppm_to_aqi, aqi_to_category


def add_aqi(df: pd.DataFrame) -> pd.DataFrame:
    """Tambahkan kolom 'aqi' dan 'category' berdasarkan gas_ppm."""
    df = df.copy()
    categories = CONFIG["aqi_categories"]
    df["aqi"] = df["gas_ppm"].apply(ppm_to_aqi)
    df["category"] = df["aqi"].apply(lambda a: aqi_to_category(a, categories)["name"])
    return df
