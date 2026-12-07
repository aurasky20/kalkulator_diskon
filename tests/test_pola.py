import unittest
from decimal import Decimal

from patterns import (
    DiskonError, FactoryNominal, FactoryPersentase, KalkulatorNominal,
    KalkulatorPersentase, dapatkan_factory,
)


class TestFactoryMethod(unittest.TestCase):
    def test_factory_membuat_kalkulator_sesuai_jenis(self):
        self.assertIsInstance(dapatkan_factory("persen"), FactoryPersentase)
        self.assertIsInstance(dapatkan_factory("nominal"), FactoryNominal)
        self.assertIsInstance(FactoryPersentase().buat_kalkulator(), KalkulatorPersentase)
        self.assertIsInstance(FactoryNominal().buat_kalkulator(), KalkulatorNominal)

    def test_jenis_tidak_dikenal(self):
        with self.assertRaises(DiskonError):
            dapatkan_factory("bogo")


class TestTemplateMethod(unittest.TestCase):
    def test_persentase(self):
        h = dapatkan_factory("persen").hitung("200000", "25")
        self.assertEqual(h.potongan, Decimal("50000.00"))
        self.assertEqual(h.harga_akhir, Decimal("150000.00"))
        self.assertEqual(h.persen_hemat, Decimal("25.00"))
        self.assertEqual(len(h.langkah), 3)

    def test_nominal(self):
        h = dapatkan_factory("nominal").hitung(100000, 15000)
        self.assertEqual(h.harga_akhir, Decimal("85000.00"))

    def test_nominal_dibatasi_harga(self):
        h = dapatkan_factory("nominal").hitung(10000, 50000)
        self.assertEqual(h.harga_akhir, Decimal("0.00"))
        self.assertEqual(len(h.langkah), 4)

    def test_validasi(self):
        for jenis, harga, nilai in [
            ("persen", 1000, 101), ("persen", 1000, -1), ("nominal", 1000, -5),
            ("persen", 0, 10), ("persen", "abc", 10), ("persen", 1000, ""),
            ("persen", "NaN", 10), ("persen", True, 10),
        ]:
            with self.subTest(jenis=jenis, harga=harga, nilai=nilai):
                with self.assertRaises(DiskonError):
                    dapatkan_factory(jenis).hitung(harga, nilai)


if __name__ == "__main__":
    unittest.main()
