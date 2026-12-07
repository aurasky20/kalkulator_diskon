"""Template Method Pattern.

`KalkulatorDiskon.hitung()` adalah template method: urutan langkahnya tetap,
sedangkan langkah yang berbeda per jenis diskon (`validasi_nilai`,
`hitung_potongan`, `jelaskan_potongan`) diisi oleh subclass.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

DUA_DESIMAL = Decimal("0.01")
HARGA_MAKS = Decimal("10000000000000")  # 10 triliun


class DiskonError(ValueError):
    """Masukan tidak valid; pesannya aman ditampilkan ke pengguna."""


def _angka(x: Decimal) -> str:
    teks = f"{x:,.0f}" if x == x.to_integral() else f"{x:,.2f}".rstrip("0").rstrip(".")
    return teks.replace(",", "_").replace(".", ",").replace("_", ".")


def _rupiah(x: Decimal) -> str:
    return f"Rp {_angka(x)}"


@dataclass(frozen=True)
class HasilDiskon:
    jenis: str
    label: str
    satuan: str
    harga_awal: Decimal
    nilai_diskon: Decimal
    potongan: Decimal
    harga_akhir: Decimal
    persen_hemat: Decimal
    langkah: tuple

    def ke_dict(self) -> dict:
        return {
            "jenis": self.jenis,
            "label": self.label,
            "satuan": self.satuan,
            "harga_awal": float(self.harga_awal),
            "nilai_diskon": float(self.nilai_diskon),
            "potongan": float(self.potongan),
            "harga_akhir": float(self.harga_akhir),
            "persen_hemat": float(self.persen_hemat),
            "langkah": list(self.langkah),
        }


class KalkulatorDiskon(ABC):
    kode: str = ""
    label: str = ""
    satuan: str = ""

    # ---- Template method -------------------------------------------------
    def hitung(self, harga, nilai) -> HasilDiskon:
        harga = self._ke_decimal(harga, "Harga awal")
        nilai = self._ke_decimal(nilai, "Besar diskon")
        langkah = []

        self.validasi_harga(harga)
        self.validasi_nilai(nilai)
        langkah.append("Memeriksa harga awal dan besar diskon.")

        potongan = self.hitung_potongan(harga, nilai).quantize(DUA_DESIMAL, ROUND_HALF_UP)
        langkah.append(self.jelaskan_potongan(harga, nilai, potongan))

        potongan_akhir = self.batasi_potongan(harga, potongan)
        if potongan_akhir != potongan:
            langkah.append(
                f"Potongan melebihi harga, dibatasi menjadi {_rupiah(potongan_akhir)}."
            )

        harga_akhir = harga - potongan_akhir
        langkah.append(
            f"Harga akhir = {_rupiah(harga)} − {_rupiah(potongan_akhir)} = {_rupiah(harga_akhir)}."
        )

        persen_hemat = (potongan_akhir / harga * 100).quantize(DUA_DESIMAL, ROUND_HALF_UP)
        return HasilDiskon(
            jenis=self.kode,
            label=self.label,
            satuan=self.satuan,
            harga_awal=harga.quantize(DUA_DESIMAL, ROUND_HALF_UP),
            nilai_diskon=nilai,
            potongan=potongan_akhir,
            harga_akhir=harga_akhir.quantize(DUA_DESIMAL, ROUND_HALF_UP),
            persen_hemat=persen_hemat,
            langkah=tuple(langkah),
        )

    # ---- Langkah tetap (sama untuk semua jenis) -------------------------
    @staticmethod
    def _ke_decimal(x, nama: str) -> Decimal:
        if isinstance(x, bool) or x is None or x == "":
            raise DiskonError(f"{nama} wajib diisi.")
        try:
            d = Decimal(str(x).strip())
        except InvalidOperation:
            raise DiskonError(f"{nama} harus berupa angka.") from None
        if not d.is_finite():
            raise DiskonError(f"{nama} harus berupa angka.")
        return d

    @staticmethod
    def validasi_harga(harga: Decimal) -> None:
        if harga <= 0:
            raise DiskonError("Harga awal harus lebih dari 0.")
        if harga > HARGA_MAKS:
            raise DiskonError("Harga awal terlalu besar.")

    # ---- Hook (default, boleh di-override) ------------------------------
    def batasi_potongan(self, harga: Decimal, potongan: Decimal) -> Decimal:
        return min(potongan, harga)

    # ---- Langkah yang wajib diisi subclass ------------------------------
    @abstractmethod
    def validasi_nilai(self, nilai: Decimal) -> None: ...

    @abstractmethod
    def hitung_potongan(self, harga: Decimal, nilai: Decimal) -> Decimal: ...

    @abstractmethod
    def jelaskan_potongan(self, harga: Decimal, nilai: Decimal, potongan: Decimal) -> str: ...


class KalkulatorPersentase(KalkulatorDiskon):
    kode = "persen"
    label = "Persentase"
    satuan = "%"

    def validasi_nilai(self, nilai: Decimal) -> None:
        if nilai < 0 or nilai > 100:
            raise DiskonError("Diskon persentase harus antara 0 dan 100.")

    def hitung_potongan(self, harga: Decimal, nilai: Decimal) -> Decimal:
        return harga * nilai / 100

    def jelaskan_potongan(self, harga, nilai, potongan) -> str:
        return f"Potongan = {_rupiah(harga)} × {_angka(nilai)}% = {_rupiah(potongan)}."


class KalkulatorNominal(KalkulatorDiskon):
    kode = "nominal"
    label = "Nominal"
    satuan = "Rp"

    def validasi_nilai(self, nilai: Decimal) -> None:
        if nilai < 0:
            raise DiskonError("Diskon nominal tidak boleh negatif.")

    def hitung_potongan(self, harga: Decimal, nilai: Decimal) -> Decimal:
        return nilai

    def jelaskan_potongan(self, harga, nilai, potongan) -> str:
        return f"Potongan = {_rupiah(potongan)} (langsung dari harga)."
