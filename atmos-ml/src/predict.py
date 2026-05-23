"""
Inferensi (prediksi) untuk satu pembacaan sensor.

Memuat model klasifikasi & model anomali, lalu menghasilkan output lengkap:
nilai AQI, kategori, warna indikator, dan status anomali. Fungsi predict_one()
dipakai oleh API (src/api.py).

Jalankan demo CLI:  python -m src.predict
"""
from functools import lru_cache

import joblib
import pandas as pd

from src.config import CONFIG, project_path
from src.aqi import ppm_to_aqi, aqi_to_category


@lru_cache(maxsize=1)
def _load_models():
    """Load model sekali saja lalu di-cache (hemat waktu saat API jalan)."""
    clf = joblib.load(project_path(CONFIG["paths"]["model"]))
    anomaly = joblib.load(project_path(CONFIG["paths"]["anomaly_model"]))
    return clf, anomaly


def predict_one(gas_ppm: float, temperature: float, humidity: float) -> dict:
    """Prediksi kualitas udara dari satu set pembacaan sensor."""
    clf, anomaly = _load_models()
    features = CONFIG["features"]
    X = pd.DataFrame([[gas_ppm, temperature, humidity]], columns=features)

    category = clf.predict(X)[0]                 # hasil model ML
    aqi = ppm_to_aqi(gas_ppm)                     # nilai AQI numerik
    color = aqi_to_category(aqi, CONFIG["aqi_categories"])["color"]
    is_anomaly = bool(anomaly.predict(X)[0] == -1)

    return {
        "gas_ppm": round(float(gas_ppm), 1),
        "temperature": round(float(temperature), 1),
        "humidity": round(float(humidity), 1),
        "aqi": aqi,
        "category": category,
        "color": color,
        "is_anomaly": is_anomaly,
    }


if __name__ == "__main__":
    # Beberapa contoh pembacaan
    samples = [
        (380, 27.5, 55),    # bersih
        (850, 30.0, 48),    # sedang
        (1600, 31.2, 45),   # tidak sehat
        (4200, 33.0, 40),   # sangat tidak sehat / anomali
    ]
    for g, t, h in samples:
        print(predict_one(g, t, h))
