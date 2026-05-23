"""
Simulator sensor (ESP32 virtual). Kirim pembacaan ke POST /ingest berkala.
Uji integrasi penuh:
  Terminal 1: uvicorn src.api:app --reload
  Terminal 2: python tools/sensor_sim.py
Butuh: pip install requests
"""
import argparse
import random
import time

import requests

API_URL = "http://127.0.0.1:8000"


def main():
    parser = argparse.ArgumentParser(description="ESP32 virtual untuk ATMOS")
    parser.add_argument("--url", default=API_URL)
    parser.add_argument("--interval", type=float, default=2.5)
    args = parser.parse_args()

    gas, temp, hum = 480.0, 28.0, 58.0
    print(f"[sensor-sim] kirim ke {args.url}/ingest tiap {args.interval}s\n")

    while True:
        gas += random.uniform(-35, 35) + (480 - gas) * 0.04
        if random.random() < 0.05:
            gas += random.uniform(600, 2800)
        gas = max(360.0, gas)
        temp += random.uniform(-0.25, 0.25) + (28 - temp) * 0.05
        hum += random.uniform(-0.7, 0.7) + (58 - hum) * 0.05
        hum = min(95.0, max(25.0, hum))

        payload = {"gas_ppm": round(gas, 1),
                   "temperature": round(temp, 1),
                   "humidity": round(hum, 1)}
        try:
            d = requests.post(f"{args.url}/ingest", json=payload, timeout=5).json()
            flag = " [ANOMALI]" if d.get("is_anomaly") else ""
            print(f"  kirim {payload} -> AQI {d['aqi']:>3} ({d['category']}){flag}")
        except Exception as e:
            print(f"  [gagal] {e} — API sudah jalan?")
        time.sleep(args.interval)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[sensor-sim] berhenti.")