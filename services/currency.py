"""Konversi mata uang dari Rupiah.

Mencoba kurs langsung (open.er-api.com, di-cache 1 jam). Jika gagal, memakai
kurs cadangan perkiraan agar aplikasi tetap berfungsi tanpa internet.
"""
import json
import threading
import time
from decimal import Decimal
from urllib.request import urlopen

MATA_UANG = {
    "USD": "Dolar AS",
    "EUR": "Euro",
    "SGD": "Dolar Singapura",
    "MYR": "Ringgit Malaysia",
    "JPY": "Yen Jepang",
    "GBP": "Poundsterling",
    "AUD": "Dolar Australia",
    "SAR": "Riyal Saudi",
}

# 1 IDR = ... (perkiraan, hanya cadangan)
KURS_CADANGAN = {
    "USD": Decimal("0.000060"),
    "EUR": Decimal("0.000052"),
    "SGD": Decimal("0.000078"),
    "MYR": Decimal("0.000260"),
    "JPY": Decimal("0.0091"),
    "GBP": Decimal("0.000045"),
    "AUD": Decimal("0.000092"),
    "SAR": Decimal("0.000225"),
}

_URL = "https://open.er-api.com/v6/latest/IDR"
_TTL = 3600
_kunci = threading.Lock()
_cache = {"waktu": 0.0, "kurs": None}


def _ambil_langsung():
    try:
        with urlopen(_URL, timeout=3) as r:
            data = json.load(r)
        if data.get("result") != "success":
            return None
        rates = data["rates"]
        return {k: Decimal(str(rates[k])) for k in MATA_UANG if k in rates} or None
    except Exception:
        return None


def dapatkan_kurs():
    """Kembalikan (kurs: dict[str, Decimal], sumber: 'langsung' | 'cadangan')."""
    with _kunci:
        if _cache["kurs"] and time.monotonic() - _cache["waktu"] < _TTL:
            return _cache["kurs"], "langsung"
        kurs = _ambil_langsung()
        if kurs:
            _cache.update(waktu=time.monotonic(), kurs=kurs)
            return kurs, "langsung"
        return KURS_CADANGAN, "cadangan"


def konversi(kode: str) -> dict:
    kurs, sumber = dapatkan_kurs()
    k = kurs.get(kode) or KURS_CADANGAN[kode]
    return {"kode": kode, "kurs": float(k), "sumber": sumber}
