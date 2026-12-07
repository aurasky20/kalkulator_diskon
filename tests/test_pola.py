import unittest

from patterns.calculators import DiskonError, KalkulatorNominal, KalkulatorPersentase
from patterns.factories import FactoryNominal, FactoryPersentase, dapatkan_factory


class TestFactoryMethod(unittest.TestCase):
    def test_factory_membuat_kalkulator_sesuai_jenis(self):
        self.assertIsInstance(dapatkan_factory("persen"), FactoryPersentase)
        self.assertIsInstance(dapatkan_factory("nominal"), FactoryNominal)
        self.assertIsInstance(FactoryPersentase().buat_kalkulator(), KalkulatorPersentase)
        self.assertIsInstance(FactoryNominal().buat_kalkulator(), KalkulatorNominal)

    def test_jenis_tidak_dikenal(self):
        for jenis in ("bogo", None, ["persen"]):
            with self.assertRaises(DiskonError):
                dapatkan_factory(jenis)


class TestTemplateMethod(unittest.TestCase):
    def test_persentase(self):
        h = dapatkan_factory("persen").hitung(200000, 25)
        self.assertEqual((h["potongan"], h["harga_akhir"], h["persen_hemat"]), (50000, 150000, 25))

    def test_nominal(self):
        self.assertEqual(dapatkan_factory("nominal").hitung(100000, 15000)["harga_akhir"], 85000)

    def test_potongan_dibatasi_harga(self):
        self.assertEqual(dapatkan_factory("nominal").hitung(10000, 50000)["harga_akhir"], 0)

    def test_validasi(self):
        for jenis, harga, nilai in [("persen", 1000, 101), ("persen", 1000, -1),
                                    ("nominal", 1000, -5), ("persen", 0, 10)]:
            with self.assertRaises(DiskonError):
                dapatkan_factory(jenis).hitung(harga, nilai)


if __name__ == "__main__":
    unittest.main()
