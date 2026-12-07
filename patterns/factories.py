"""FACTORY METHOD: subclass menentukan kalkulator mana yang dibuat."""
from abc import ABC, abstractmethod

from .calculators import DiskonError, KalkulatorNominal, KalkulatorPersentase


class FactoryDiskon(ABC):
    @abstractmethod
    def buat_kalkulator(self):                 # <- factory method
        ...

    def hitung(self, harga, nilai):
        return self.buat_kalkulator().hitung(harga, nilai)


class FactoryPersentase(FactoryDiskon):
    def buat_kalkulator(self):
        return KalkulatorPersentase()


class FactoryNominal(FactoryDiskon):
    def buat_kalkulator(self):
        return KalkulatorNominal()


FACTORY = {"persen": FactoryPersentase, "nominal": FactoryNominal}


def dapatkan_factory(jenis):
    if not isinstance(jenis, str) or jenis not in FACTORY:
        raise DiskonError("Jenis diskon tidak dikenal.")
    return FACTORY[jenis]()
