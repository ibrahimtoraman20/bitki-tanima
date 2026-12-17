"""Eğitilmiş sınıflandırıcı ile tek fotoğrafı çevrimdışı incele."""
from pathlib import Path


def tahmin(resim, dosya=Path("model/bitki.pt")):
    if not dosya.is_file():
        raise FileNotFoundError("Önce eğitim çıktısını model/bitki.pt konumuna koyun.")
    import torch
    from torch import nn
    from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights
    from PIL import Image, ImageOps
    veri = torch.load(dosya, map_location="cpu", weights_only=True)
    n = len(veri["turler"])
    ag = mobilenet_v3_small(weights=None)
    boyut = ag.classifier[0].in_features
    ag.classifier = nn.Identity()
    model = nn.Sequential(ag, nn.Linear(boyut, n*2))
    model.load_state_dict(veri["durum"])
    model.eval()
    with Image.open(resim) as im:
        x = MobileNet_V3_Small_Weights.DEFAULT.transforms()(ImageOps.exif_transpose(im).convert("RGB"))
    with torch.no_grad():
        p = model(x.unsqueeze(0)).softmax(1).reshape(n,2)
    skor = p.sum(1)
    return {"gorunum":["Yaprak","Ağaç"][int(p.sum(0).argmax())],
            "adaylar":[{"tur":veri["turler"][i],"ad":veri["isimler"][i],"skor":float(skor[i])}
                       for i in skor.argsort(descending=True)[:3].tolist()]}


if __name__ == "__main__":
    import sys
    if len(sys.argv)!=2:
        raise SystemExit('Kullanım: python tahmin.py "fotograf.jpg"')
    sonuc = tahmin(sys.argv[1])
    print(sonuc["gorunum"])
    for aday in sonuc["adaylar"]:
        print(aday["ad"], aday["tur"], f'{aday["skor"]:.1%}')
    print("Skorlar sadece eğitimde yer alan türler arasında karşılaştırma yapar.")
