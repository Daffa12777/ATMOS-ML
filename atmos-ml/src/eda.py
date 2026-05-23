"""
Exploratory Data Analysis (EDA) sederhana.

Menghasilkan beberapa grafik untuk memahami data sebelum modeling:
- distribusi tiap fitur
- tren gas sepanjang waktu
- jumlah data per kategori AQI
Semua gambar disimpan ke folder reports/.

Jalankan:  python -m src.eda
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.config import CONFIG, project_path
from src.preprocessing import clean
from src.features import add_aqi


def run_eda():
    raw = project_path(CONFIG["paths"]["raw_data"])
    df = add_aqi(clean(pd.read_csv(raw)))
    reports = project_path("reports")
    reports.mkdir(parents=True, exist_ok=True)

    # 1. Distribusi fitur
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    for ax, col in zip(axes, CONFIG["features"]):
        ax.hist(df[col], bins=40, color="#3b82f6", edgecolor="white")
        ax.set_title(f"Distribusi {col}")
    fig.tight_layout()
    fig.savefig(reports / "eda_distribusi.png", dpi=120)

    # 2. Tren gas sepanjang waktu
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(pd.to_datetime(df["timestamp"]), df["gas_ppm"], lw=0.7, color="#ef4444")
    ax.set_title("Tren Gas (ppm) Sepanjang Waktu")
    ax.set_ylabel("ppm")
    fig.tight_layout()
    fig.savefig(reports / "eda_tren_gas.png", dpi=120)

    # 3. Jumlah data per kategori
    fig, ax = plt.subplots(figsize=(7, 4))
    counts = df["category"].value_counts()
    ax.bar(counts.index, counts.values, color="#10b981")
    ax.set_title("Jumlah Data per Kategori AQI")
    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    fig.savefig(reports / "eda_kategori.png", dpi=120)

    print("[OK] 3 grafik EDA disimpan di folder reports/")
    print(df[CONFIG["features"] + ["aqi"]].describe().round(2))


if __name__ == "__main__":
    run_eda()
