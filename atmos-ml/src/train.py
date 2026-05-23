"""
Training model klasifikasi kualitas udara.

Alur: baca data mentah -> bersihkan -> tambah fitur AQI/label ->
split train/test -> latih Pipeline(Scaler + RandomForest) -> evaluasi ->
simpan model + confusion matrix.

Model menerima input mentah [gas_ppm, temperature, humidity] dan
mengeluarkan kategori kualitas udara. Dengan begitu, sistem nantinya
tidak bergantung pada rumus AQI hardcode dan bisa dilatih ulang dengan
data sensor terkalibrasi.

Jalankan:  python -m src.train
"""
import matplotlib
matplotlib.use("Agg")  # backend tanpa GUI
import matplotlib.pyplot as plt

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix, ConfusionMatrixDisplay,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.config import CONFIG, project_path
from src.preprocessing import clean
from src.features import add_aqi


def load_dataset() -> pd.DataFrame:
    """Baca data mentah, bersihkan, lalu tambahkan label kategori."""
    raw = project_path(CONFIG["paths"]["raw_data"])
    df = pd.read_csv(raw)
    df = clean(df)
    df = add_aqi(df)
    return df


def train():
    cfg = CONFIG["training"]
    features = CONFIG["features"]
    df = load_dataset()

    X = df[features]
    y = df["category"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=cfg["test_size"],
        random_state=cfg["random_state"],
        stratify=y,
    )

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", RandomForestClassifier(
            n_estimators=cfg["n_estimators"],
            random_state=cfg["random_state"],
            class_weight="balanced",
        )),
    ])
    model.fit(X_train, y_train)

    # Evaluasi
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"\n=== Hasil Evaluasi Model ===")
    print(f"Akurasi: {acc:.4f}\n")
    print(classification_report(y_test, y_pred, zero_division=0))

    # Simpan confusion matrix sebagai gambar
    labels = sorted(y.unique())
    cm = confusion_matrix(y_test, y_pred, labels=labels)
    disp = ConfusionMatrixDisplay(cm, display_labels=labels)
    fig, ax = plt.subplots(figsize=(7, 6))
    disp.plot(ax=ax, cmap="Blues", xticks_rotation=45, colorbar=False)
    ax.set_title("Confusion Matrix - ATMOS Classifier")
    fig.tight_layout()
    cm_path = project_path("reports/confusion_matrix.png")
    fig.savefig(cm_path, dpi=120)
    print(f"\n[OK] Confusion matrix disimpan: {cm_path}")

    # Simpan model (pipeline lengkap: scaler + classifier)
    model_path = project_path(CONFIG["paths"]["model"])
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    print(f"[OK] Model disimpan: {model_path}")
    return model


if __name__ == "__main__":
    train()
