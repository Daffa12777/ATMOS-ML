"""
Konversi pembacaan gas (ppm dari MQ-135) menjadi nilai AQI dan kategori.

CATATAN PENTING:
Breakpoint di bawah ini adalah pendekatan untuk gas CO2-equivalent dari
MQ-135 dan HARUS dikalibrasi terhadap alat ukur referensi untuk hasil
akurat. Untuk keperluan tugas/demo, nilai ini sudah cukup representatif.
"""
from typing import List, Dict

# (ppm_low, ppm_high, aqi_low, aqi_high) - interpolasi linear di tiap segmen
BREAKPOINTS = [
    (0,    400,   0,   50),    # udara bersih (CO2 luar ruangan ~400 ppm)
    (400,  1000,  51,  100),   # sedang
    (1000, 2000,  101, 150),   # tidak sehat
    (2000, 5000,  151, 200),   # sangat tidak sehat
    (5000, 10000, 201, 300),   # berbahaya
]


def ppm_to_aqi(ppm: float) -> int:
    """Hitung nilai AQI dari konsentrasi gas (ppm) memakai interpolasi linear."""
    ppm = max(0.0, float(ppm))
    for lo, hi, aqi_lo, aqi_hi in BREAKPOINTS:
        if lo <= ppm <= hi:
            aqi = (aqi_hi - aqi_lo) / (hi - lo) * (ppm - lo) + aqi_lo
            return int(round(aqi))
    return 300  # di atas batas tertinggi -> dianggap berbahaya maksimum


def aqi_to_category(aqi: int, categories: List[Dict]) -> Dict:
    """Petakan nilai AQI ke kategori (Good/Moderate/dst) beserta warnanya."""
    for cat in categories:
        if cat["min"] <= aqi <= cat["max"]:
            return cat
    return categories[-1]  # fallback ke kategori paling buruk


if __name__ == "__main__":
    # Tes cepat
    from src.config import CONFIG
    cats = CONFIG["aqi_categories"]
    for sample in [350, 700, 1500, 3000, 8000]:
        a = ppm_to_aqi(sample)
        c = aqi_to_category(a, cats)
        print(f"{sample:>6} ppm -> AQI {a:>3} -> {c['name']} ({c['color']})")
