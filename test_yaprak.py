import unittest
from yaprak import analiz, kapatma, en_buyuk_bolge


def ornek(koordinat):
    return b"".join(bytes([52, 131, 42]) if koordinat(x, y) else bytes([255]*3)
                    for y in range(40) for x in range(40))


class TestYaprak(unittest.TestCase):
    def test_bosluk_kapanir(self):
        kare = {y*10+x for y in range(2, 8) for x in range(2, 8)}
        self.assertEqual(kapatma(kare - {44}, 10, 10), kare)

    def test_satir_sonlari_birlesmez(self):
        self.assertEqual(en_buyuk_bolge({9, 10, 11}, 10), {10, 11})

    def test_leke_elenir(self):
        sonuc = analiz(ornek(lambda x, y: (10 <= x < 20 and 10 <= y < 20)
                             or (x, y) == (2, 2)), 40, 40)
        self.assertEqual(sonuc["alan"], 100)
        self.assertEqual(len(sonuc["sinir"]), 36)
        self.assertEqual(sonuc["uzama"], 1)

    def test_dondurme(self):
        def elips(x, y):
            return (x-20)**2 + 4*(y-20)**2 <= 225
        a = analiz(ornek(elips), 40, 40)
        b = analiz(ornek(lambda x, y: elips(y, 39-x)), 40, 40)
        self.assertEqual(a["uzama"], b["uzama"])
        self.assertAlmostEqual(a["uzama"], 2, delta=0.1)

    def test_beyaz_zemin(self):
        with self.assertRaisesRegex(ValueError, "Yeterli"):
            analiz(ornek(lambda x, y: False), 40, 40)

    def test_kesik_yaprak(self):
        with self.assertRaisesRegex(ValueError, "kenara"):
            analiz(ornek(lambda x, y: x <= 15), 40, 40)

    def test_bozuk_veri(self):
        with self.assertRaises(ValueError):
            analiz(b"abc", 40, 40)
