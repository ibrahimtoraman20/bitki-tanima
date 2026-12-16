"""Tek yapraklı, açık zeminli fotoğraflar için görüntü işleme."""
from colorsys import rgb_to_hsv
from math import sqrt, pi


def yesil_mi(r, g, b):
    # HSV renk tonunu aydınlık bilgisinden ayırır.
    h, s, v = rgb_to_hsv(r / 255, g / 255, b / 255)
    return 55 <= 360 * h <= 165 and s >= 0.22 and v >= 0.12


def kapatma(maske, w, h):
    """Hafta 5: 3x3 kare ile genişletme ve ardından aşındırma."""
    # Satır taşmasını önlemek için her iki yana boş bir sütun ekle.
    adim = w + 2
    indisler = [(i // w + 1)*adim + i % w + 1 for i in maske]
    komsular = [dy*adim + dx for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
    genis = bytearray(adim * (h + 2))
    for i in indisler:
        for d in komsular:
            genis[i+d] = 1
    sonuc = set(maske)
    for y in range(h):
        for x in range(w):
            i = (y+1)*adim + x+1
            if genis[i] and y*w+x not in maske and all(genis[i+d] for d in komsular):
                sonuc.add(y*w+x)
    return sonuc


def en_buyuk_bolge(maske, w):
    """Dört yönde komşu pikselleri grupla. Küçük lekeleri dışarıda bırak."""
    kalan = set(maske)
    buyuk = set()
    while kalan:
        ilk = kalan.pop()
        grup = {ilk}
        yigin = [ilk]
        while yigin:
            i = yigin.pop()
            x = i % w
            for j in (i-w, i+w, i-1 if x else -1, i+1 if x < w-1 else -1):
                if j in kalan:
                    kalan.remove(j)
                    grup.add(j)
                    yigin.append(j)
        if len(grup) > len(buyuk):
            buyuk = grup
    return buyuk


def analiz(rgb, w, h):
    if min(w, h) < 1 or max(w, h) > 480 or len(rgb) != 3*w*h:
        raise ValueError("Görüntü boyutu veya piksel sayısı geçersiz.")
    maske = {i for i in range(w*h) if yesil_mi(*rgb[3*i:3*i+3])}
    bolge = en_buyuk_bolge(kapatma(maske, w, h), w)
    alan = len(bolge)
    if alan < max(25, w*h*0.01):
        raise ValueError("Yeterli yeşil alan bulunamadı. Yaprağa yaklaşın.")
    if any(i % w in (0, w-1) or i // w in (0, h-1) for i in bolge):
        raise ValueError("Yeşil bölge kenara değiyor. Yaprağın etrafında boşluk bırakın.")

    # Merkezden sapmalarla ana eksenleri bul. Telefonun dönüşü oranı değiştirmez.
    mx = sum(i % w for i in bolge) / alan
    my = sum(i // w for i in bolge) / alan
    xx = yy = xy = 0
    cevre = 0
    sinir = []
    for i in bolge:
        x, y = i % w - mx, i // w - my
        xx += x*x
        yy += y*y
        xy += x*y
        acik = sum(j not in bolge for j in (i-1, i+1, i-w, i+w))
        if acik:
            sinir.append(i)
            cevre += acik
    fark = sqrt((xx-yy)**2 + 4*xy**2)
    if xx + yy <= fark:
        raise ValueError("Bölge çok ince. Başka bir fotoğraf deneyin.")
    oran = sqrt((xx+yy+fark) / (xx+yy-fark))
    return {
        "maske": list(bolge), "sinir": sinir,
        "alan": alan, "pay": round(100*alan/(w*h), 1),
        "uzama": round(oran, 2), "dairesellik": round(4*pi*alan/cevre**2, 3),
    }
