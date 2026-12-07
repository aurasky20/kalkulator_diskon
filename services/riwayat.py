"""Penyimpanan riwayat perhitungan (SQLite)."""
import sqlite3
from contextlib import closing
from datetime import datetime, timezone

KOLOM = (
    "id, waktu, jenis, label, harga_awal, nilai_diskon, potongan, "
    "harga_akhir, mata_uang, harga_akhir_konversi"
)


class Riwayat:
    def __init__(self, path: str):
        self.path = path
        with closing(self._koneksi()) as db, db:
            db.execute(
                """CREATE TABLE IF NOT EXISTS riwayat (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    waktu TEXT NOT NULL,
                    jenis TEXT NOT NULL,
                    label TEXT NOT NULL,
                    harga_awal REAL NOT NULL,
                    nilai_diskon REAL NOT NULL,
                    potongan REAL NOT NULL,
                    harga_akhir REAL NOT NULL,
                    mata_uang TEXT,
                    harga_akhir_konversi REAL
                )"""
            )

    def _koneksi(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db

    def tambah(self, hasil: dict, mata_uang=None, harga_akhir_konversi=None) -> dict:
        waktu = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with closing(self._koneksi()) as db, db:
            cur = db.execute(
                """INSERT INTO riwayat (waktu, jenis, label, harga_awal, nilai_diskon,
                   potongan, harga_akhir, mata_uang, harga_akhir_konversi)
                   VALUES (?,?,?,?,?,?,?,?,?)""",
                (
                    waktu, hasil["jenis"], hasil["label"], hasil["harga_awal"],
                    hasil["nilai_diskon"], hasil["potongan"], hasil["harga_akhir"],
                    mata_uang, harga_akhir_konversi,
                ),
            )
            baris = db.execute(
                f"SELECT {KOLOM} FROM riwayat WHERE id = ?", (cur.lastrowid,)
            ).fetchone()
        return dict(baris)

    def daftar(self, batas: int = 50) -> list:
        with closing(self._koneksi()) as db:
            baris = db.execute(
                f"SELECT {KOLOM} FROM riwayat ORDER BY id DESC LIMIT ?", (batas,)
            ).fetchall()
        return [dict(b) for b in baris]

    def hapus(self, id_: int) -> bool:
        with closing(self._koneksi()) as db, db:
            return db.execute("DELETE FROM riwayat WHERE id = ?", (id_,)).rowcount > 0

    def kosongkan(self) -> None:
        with closing(self._koneksi()) as db, db:
            db.execute("DELETE FROM riwayat")
