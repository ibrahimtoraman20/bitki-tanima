# Fotoğraftan bitki tanıma

Görüntü İşleme final projesi · 1. gün

İlk sürüm tek yeşil yaprağı açık zeminden ayırır ve şekil özelliklerini hesaplar.
Tür tahmini sonraki aşamada eklenecek. Yeşil bir nesnenin gerçekten yaprak olduğunu henüz doğrulamaz.

## Çalıştırma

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
