"""
Generator data sensor dummy.

Dipakai SEBELUM sensor asli siap, supaya Tim ML bisa langsung mulai
preprocessing & training. Format kolom dibuat SAMA PERSIS dengan rencana
data dari Tim IoT: timestamp, gas_ppm, temperature, humidity.

Data disimulasikan dengan pola harian + noise + beberapa lonjakan (anomali)
agar realistis untuk melatih model klasifikasi & deteksi anomali.

Jalankan:  python -m src.data_generator
"""
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

from src.config import CONFIG, project_path


def generate(n_days: int = 14, freq_min: int = 10, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    periods = int(n_days * 24 * 60 / freq_min)
    start = datetime.now() - timedelta(days=n_days)
    timestamps = [start + timedelta(minutes=freq_min * i) for i in range(periods)]

    # Jam dalam bentuk desimal (untuk pola harian)
    hour = np.array([ts.hour + ts.minute / 60 for ts in timestamps])

    # Gas: baseline ~500 ppm, naik di siang/sore (aktivitas tinggi), + noise
    daily_pattern = 120 * np.sin((hour - 6) / 24 * 2 * np.pi)
    gas = 500 + daily_pattern + rng.normal(0, 40, periods)
    gas = np.clip(gas, 350, None)

    # Tambah beberapa "event polusi" berkelanjutan (beberapa jam) supaya
    # semua kategori AQI terwakili dengan baik saat training model.
    target_levels = [800, 1300, 1800, 2500, 3500, 6000]  # ppm tiap event
    for _ in range(18):
        start = int(rng.integers(0, periods - 30))
        duration = int(rng.integers(6, 30))    # 1-5 jam (interval 10 menit)
        level = rng.choice(target_levels)
        end = min(start + duration, periods)
        gas[start:end] = level + rng.normal(0, level * 0.05, end - start)

    # Suntikkan anomali (lonjakan tajam sesaat) ~2% data, mis. bakar sampah
    n_anomaly = max(1, int(0.02 * periods))
    anomaly_idx = rng.choice(periods, n_anomaly, replace=False)
    gas[anomaly_idx] += rng.uniform(800, 3000, n_anomaly)
    gas = np.clip(gas, 350, None)

    # Suhu: pola harian 24-32 C
    temp = 28 + 4 * np.sin((hour - 9) / 24 * 2 * np.pi) + rng.normal(0, 0.8, periods)

    # Kelembaban: cenderung berkebalikan dengan suhu
    hum = 60 - 1.2 * (temp - 28) + rng.normal(0, 3, periods)
    hum = np.clip(hum, 20, 95)

    return pd.DataFrame({
        "timestamp": timestamps,
        "gas_ppm": np.round(gas, 1),
        "temperature": np.round(temp, 1),
        "humidity": np.round(hum, 1),
    })


def main():
    cfg = CONFIG["data_generator"]
    df = generate(cfg["n_days"], cfg["freq_min"], cfg["seed"])
    out = project_path(CONFIG["paths"]["raw_data"])
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"[OK] {len(df)} baris data dummy disimpan ke: {out}")
    print(df.head())


if __name__ == "__main__":
    main()
