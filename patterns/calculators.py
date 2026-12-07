"""TEMPLATE METHOD: hitung() menetapkan urutan langkah perhitungan.

Langkah yang sama ditulis sekali di kelas induk.
Langkah yang berbeda per jenis diskon diisi oleh subclass.
"""
from abc import ABC, abstractmethod


class DiskonError(ValueError):
    """Pesan kesalahan yang aman ditampilkan ke pengguna."""


class KalkulatorDiskon(ABC):
    kode = ""
    label = ""

    def hitung(self, harga, nilai):                       # <- template method
        self.validasi_harga(harga)                        # 1. sama untuk semua
        self.validasi_nilai(nilai)                        # 2. beda per jenis
        potongan = self.hitung_potongan(harga, nilai)     # 3. beda per jenis
        potongan = min(potongan, harga)                   # 4. sama untuk semua
        harga_akhir = harga - potongan                    # 5. sama untuk semua
        return {
            "jenis": self.kode,
            "label": self.label,
            "harga_awal": round(harga, 2),
            "nilai_diskon": nilai,
            "potongan": round(potongan, 2),
            "harga_akhir": round(harga_akhir, 2),
            "persen_hemat": round(potongan / harga * 100, 2),
        }

    def validasi_harga(self, harga):
        if harga <= 0 or harga > 1e13:
            raise DiskonError("Harga awal harus lebih dari 0.")

    @abstractmethod
    def validasi_nilai(self, nilai): ...

    @abstractmethod
    def hitung_potongan(self, harga, nilai): ...


class KalkulatorPersentase(KalkulatorDiskon):
    kode = "persen"
    label = "Persentase"

    def validasi_nilai(self, nilai):
        if not 0 <= nilai <= 100:
            raise DiskonError("Diskon persentase harus antara 0 dan 100.")

    def hitung_potongan(self, harga, nilai):
        return harga * nilai / 100


class KalkulatorNominal(KalkulatorDiskon):
    kode = "nominal"
    label = "Nominal"

    def validasi_nilai(self, nilai):
        if nilai < 0:
            raise DiskonError("Diskon nominal tidak boleh negatif.")

    def hitung_potongan(self, harga, nilai):
        return nilai
