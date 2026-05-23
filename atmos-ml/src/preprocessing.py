"""
Pembersihan data sensor.

Membaca data mentah, membuang nilai yang tidak masuk akal / kosong / duplikat,
lalu menyimpan data bersih. Fungsi clean() bisa diimport modul lain.

Jalankan:  python -m src.preprocessing
"""
import pandas as pd

from src.config import CONFIG, project_path


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Bersihkan dataframe sensor: parsing waktu, buang outlier mustahil, dll."""
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    # Buang duplikat waktu & nilai kosong
    df = df.drop_duplicates(subset="timestamp")
    df = df.dropna(subset=["gas_ppm", "temperature", "humidity"])

    # Filter nilai yang tidak masuk akal secara fisik
    df = df[df["gas_ppm"].between(0, 20000)]
    df = df[df["temperature"].between(-10, 60)]
    df = df[df["humidity"].between(0, 100)]

    return df.sort_values("timestamp").reset_index(drop=True)


def main():
    raw = project_path(CONFIG["paths"]["raw_data"])
    df = pd.read_csv(raw)
    before = len(df)
    df = clean(df)
    out = project_path(CONFIG["paths"]["processed_data"])
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"[OK] Data dibersihkan: {before} -> {len(df)} baris")
    print(f"     Disimpan ke: {out}")


if __name__ == "__main__":
    main()
