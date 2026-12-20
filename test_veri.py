import csv
import io
import tarfile
import tempfile
import unittest
from pathlib import Path

from egit import kayit_oku
from veri_hazirla import ayir, hazirla, oku, GORUNUM, BOLUMLER


def xml(dosya, tur, tip, i):
    return (f"<Image><FileName>{dosya}</FileName><ObservationId>{i}</ObservationId>"
            f"<Content>{tip}</Content><Species>{tur} L.</Species></Image>").encode()


class TestVeri(unittest.TestCase):
    def test_media_id(self):
        veri = b"<Image><ObservationId>23</ObservationId><MediaId>78</MediaId><Species>Olea europaea L.</Species><Content>Leaf</Content></Image>"
        self.assertEqual(oku(veri), ("78.jpg", "Olea europaea", "yaprak", "23"))
        self.assertEqual(oku(veri.replace(b"<MediaId>78</MediaId>", b""), "train/78.xml")[0], "78.jpg")

    def test_tur_ve_tip(self):
        self.assertEqual(oku(xml("a.jpg", "Olea europaea", "Entire", 42)),
                         ("a.jpg", "Olea europaea", "agac", "42"))
        self.assertIsNone(oku(xml("b.jpg", "Olea europaea", "Flower", 23)))
        self.assertIsNone(oku(xml("c.jpg", "Rosa canina", "Leaf", 45)))

    def test_yetersiz_ornek(self):
        with self.assertRaises(ValueError):
            ayir([("a.jpg","Ficus carica","yaprak","23")])

    def test_arsiv(self):
        # Bu test yalnızca veri akışını sınar. JPEG yerine benzersiz baytlar kullanır.
        with tempfile.TemporaryDirectory() as tmp:
            dizin = Path(tmp)
            arsiv = dizin/"ornek.tar.gz"
            def ekle(ad, veri):
                bilgi = tarfile.TarInfo("train/"+ad)
                bilgi.size = len(veri)
                tar.addfile(bilgi, io.BytesIO(veri))
            with tarfile.open(arsiv, "w:gz") as tar:
                for tur in ("Ficus carica","Olea europaea"):
                    for i in range(21):
                        for tip in ("Leaf","Entire"):
                            ad = tur+str(i)+tip
                            etiket = xml(ad+".jpg",tur,tip,i)
                            if tip == "Entire":
                                etiket = etiket.replace(f"<FileName>{ad}.jpg</FileName>".encode(),
                                                        f"<MediaId>{ad}</MediaId>".encode())
                            ekle(ad+".xml", etiket)
                            ekle(ad+".JPEG", (tur+str(i%20)+tip).encode())
            hazirla(arsiv,dizin)
            turler, satirlar = kayit_oku(dizin)
            self.assertEqual(len(satirlar),80)
            for tur in turler:
                for tip in GORUNUM:
                    self.assertEqual({r["bolum"] for r in satirlar
                                      if r["tur"]==tur and r["tip"]==tip}, set(BOLUMLER))
            self.assertEqual(len({(r["tur"],r["gozlem"],r["bolum"]) for r in satirlar}),40)
            satirlar[0]["bolum"]="test"
            with (dizin/"liste.csv").open("w",newline="",encoding="utf8") as f:
                yaz = csv.DictWriter(f, fieldnames=list(satirlar[0]))
                yaz.writeheader()
                yaz.writerows(satirlar)
            with self.assertRaisesRegex(ValueError,"gözlem"):
                kayit_oku(dizin)
