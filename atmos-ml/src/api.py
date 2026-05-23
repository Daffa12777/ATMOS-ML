"""
REST API untuk melayani prediksi ke Tim Web / dashboard ATMOS.

Endpoint:
  GET  /          -> info & status
  GET  /health    -> cek API hidup
  POST /predict   -> kirim {gas_ppm, temperature, humidity}, balikan prediksi

Jalankan:  uvicorn src.api:app --reload
Dokumentasi interaktif otomatis di:  http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.predict import predict_one

app = FastAPI(
    title="ATMOS Air Quality API",
    description="API prediksi kualitas udara untuk sistem monitoring ATMOS.",
    version="1.0.0",
)

# Izinkan akses dari frontend (dashboard web) domain mana pun (untuk dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class SensorReading(BaseModel):
    """Skema input dari ESP32 / dashboard."""
    gas_ppm: float = Field(..., ge=0, example=850)
    temperature: float = Field(..., example=29.5)
    humidity: float = Field(..., ge=0, le=100, example=55)


@app.get("/")
def root():
    return {"app": "ATMOS Air Quality API", "status": "running", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(reading: SensorReading):
    """Terima pembacaan sensor, kembalikan AQI + kategori + status anomali."""
    return predict_one(reading.gas_ppm, reading.temperature, reading.humidity)
