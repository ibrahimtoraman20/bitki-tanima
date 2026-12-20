import json
import unittest
from unittest.mock import patch
from pathlib import Path
from main import MODEL, incele


class TestUygulama(unittest.TestCase):
    def test_eksik_rgb(self):
        with self.assertRaises(ValueError):
            incele(b'', 40, 40)

    def test_ornek_tahmin_yapmaz(self):
        sonuc = incele(bytes([255])*4800, 40, 40, ornek=True)
        self.assertNotIn("tahmin", sonuc)
        self.assertIn("bilgi", sonuc)

    def test_model_yokken(self):
        with patch("main.MODEL", Path("eksik.pt")):
            self.assertIn("bitki.pt", incele(bytes(4800), 40, 40)["bilgi"])

    def test_rapor(self):
        r = json.loads(MODEL.with_name("rapor.json").read_text(encoding="utf8"))
        m = r["matris_satir_gercek_sutun_tahmin"]
        self.assertEqual(len(m), len(r["turler"]))
        self.assertEqual(sum(map(sum,m)), r["bolumler"]["test"])
        self.assertAlmostEqual(sum(row[i] for i,row in enumerate(m))/sum(map(sum,m)),
                               r["tur_dogrulugu"], places=6)

    def test_model_ve_maske_bagimsiz(self):
        try:
            import torch, torchvision, PIL
        except ImportError:
            self.skipTest("Önce requirements.txt kurulmalı.")
        # Tam yeşil görüntüde şekil ölçülemez. Model yine de çağrılır.
        sonuc = incele(bytes([40,150,60])*1600, 40, 40)
        self.assertIn("sekil_hatasi", sonuc)
        adaylar = sonuc["tahmin"]["adaylar"]
        self.assertEqual(len(adaylar),3)
        self.assertTrue(0 <= adaylar[2]["skor"] <= adaylar[1]["skor"] <= adaylar[0]["skor"] <= 1)
