"""PlantCLEF 2015 arşivinden gözlem bazında ayrılmış ağaç veri seti."""
import csv
import hashlib
import random
import shutil
import tarfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

URL = ("https://lab.plantnet.org/LifeCLEF/PlantCLEF2015/TrainingPackage/"
       "PlantCLEF2015TrainingData.tar.gz")
TURLER = {
    "Olea europaea": "Zeytin", "Juglans regia": "Ceviz", "Ficus carica": "İncir",
    "Pinus pinea": "Fıstık çamı", "Malus domestica": "Elma", "Prunus avium": "Kiraz",
    "Citrus limon": "Limon", "Punica granatum": "Nar", "Morus alba": "Ak dut",
    "Quercus robur": "Saplı meşe", "Acer pseudoplatanus": "Dağ akçaağacı",
    "Aesculus hippocastanum": "At kestanesi", "Castanea sativa": "Kestane",
    "Betula pendula": "Huş", "Fagus sylvatica": "Kayın", "Pinus sylvestris": "Sarıçam",
    "Quercus ilex": "Pırnal meşesi", "Ginkgo biloba": "Mabet ağacı",
    "Platanus orientalis": "Doğu çınarı", "Tilia cordata": "Küçük yapraklı ıhlamur",
    "Acer campestre": "Ova akçaağacı", "Cercis siliquastrum": "Erguvan",
    "Robinia pseudoacacia": "Yalancı akasya", "Populus alba": "Ak kavak",
    "Fraxinus excelsior": "Dişbudak", "Pinus pinaster": "Sahil çamı",
    "Salix alba": "Ak söğüt", "Alnus glutinosa": "Kızılağaç",
    "Abies alba": "Ak göknar", "Picea abies": "Avrupa ladini",
}
GORUNUM = ("yaprak", "agac")
BOLUMLER = ("egitim", "dogrulama", "test")


def oku(xml, xml_adi=""):
    alan = {e.tag.split("}")[-1].lower(): (e.text or "").strip()
            for e in ET.fromstring(xml).iter()}
    tur = " ".join(alan.get("species", "").split()[:2])
    tip = alan.get("content") or alan.get("viewcontent", "")
    tip = {"leaf": "yaprak", "entire": "agac"}.get(tip.lower())
    gozlem = alan.get("observationid", "")
    # PlantCLEF 2015 kayıtları FileName yerine MediaId içerebilir.
    dosya = Path(alan.get("filename", "")).name
    if not dosya:
        kimlik = alan.get("mediaid") or Path(xml_adi).stem
        if kimlik:
            dosya = kimlik + ".jpg"
    if tur in TURLER and tip and gozlem and dosya:
        return dosya, tur, tip, gozlem


def ayir(kayitlar, alt_sinir=10):
    # Her tür için bir gözlemin tüm fotoğrafları aynı bölümde kalır.
    gruplar = defaultdict(lambda: defaultdict(list))
    for dosya, tur, tip, gozlem in sorted(kayitlar):
        gruplar[tur][gozlem].append((dosya, tur, tip, gozlem))
    sonuc = []
    for tur in TURLER:
        gruplar_tur = gruplar[tur]
        ids = sorted(gruplar_tur)
        tipler = {i: {r[2] for r in gruplar_tur[i]} for i in ids}
        sayi = [sum(t in tipler[i] for i in ids) for t in GORUNUM]
        if min(sayi) < alt_sinir:
            continue
        # İki görünümün de yaklaşık %70 / %15 / %15 dağılmasını hedefle.
        rng = random.Random(42)
        n = max(1, round(len(ids)*0.15))
        en_iyi, hata = None, float("inf")
        for _ in range(150):
            rng.shuffle(ids)
            bol = [ids[2*n:], ids[:n], ids[n:2*n]]
            adet = [[sum(t in tipler[i] for i in b) for t in GORUNUM] for b in bol]
            if min(map(min, adet)) < 1:
                continue
            fark = sum(abs(a[j]/sayi[j]-oran) for a, oran in zip(adet, (.7,.15,.15))
                       for j in range(2))
            if fark < hata:
                en_iyi, hata = bol, fark
        if en_iyi:
            print(tur, "yaprak / ağaç gözlem sayıları", sayi)
            sonuc.extend((*r, ad) for ad, b in zip(BOLUMLER, en_iyi)
                         for i in b for r in gruplar_tur[i])
        if len({r[1] for r in sonuc}) == 10:
            break
    if len({r[1] for r in sonuc}) < 2:
        raise ValueError("İki görünüm için yeterli gözlemi olan en az iki tür gerekli.")
    return sonuc


def hazirla(arsiv, hedef=Path("veri")):
    hedef.mkdir(exist_ok=True, parents=True)
    # Arşivdeki yolları diske açmadan yalnızca gerekli JPEG dosyalarını kopyala.
    secilen = {}
    with tarfile.open(arsiv, "r|*") as tar:
        for f in tar:
            if f.isfile() and f.name.lower().endswith(".xml") and f.size < 1_000_000:
                r = oku(tar.extractfile(f).read(), f.name)
                if r:
                    secilen[Path(r[0]).stem.casefold()] = r
                    secilen[Path(f.name).stem.casefold()] = r
    print(len(secilen), "aday fotoğraf")
    if not secilen:
        raise ValueError("Arşivde uygun XML etiketi bulunamadı.")
    kayitlar, gorulen = [], set()
    with tarfile.open(arsiv, "r|*") as tar:
        for f in tar:
            if Path(f.name).suffix.lower() not in {".jpg", ".jpeg", ".png"}:
                continue
            ad = Path(f.name).stem.casefold()
            if not f.isfile() or ad not in secilen or f.size > 30_000_000:
                continue
            veri = tar.extractfile(f).read()
            kod = hashlib.sha256(veri).hexdigest()
            if kod in gorulen:
                continue
            gorulen.add(kod)
            (hedef / (kod+".jpg")).write_bytes(veri)
            kayitlar.append((kod+".jpg", *secilen[ad][1:]))
    sonuc = ayir(kayitlar)
    with (hedef/"liste.csv").open("w", encoding="utf8", newline="") as out:
        w = csv.writer(out)
        w.writerow(["dosya", "tur", "tip", "gozlem", "bolum"])
        w.writerows(sonuc)
    print(len(sonuc), "fotoğraf hazır.")


if __name__ == "__main__":
    import argparse
    import subprocess
    parser = argparse.ArgumentParser()
    parser.add_argument("--arsiv", type=Path, default=Path("veri/PlantCLEF2015.tar.gz"))
    parser.add_argument("--indir", action="store_true")
    args = parser.parse_args()
    if args.indir and not args.arsiv.exists():
        args.arsiv.parent.mkdir(exist_ok=True, parents=True)
        if shutil.disk_usage(args.arsiv.parent).free < 25 * 1024**3:
            raise SystemExit("En az 25 GB boş alan gerekli.")
        gecici = args.arsiv.with_suffix(".part")
        subprocess.run(["curl", "-fL", "--retry", "4", "-C", "-", "-o", str(gecici), URL],
                       check=True)
        gecici.replace(args.arsiv)
    hazirla(args.arsiv)
