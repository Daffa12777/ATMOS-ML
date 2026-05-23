# ATMOS — ML Air Quality Monitoring

Bagian **Machine Learning** dari project ATMOS: sistem monitoring kualitas udara
kampus berbasis IoT. Modul ini menerima data sensor (gas, suhu, kelembaban),
lalu menghasilkan **kategori kualitas udara**, **nilai AQI**, dan **deteksi anomali**,
yang disajikan lewat REST API untuk dikonsumsi dashboard web.

## Pipeline

```
Data sensor → Preprocessing → Fitur + Label AQI → Training → API prediksi
```

## Struktur Folder

```
atmos-ml/
├── data/
│   ├── raw/            # data mentah dari sensor (atau dummy)
│   ├── processed/      # data sudah dibersihkan
│   └── external/       # dataset AQI publik (referensi)
├── models/             # model terlatih (.pkl)
├── reports/            # grafik EDA & confusion matrix
├── notebooks/          # eksperimen (opsional)
├── src/
│   ├── config.py       # loader konfigurasi
│   ├── aqi.py          # konversi ppm → AQI & kategori
│   ├── data_generator.py  # buat data dummy
│   ├── preprocessing.py   # bersihkan data
│   ├── features.py        # tambah kolom AQI & label
│   ├── eda.py             # grafik eksplorasi data
│   ├── train.py           # latih model klasifikasi
│   ├── anomaly.py         # latih model deteksi anomali
│   ├── predict.py         # inferensi
│   └── api.py             # REST API (FastAPI)
├── config.yaml         # semua parameter
├── requirements.txt
└── README.md
```

## Cara Menjalankan

```bash
# 1. Install dependency
pip install -r requirements.txt

# 2. Buat data dummy (sebelum sensor asli siap)
python -m src.data_generator

# 3. (Opsional) Lihat eksplorasi data
python -m src.eda

# 4. Latih model klasifikasi
python -m src.train

# 5. Latih model deteksi anomali
python -m src.anomaly

# 6. Tes prediksi via CLI
python -m src.predict

# 7. Jalankan API (dipakai Tim Web)
uvicorn src.api:app --reload
# Buka dokumentasi interaktif: http://127.0.0.1:8000/docs
```

## Contoh Pakai API

Request:
```json
POST /predict
{ "gas_ppm": 850, "temperature": 29.5, "humidity": 55 }
```

Response:
```json
{
  "gas_ppm": 850.0,
  "temperature": 29.5,
  "humidity": 55.0,
  "aqi": 92,
  "category": "Moderate",
  "color": "yellow",
  "is_anomaly": false
}
```

## Catatan

- Breakpoint konversi ppm→AQI (`src/aqi.py`) adalah **pendekatan** dan sebaiknya
  dikalibrasi dengan alat ukur referensi untuk hasil akurat.
- **Samakan format kolom data** (`gas_ppm, temperature, humidity, timestamp`)
  dengan Tim IoT sejak awal agar tidak perlu rework.
- Saat data sensor asli sudah masuk, cukup ganti isi `data/raw/sensor_data.csv`
  lalu jalankan ulang `train.py` dan `anomaly.py`.
