import os
from decimal import Decimal, ROUND_HALF_UP

from flask import Flask, jsonify, render_template, request

from patterns import DiskonError, dapatkan_factory, daftar_jenis
from services import currency
from services.riwayat import Riwayat

app = Flask(__name__, instance_relative_config=True)
os.makedirs(app.instance_path, exist_ok=True)
riwayat = Riwayat(os.path.join(app.instance_path, "riwayat.db"))


def _proses(data: dict):
    """Hitung diskon lewat factory, lalu tambahkan konversi bila diminta."""
    if not isinstance(data, dict):
        raise DiskonError("Permintaan tidak valid.")
    hasil = dapatkan_factory(data.get("jenis", "")).hitung(data.get("harga"), data.get("nilai"))
    keluaran = hasil.ke_dict()

    kode = (data.get("mata_uang") or "IDR").upper()
    keluaran["konversi"] = None
    if kode != "IDR":
        if kode not in currency.MATA_UANG:
            raise DiskonError("Mata uang tidak didukung.")
        info = currency.konversi(kode)
        kurs = Decimal(str(info["kurs"]))
        info["harga_akhir"] = float((hasil.harga_akhir * kurs).quantize(Decimal("0.01"), ROUND_HALF_UP))
        info["potongan"] = float((hasil.potongan * kurs).quantize(Decimal("0.01"), ROUND_HALF_UP))
        keluaran["konversi"] = info
    return keluaran


@app.errorhandler(DiskonError)
def galat_diskon(e):
    return jsonify(galat=str(e)), 400


@app.get("/")
def beranda():
    return render_template("index.html", jenis=daftar_jenis(), mata_uang=currency.MATA_UANG)


@app.post("/api/hitung")
def api_hitung():
    return jsonify(_proses(request.get_json(silent=True)))


@app.get("/api/riwayat")
def api_riwayat():
    return jsonify(riwayat.daftar())


@app.post("/api/riwayat")
def api_simpan():
    hasil = _proses(request.get_json(silent=True))
    konversi = hasil["konversi"]
    item = riwayat.tambah(
        hasil,
        mata_uang=konversi["kode"] if konversi else None,
        harga_akhir_konversi=konversi["harga_akhir"] if konversi else None,
    )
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
