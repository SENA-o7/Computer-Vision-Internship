# OpenCV Training

OpenCV Bootcamp videolarını izlerken yazdığım notebook'lar ve scriptler. Her dosyada kodun yanına ne yaptığımı Türkçe not aldım.

## Nasıl çalıştırılır

- Gerekenler: Python, `opencv-contrib-python`, `numpy`, `matplotlib`, `jupyter`, `imageio-ffmpeg`
- `.ipynb` dosyalarını Jupyter Notebook ile açıp hücreleri sırayla çalıştırıyorum. Her notebook'un başındaki **Download Assets** hücresi o dersin resimlerini ve modellerini indiriyor.
- `.py` dosyaları kamerayı açıyor, terminalden çalıştırılıyor: `python 05_accessing_the_camera.py` (ESC ile kapanıyor).

## Neler öğrendim

### 01 - Getting Started with Images
- Bir resim aslında sayılardan oluşan bir **numpy matrisi**. Gri resim 2 boyutlu `(yükseklik, genişlik)`, renkli resim 3 boyutlu `(yükseklik, genişlik, kanal)`.
- `cv2.imread()` ile resim okumayı öğrendim. `0` gri, `1` renkli, `-1` alfa kanalıyla birlikte okuyor. Dosya bulunamazsa hata vermiyor, `None` döndürüyor.
- Pikseller genelde `uint8`, yani 0 (siyah) ile 255 (beyaz) arası.
- **OpenCV renkleri BGR sırasıyla tutuyor**, matplotlib ise RGB bekliyor. Bu yüzden göstermeden önce `cv2.cvtColor(img, cv2.COLOR_BGR2RGB)` ya da `img[:, :, ::-1]` ile çeviriyorum, yoksa renkler yanlış çıkıyor.
- Gri resmi `plt.imshow()` ile gösterirken `cmap="gray"` demezsem renkli gösteriyor.
- `cv2.split()` ile kanalları ayırmayı, `cv2.merge()` ile birleştirmeyi öğrendim.
- HSV renk uzayını gördüm: H (renk tonu), S (doygunluk), V (parlaklık). H kanalını değiştirince resmin renkleri kayıyor.
- `cv2.imwrite()` ile resmi kaydediyorum; formatı dosya uzantısından anlıyor.
- `display_image.py`: Resmi `cv2.imshow()` ile ayrı pencerede göstermeyi gördüm. `cv2.waitKey(8000)` 8 saniye, `cv2.waitKey(0)` bir tuşa basılana kadar bekliyor. `while` döngüsüyle `q` tuşuna basılana kadar da açık tutabiliyorum.

### 02 - Basic Image Manipulations
- Piksele `img[satır, sütun]` ile ulaşıyorum (indeks 0'dan başlıyor) ve değerini değiştirebiliyorum. Orijinal bozulmasın diye önce `.copy()` alıyorum.
- **Kırpma (crop)** sadece dilimleme: `img[200:400, 300:600]`.
- **Yeniden boyutlandırma:** `cv2.resize()` ya `fx`, `fy` katsayısıyla ya da tam boyut (`dsize`) vererek. OpenCV boyutu **(genişlik, yükseklik)** sırasıyla istiyor, `shape` ise (yükseklik, genişlik) veriyor. En-boy oranını korumak için yüksekliği aynı oranla hesaplıyorum.
- **Çevirme:** `cv2.flip()` ile `1` yatay, `0` dikey, `-1` ikisi birden.

### 03 - Annotating Images
- Resmin üzerine çizim yapmayı öğrendim: `cv2.line()`, `cv2.circle()`, `cv2.rectangle()`, `cv2.putText()`.
- Renkleri BGR verdiğimi unutmamalıyım: `(0, 0, 255)` kırmızı, `(0, 255, 255)` sarı.
- `thickness` negatif olursa daire ve dikdörtgenin içi dolu çiziliyor.
- `lineType=cv2.LINE_AA` kenarları yumuşak gösteriyor.

### 04 - Basic Image Enhancement
- **Toplama** parlaklığı, **çarpma** kontrastı değiştiriyor.
- 255'i geçen değerler `uint8`'de başa sarıyor (**overflow**) ve garip renkler çıkıyor. `np.clip(..., 0, 255)` ile değerleri sınırda tutuyorum.
- **Thresholding** ile gri resimden siyah-beyaz (binary) resim yapıyorum. `cv2.threshold()` tek bir eşik kullanıyor. `cv2.adaptiveThreshold()` her bölge için ayrı eşik hesaplıyor; ışığın eşit olmadığı resimlerde (nota kağıdı gibi) çok daha iyi sonuç veriyor.
- **Bitwise işlemler:** AND (kesişim), OR (birleşim), XOR (sadece birinde olan), NOT (tersi).
- **Maske** ile resmin sadece bir kısmını işleyebiliyorum. Bununla Coca-Cola logosunun yazısının içini başka bir resimle doldurdum.

### 05 - Accessing the Camera
- `cv2.VideoCapture(0)` ile kamerayı açıyorum. Kaynak olarak bir video dosyası da verebiliyorum.
- Döngüde `source.read()` ile kare kare okuyup `cv2.imshow()` ile gösteriyorum.
- `cv2.waitKey(1) != 27` ESC tuşuna basılıp basılmadığını kontrol ediyor.
- İş bitince `source.release()` ve `cv2.destroyWindow()` ile kamerayı bırakıp pencereyi kapatıyorum.

### 06 - Writing Video
- `cv2.VideoWriter(dosya, fourcc, fps, boyut)` ile video kaydediyorum.
- **fourcc** codec'in 4 harfli kodu: avi için `MJPG`, mp4 için `mp4v`.
- Kare boyutunu `cap.get(3)` (genişlik) ve `cap.get(4)` (yükseklik) ile alıyorum.
- Tarayıcıda oynatmak için videoyu **ffmpeg** ile H264'e çeviriyorum. Windows'ta `apt-get` olmadığı için ffmpeg'i `imageio-ffmpeg` paketinden aldım.

### 07 - Camera Filters
- Klavyeden basılan tuşa göre canlı kamerada filtre değiştiriyorum.
- `cv2.blur()` ile bulanıklaştırma, `cv2.Canny()` ile kenar bulma, `cv2.goodFeaturesToTrack()` ile köşe bulma.
- Yeni OpenCV'de `cv2.circle()` koordinatları tam sayı (`int`) istiyor, float verince hata veriyor.

### 08 - Image Alignment
- Eğri taranmış bir formu orijinal şablona hizaladım.
- **ORB** ile iki resimde değişmeyen köşe noktalarını (keypoint) ve tanımlayıcılarını (descriptor) buluyorum.
- Noktaları **Hamming mesafesi** ile eşleştirip en iyi %10'u tutuyorum.
- **Homography** bir düzlemi başka bir düzleme dönüştüren matris; bulmak için en az 4 eşleşen nokta lazım. `cv2.findHomography()` RANSAC ile yanlış eşleşmeleri eliyor.
- `cv2.warpPerspective()` ile resmi bükerek şablonun üzerine oturtuyorum.

### 09 - Panorama
- Panorama adımları: keypoint bulma -> eşleştirme -> homography -> birleştirme ve karıştırma (blending).
- OpenCV'de bunların hepsini `cv2.Stitcher_create()` ve `stitcher.stitch(images)` tek seferde yapıyor. `status == 0` ise başarılı.

### 10 - HDR Imaging
- Normal resimler kanal başına 8 bit (0-255); çok parlak yerler 255'te, çok karanlık yerler 0'da kayboluyor.
- Aynı sahneyi farklı pozlama süreleriyle çekip birleştirince **HDR** resim elde ediliyor.
- Adımlar: `createAlignMTB` (hizalama) -> `createCalibrateDebevec` (kamera tepki fonksiyonu) -> `createMergeDebevec` (birleştirme) -> **tonemapping** (Drago, Reinhard, Mantiuk) ile ekranda gösterilebilir 8 bitlik resme çevirme.

### 11 - Object Tracking
- İlk karede kutusu verilen bir nesneyi sonraki karelerde takip etmek.
- OpenCV'de birçok tracker var: BOOSTING, MIL, KCF, CSRT, TLD, MEDIANFLOW, GOTURN (derin öğrenme, en doğru), MOSSE (en hızlı). Eskiler `cv2.legacy` içinde.
- `tracker.init(kare, kutu)` ile başlatıp her karede `tracker.update(kare)` ile yeni konumu alıyorum.
- FPS'i `cv2.getTickCount()` ve `cv2.getTickFrequency()` ile hesaplıyorum.

### 12 - Face Detection
- Önceden eğitilmiş bir **Caffe** modelini (`.prototxt` mimari + `.caffemodel` ağırlıklar) `cv2.dnn.readNetFromCaffe()` ile yükledim.
- Kareyi `cv2.dnn.blobFromImage()` ile modelin beklediği 4 boyutlu blob'a çeviriyorum (300x300, ortalama çıkarma).
- `net.setInput()` ve `net.forward()` ile tahmin yapıyorum; güven skoru 0.7'den büyük olanları yüz sayıp kutu çiziyorum.
- Koordinatlar 0-1 arası (normalize) geliyor, resmin boyutuyla çarpıp piksele çeviriyorum.

### 13 - Object Detection (TensorFlow)
- **SSD MobileNet** modeliyle resimdeki nesneleri (insan, araba, top ...) buldum. Model **COCO** veri setindeki sınıfları tanıyor.
- TensorFlow modelini `cv2.dnn.readNetFromTensorflow()` ile okuyorum; GPU ya da TensorFlow kurmama gerek yok.
- Eşik değeri düşük olursa model yanlış şeyler de bulabiliyor (**false alarm**).

### 14 - OpenPose
- Bir kişinin vücut noktalarını (baş, boyun, omuz, dirsek ...) bulup iskeletini çizdim.
- Model her nokta için bir **olasılık haritası** üretiyor; `cv2.minMaxLoc()` ile haritadaki en yüksek noktayı buluyorum.
- Bulduğum noktaları `POSE_PAIRS` listesine göre çizgilerle birleştirip iskeleti çiziyorum.

## Genel olarak öğrendiklerim
- Resim = numpy dizisi; OpenCV'deki her şey bu dizilerle yapılan işlemler.
- **BGR ↔ RGB** farkına her zaman dikkat etmem gerekiyor.
- OpenCV'nin `dnn` modülüyle başka yerde eğitilmiş derin öğrenme modellerini (Caffe, TensorFlow) direkt kullanabiliyorum.
