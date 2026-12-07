"""Factory Method Pattern.

`FactoryDiskon` adalah creator: `buat_kalkulator()` adalah factory method yang
diimplementasikan oleh tiap subclass untuk membuat kalkulator yang sesuai.
Kode pemanggil (Flask) tidak pernah membuat kalkulator secara langsung.
"""
from abc import ABC, abstractmethod

from .calculators import (
    DiskonError,
    HasilDiskon,
    KalkulatorDiskon,
    KalkulatorNominal,
    KalkulatorPersentase,
)


class FactoryDiskon(ABC):
    @abstractmethod
    def buat_kalkulator(self) -> KalkulatorDiskon:
        """Factory method."""

    def hitung(self, harga, nilai) -> HasilDiskon:
        return self.buat_kalkulator().hitung(harga, nilai)


class FactoryPersentase(FactoryDiskon):
    def buat_kalkulator(self) -> KalkulatorDiskon:
        return KalkulatorPersentase()


class FactoryNominal(FactoryDiskon):
    def buat_kalkulator(self) -> KalkulatorDiskon:
        return KalkulatorNominal()


_FACTORY = {
    KalkulatorPersentase.kode: FactoryPersentase,
    KalkulatorNominal.kode: FactoryNominal,
}
_KALKULATOR = (KalkulatorPersentase, KalkulatorNominal)


def dapatkan_factory(jenis: str) -> FactoryDiskon:
    try:
        return _FACTORY[jenis]()
    except (KeyError, TypeError):
        raise DiskonError("Jenis diskon tidak dikenal.") from None


def daftar_jenis() -> list:
    return [{"kode": k.kode, "label": k.label, "satuan": k.satuan} for k in _KALKULATOR]
