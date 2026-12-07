import math
import os

from flask import Flask, jsonify, request

from patterns.calculators import DiskonError
from patterns.factories import dapatkan_factory
from services import currency
from services.riwayat import Riwayat

# Folder "tampilan" berisi index.html, style.css, dan script.js
app = Flask(__name__, static_folder="tampilan", static_url_path="", instance_relative_config=True)
os.makedirs(app.instance_path, exist_ok=True)
riwayat = Riwayat(os.path.join(app.instance_path, "riwayat.db"))


def ke_angka(x, nama):
    try:
        n = float(x)
    except (TypeError, ValueError):
        raise DiskonError(f"{nama} harus berupa angka.") from None
    if isinstance(x, bool) or not math.isfinite(n):
        raise DiskonError(f"{nama} harus berupa angka.")
    return n


def proses(data):
    if not isinstance(data, dict):
        raise DiskonError("Permintaan tidak valid.")
    factory = dapatkan_factory(data.get("jenis"))
    hasil = factory.hitung(ke_angka(data.get("harga"), "Harga awal"),
                           ke_angka(data.get("nilai"), "Besar diskon"))

    kode = str(data.get("mata_uang") or "IDR").upper()
    hasil["konversi"] = None
    if kode != "IDR":
        if kode not in currency.MATA_UANG:
            raise DiskonError("Mata uang tidak didukung.")
        info = currency.konversi(kode)
        info["harga_akhir"] = round(hasil["harga_akhir"] * info["kurs"], 2)
        hasil["konversi"] = info
    return hasil


@app.errorhandler(DiskonError)
def galat_diskon(e):
    return jsonify(galat=str(e)), 400


@app.get("/")
def beranda():
    return app.send_static_file("index.html")


@app.post("/api/hitung")
def api_hitung():
    return jsonify(proses(request.get_json(silent=True)))


@app.get("/api/riwayat")
def api_riwayat():
    return jsonify(riwayat.daftar())


@app.post("/api/riwayat")
def api_simpan():
    hasil = proses(request.get_json(silent=True))
    k = hasil["konversi"]
    item = riwayat.tambah(hasil, k["kode"] if k else None, k["harga_akhir"] if k else None)
    return jsonify(item), 201


@app.delete("/api/riwayat/<int:id_>")
def api_hapus(id_):
    if not riwayat.hapus(id_):
        return jsonify(galat="Riwayat tidak ditemukan."), 404
    return "", 204


@app.delete("/api/riwayat")
def api_kosongkan():
    riwayat.kosongkan()
    return "", 204


if __name__ == "__main__":
    app.run(debug=True)
