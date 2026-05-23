"""
Loader konfigurasi terpusat.
Membaca config.yaml dan menyediakan path absolut relatif ke root project,
sehingga kode bisa dijalankan dari mana saja tanpa salah path.
"""
from pathlib import Path
import yaml

# Root project = satu level di atas folder src/
PROJECT_ROOT = Path(__file__).resolve().parents[1]


def project_path(relative: str) -> Path:
    """Ubah path relatif (dari config.yaml) menjadi path absolut."""
    return PROJECT_ROOT / relative


def load_config(path: str = "config.yaml") -> dict:
    """Baca file konfigurasi YAML dan kembalikan sebagai dict."""
    cfg_path = PROJECT_ROOT / path
    with open(cfg_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


# Konfigurasi global, di-load sekali saat modul diimport
CONFIG = load_config()
