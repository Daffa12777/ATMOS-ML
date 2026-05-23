"""
Penyimpanan pembacaan sensor di memori (ring buffer N terakhir).
ESP32 MENGIRIM data (POST /ingest), web MEMBACA (GET /latest, /history).
Sementara (hilang saat restart). Produksi: ganti dengan database.
"""
from collections import deque
from threading import Lock

_MAXLEN = 500
_readings = deque(maxlen=_MAXLEN)
_lock = Lock()


def add(reading: dict) -> None:
    with _lock:
        _readings.append(reading)


def latest() -> dict | None:
    with _lock:
        return _readings[-1] if _readings else None


def history(n: int = 44) -> list:
    with _lock:
        return list(_readings)[-n:]


def count() -> int:
    with _lock:
        return len(_readings)


def clear() -> None:
    with _lock:
        _readings.clear()