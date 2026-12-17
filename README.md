# Fotoğraftan bitki tanıma

Görüntü İşleme final projesi · 2. gün

İlk sürüm tek yeşil yaprağı açık zeminden ayırır ve şekil özelliklerini hesaplar.
Tür tahmini için aşağıdaki ikinci gün eğitim adımlarını tamamlayın. Yeşil bir nesnenin gerçekten yaprak olduğunu henüz doğrulamaz.

## İlk günün yaprak analizi ekranını çalıştırma

Python 3.10 veya üzeri ve güncel bir tarayıcı yeterli. Ek paket gerekmez.
VS Code ile bitki-tanima klasörünü açın. Python ve Python Debugger eklentileri kuruluysa Python yorumlayıcınızı seçip F5 tuşuna basın. Hata ayıklamayı Shift+F5 ile durdurabilirsiniz.
Alternatif olarak proje klasöründe terminalden çalıştırın.

~~~powershell
python main.py
~~~

Tarayıcı açılmazsa terminalde yazan yerel adresi açın. Durdurmak için Ctrl+C kullanın.
İlk açılıştaki yapay örnek yalnızca işlemleri gösterir. Fotoğraf seç düğmesiyle kendi
JPG, PNG veya WebP dosyanızı deneyin. Fotoğraf sunucuda saklanmaz.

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

## Kontrol

~~~powershell
python -m unittest -v
~~~

Testler küçük boşluk, gürültü, komşuluk, 90 derece döndürme, boş zemin, kesik yaprak ve bozuk veri durumlarını kapsar.
Hafta 5 klasöründeki my_binary_img.png dosyasıyla yeşil alan bulunamadığı uyarısını kontrol edebilirsiniz.

## Üç günlük plan

1. Fotoğraf seçimi, maskeleme, sınır bulma ve ölçüm.
2. Etiketli gerçek fotoğraflardan seçili türler için sınıflandırıcı eğitimi. Aynı yaprağın farklı çekimlerini aynı grupta tutarak eğitim ve test kümelerini ayırma.
3. Tür sonucunu arayüzde gösterme, belirsiz örnekleri ele alma ve ayrı test kümesindeki sonuçları raporlama.

## 2. gün • Ağaç ve yaprak fotoğraflarından tür tahmini

İlk günün yaprak ölçüm ekranı çalışmaya devam eder. İkinci aşama eğitim ve komut satırından
tahmin içindir. Depoda eğitilmiş ağırlık bulunmaz. Arayüz bağlantısı üçüncü aşamadadır.

### Colab ile eğitim

1. [Google Colab](https://colab.research.google.com/) içinde Dosya → Not defteri yükle ile
   [Bitki_Egitimi.ipynb](Bitki_Egitimi.ipynb) dosyasını açın.
2. Çalışma zamanı → Tümünü çalıştır seçeneğini kullanın. GPU isteğe bağlıdır.
   Colab ortamında en az 25 GB boş alan gerekir. Yaklaşık 16 GB veri indirilir.
3. Son hücrenin indirdiği bitki-modeli.zip arşivini proje klasörüne çıkarın.
   Model ve rapor sırasıyla model/bitki.pt ve model/rapor.json konumunda olmalıdır.

### Bilgisayarda çalıştırma

Python 3.11 önerilir. Colab çıktınız varsa ilk ve son komut yeterlidir.

~~~powershell
python -m pip install -r requirements.txt
python veri_hazirla.py --indir
python egit.py
python tahmin.py "fotograf.jpg"
~~~

Arşiv hazırsa indirme yerine python veri_hazirla.py --arsiv "dosya.tar.gz" kullanın.
Eğitimde önceden eğitilmiş ağırlıklar indirilir. Tahmin sırasında internet gerekmez.
Yalnızca kendi ürettiğiniz veya güvendiğiniz model dosyalarını kullanın.

### Deney düzeni

- Kaynak olarak [LifeCLEF 2015 Plant](https://www.imageclef.org/lifeclef/2015/plant)
  eğitim paketi kullanılır. Görseller Pl@ntNet ve Tela Botanica katılımcılarına aittir.
  [Arşiv](https://lab.plantnet.org/LifeCLEF/PlantCLEF2015/TrainingPackage/) ve görseller Git'e eklenmez.
- Leaf ve Entire etiketleri sırasıyla yaprak ve bütün ağaç görünümü için kullanılır.
  TURLER listesindeki sıraya göre her görünümde en az 10 gözlemi bulunan en fazla 10 tür alınır.
  Hangi türlerin seçildiğini eğitim sonundaki rapor gösterir.
- Dosya içeriği aynıysa sadece bir kopya saklanır. Tür ve gözlem numarası birlikte gruplanır.
  Eğitim, doğrulama ve test hedefi yaklaşık %70, %15 ve %15'tir.
  Aynı bitki farklı gözlem kodlarıyla kaydedilmişse bu yöntem bunu saptayamaz.
- ImageNet ağırlıklı MobileNetV3 Small sabit tutulur. Doğrusal katman tür ve görünüm
  çiftlerini öğrenir. Sadece eğitimde yatay yansıtma uygulanır. En düşük doğrulama
  kaybı olan tur seçilir. Testte tür ve görünüm doğrulukları, her görünüm için ayrı
  tür doğruluğu ve karışıklık matrisi hesaplanır. Küçük test grupları yanıltıcı olabilir.
- Sonuçlar yalnızca modelin bildiği türler arasındaki göreli skorlardır.
  Listede olmayan bir bitki veya ilgisiz bir nesne de yüksek skor alabilir.
  Bu aşamada bilinmeyen tür reddi yoktur.

Veri akışı ve yaprak testleri için python -m unittest -v çalıştırın.
Yapay arşiv testi sınıflandırma başarısını ölçmez.
