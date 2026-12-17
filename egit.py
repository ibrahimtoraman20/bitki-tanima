"""MobileNetV3 özellikleri üzerinde tür ve görünüm sınıflandırması."""
import csv
import json
from pathlib import Path

from veri_hazirla import TURLER, GORUNUM, BOLUMLER


def kayit_oku(klasor):
    with (klasor/"liste.csv").open(encoding="utf8") as f:
        satirlar = list(csv.DictReader(f))
    turler = sorted({r["tur"] for r in satirlar})
    if len(turler) < 2 or not set(turler) <= TURLER.keys():
        raise ValueError("Tür listesi geçersiz.")
    bolumler, dosyalar = {}, set()
    for r in satirlar:
        key = (r["tur"], r["gozlem"])
        if bolumler.setdefault(key, r["bolum"]) != r["bolum"]:
            raise ValueError("Aynı gözlem birden fazla bölümde.")
        if r["dosya"] in dosyalar or not (klasor/r["dosya"]).is_file():
            raise ValueError("Eksik veya tekrarlanan dosya.")
        dosyalar.add(r["dosya"])
    bulunan = {(r["tur"], r["tip"], r["bolum"]) for r in satirlar}
    if bulunan != {(s,t,b) for s in turler for t in GORUNUM for b in BOLUMLER}:
        raise ValueError("Her tür ve görünüm için üç bölüm de bulunmalı.")
    return turler, satirlar


def egit(klasor=Path("veri"), cikti=Path("model")):
    import torch
    from torch import nn
    from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights
    from PIL import Image, ImageOps
    torch.manual_seed(42)
    cihaz = "cuda" if torch.cuda.is_available() else "cpu"
    turler, satirlar = kayit_oku(klasor)
    agirlik = MobileNet_V3_Small_Weights.DEFAULT
    donusum = agirlik.transforms()
    ag = mobilenet_v3_small(weights=agirlik)
    boyut = ag.classifier[0].in_features
    ag.classifier = nn.Identity()
    ag.eval().to(cihaz)
    # Her tür için iki sınıf var. Örneğin zeytin yaprağı ve zeytin ağacı.
    n = len(turler)
    ozellik, etiket, bolum = [], [], []
    for bas in range(0, len(satirlar), 32):
        paket = []
        for r in satirlar[bas:bas+32]:
            with Image.open(klasor/r["dosya"]) as im:
                resim = ImageOps.exif_transpose(im).convert("RGB")
                goruntuler = [resim]
                if r["bolum"] == "egitim":
                    goruntuler.append(ImageOps.mirror(resim))
                for g in goruntuler:
                    paket.append(donusum(g))
                    etiket.append(2*turler.index(r["tur"])+GORUNUM.index(r["tip"]))
                    bolum.append(r["bolum"])
        with torch.no_grad():
            ozellik.append(ag(torch.stack(paket).to(cihaz)).cpu())
    x, y = torch.cat(ozellik), torch.tensor(etiket)
    maskeler = [torch.tensor([b == v for b in bolum]) for v in BOLUMLER]
    tr, val, test = maskeler
    katman = nn.Linear(boyut, 2*n)
    optimizer = torch.optim.AdamW(katman.parameters(), lr=0.003)
    kayip = nn.CrossEntropyLoss(weight=1/torch.bincount(y[tr]).float())
    en_iyi, durum = float("inf"), None
    for epoch in range(60):
        katman.train()
        for idx in torch.where(tr)[0][torch.randperm(int(tr.sum()))].split(64):
            optimizer.zero_grad()
            loss = kayip(katman(x[idx]), y[idx])
            loss.backward()
            optimizer.step()
        katman.eval()
        with torch.no_grad():
            deger = kayip(katman(x[val]), y[val]).item()
        if deger < en_iyi:
            en_iyi = deger
            durum = {k:v.clone() for k,v in katman.state_dict().items()}
            secilen = epoch+1
    katman.load_state_dict(durum)
    # Test kümesi seçim bittikten sonra yalnızca değerlendirmede kullanılır.
    with torch.no_grad():
        p = katman(x[test]).softmax(1).reshape(-1,n,2)
    gercek = y[test] // 2
    tip = y[test] % 2
    tahmin = p.sum(2).argmax(1)
    matris = torch.bincount(gercek*n+tahmin, minlength=n*n).reshape(n,n)
    rapor = {"turler":turler, "epoch":secilen, "dogrulama_kaybi":en_iyi,
             "bolumler":{b:sum(r["bolum"]==b for r in satirlar) for b in BOLUMLER},
             "matris_satir_gercek_sutun_tahmin":matris.tolist(),
             "tur_dogrulugu":(tahmin==gercek).float().mean().item(),
             "gorunum_dogrulugu":(p.sum(1).argmax(1)==tip).float().mean().item()}
    for i,ad in enumerate(GORUNUM):
        rapor[ad] = {"adet":int((tip==i).sum()),
                     "tur_dogrulugu":(tahmin[tip==i]==gercek[tip==i]).float().mean().item()}
    # Çevrimdışı kullanım için ağırlıklar ve sınıf sırası birlikte saklanır.
    cikti.mkdir(exist_ok=True)
    model = nn.Sequential(ag.cpu(), katman).eval()
    torch.save({"turler":turler, "isimler":[TURLER[s] for s in turler],
                "durum":model.state_dict()}, cikti/"bitki.pt")
    (cikti/"rapor.json").write_text(json.dumps(rapor,ensure_ascii=False,indent=2),encoding="utf8")
    print(json.dumps(rapor,ensure_ascii=False,indent=2))


if __name__ == "__main__":
    egit()
