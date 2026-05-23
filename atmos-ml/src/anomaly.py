"""
Deteksi anomali dengan Isolation Forest.

Melatih model untuk mengenali lonjakan tidak wajar pada data sensor
(mis. polusi mendadak). Model belajar dari pola data 'normal' lalu
menandai data yang menyimpang jauh sebagai anomali.

Jalankan:  python -m src.anomaly
"""
import joblib
from sklearn.ensemble import IsolationForest

from src.config import CONFIG, project_path
from src.train import load_dataset


def train_anomaly():
    cfg = CONFIG["anomaly"]
    features = CONFIG["features"]
    df = load_dataset()
    X = df[features]

    model = IsolationForest(
        contamination=cfg["contamination"],
        random_state=cfg["random_state"],
        n_estimators=100,
    )
    model.fit(X)

    # Ringkasan: berapa banyak terdeteksi anomali (-1 = anomali, 1 = normal)
    preds = model.predict(X)
    n_anom = int((preds == -1).sum())
    print(f"[OK] Terdeteksi {n_anom} anomali dari {len(X)} data "
          f"({n_anom / len(X) * 100:.1f}%)")

    path = project_path(CONFIG["paths"]["anomaly_model"])
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)
    print(f"[OK] Model anomali disimpan: {path}")
    return model


if __name__ == "__main__":
    train_anomaly()
