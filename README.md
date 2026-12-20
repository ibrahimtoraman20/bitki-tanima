# Fotoğraftan bitki tanıma

Görüntü İşleme final projesi. Tek bir yaprağı veya ağacı fotoğraflayın. Uygulama en yakın üç türü sıralar ve uygun yapraklarda şekli ölçer. Fotoğraf yerel bilgisayarda işlenir.

## Çalıştırma

Windows ve Python 3.11 ile Baslat.cmd dosyasını açın. İlk kurulum için internet gerekir. Sonraki açılışlarda çevrimdışı çalışır. VS Code içinde ilk kurulum sonrası F5 kullanabilirsiniz. Terminalde Ctrl+C uygulamayı durdurur.

~~~powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe main.py
~~~

Fotoğraf seç ile JPG, PNG veya WebP açın. Örneği dene düğmesi yapay bir yaprak üzerinde yalnızca şekil ölçer.

## Modelin sınırları

Model ak dut, at kestanesi, ceviz, dağ akçaağacı, huş, kestane, kiraz, nar, saplı meşe ve zeytin arasında seçim yapar. Skorlar bu listeye göredir. Bilinmeyen bir tür yüksek skor alabilir.

| Test grubu | Doğru / toplam | Tür doğruluğu |
|---|---:|---:|
| Yaprak | 231 / 272 | %84,9 |
| Bütün ağaç | 20 / 42 | %47,6 |
| Birlikte | 251 / 314 | %79,9 |

[PlantCLEF 2015](https://www.imageclef.org/lifeclef/2015/plant) fotoğrafları Tela Botanica ve Pl@ntNet katılımcılarından gelir. [Kaggle kopyasında](https://www.kaggle.com/datasets/datajameson/planclef) 91.758 JPEG bulunuyor. Tür adları klasörlerden alındı. Çekim grubunu openai/clip-vit-base-patch32 tahmin etti. Bu gruplar elle doğrulanmadı. Rapordaki görünüm skoru CLIP ile uyumu gösterir.

Birebir tekrarlar SHA-256 ile elendi. 1.472 eğitim, 314 doğrulama ve 314 test fotoğrafı kullanıldı. Aynı gözlemin farklı fotoğrafları iki kümeye düşmüş olabilir. Sonuçlar bu ayrımla sınırlıdır. Bütün ağaç test grubu küçüktür.

## Tekrar eğitim

Bitki_Egitimi.ipynb dosyasını Google Colab'da T4 ile çalıştırın. Defter yaklaşık 18 GB indirir. MobileNetV3 Small sabit özellikler çıkarır. Son doğrusal katman 20 tür ve görünüm birleşimini öğrenir. Doğrulama kaybının en düşük olduğu tur seçilir. İndirilen ZIP içindeki model klasörünü proje köküne koyun. XML etiketli özgün arşiv için veri_hazirla.py ayrıca kullanılabilir.

Testleri python -m unittest ile çalıştırın. İlk gün şekil ölçümü, ikinci gün eğitim altyapısı, üçüncü gün eğitim sonucu ve arayüz birleştirildi.

## Çekim ve analiz

Tek yaprağı beyaz kâğıda koyun. Gölgesiz ışıkta üstten çekin. Kenarlarda boşluk bırakın.
Yeşil arka plan, üst üste yapraklar veya sararmış yapraklar hatalı sonuç verebilir.

1. Tarayıcı en uzun kenarı en fazla 480 piksele indirir ve RGB verisini yerel Python uygulamasına gönderir.
2. Python renkleri HSV'ye dönüştürür. Tonu 55–165 derece, doygunluğu en az %22 ve parlaklığı en az %12 olan pikselleri seçer. Bu başlangıç eşikleri deneysel olarak ayarlanabilir.
3. 3×3 kare ile önce genişletme, sonra aşındırma yapılır. Bu kapatma işlemi küçük boşlukları doldurur.
4. Dört yönde bağlantılı en büyük bölge seçilir. Kenara değen veya çok küçük bölgeler reddedilir.
5. Beyaz maske ve turuncu sınır gösterilir. Alan payı seçili piksel sayısının görüntüye oranıdır. Uzama, konum kovaryansının büyük ve küçük özdeğerleri oranının kareköküdür. Dairesellik 4π × alan / çevre² ile bulunur. Çevre açık piksel kenarları sayılarak yaklaşık hesaplandığından açı ve çözünürlükten etkilenir.

## Dersle bağlantı

- Hafta 2–3 kapsamında renk uzayı dönüşümü ve yeniden boyutlandırma kullanıldı.
- Hafta 4–5 kapsamında işlenen morfolojik kapatma Python ile yazıldı. OpenCV karşılığı cv2.MORPH_CLOSE işlemidir.
- Hafta 10 kapsamındaki eşikleme, HSV kanallarına uygulandı.
