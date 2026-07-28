# Hafta 2 - Video İşleme, Nesne Takibi ve Geleneksel CV

İkinci hafta, durağan fotoğraflardan hareketli videolara geçiş yaptığımız ve geleneksel bilgisayarlı görü (Computer Vision) algoritmalarının sınırlarını zorladığımız haftaydı. 

## Kullanılan Teknikler
* **Gelişmiş Özellik Çıkarımı:** Shi-Tomasi ile köşe tespiti ve Template Matching (Şablon Eşleştirme).
* **Segmentasyon:** Birbirine temas eden veya karmaşık arka plana sahip nesneleri ayırmak için Watershed algoritması.
* **Geleneksel Nesne Tespiti:** Yüz ve gülümseme tespiti için Haar Cascades; insan tespiti için HOG (Histogram of Oriented Gradients).
* **Hareket ve Takip:** MIL Tracker ile video üzerinde nesne takibi, arka plan çıkarma (Background Subtraction) ile basit hareket algılama.
* **Çizgi ile Sayım Sistemi:** Video üzerine sanal bir çizgi çizerek, hareket eden nesnelerin merkez noktalarının (centroid) bu çizgiyi geçişini hesaplayan mantıksal sayım sistemi.
* **Pose Estimation:** İnsan iskelet noktalarını bulmak için MediaPipe kullanımı (Squat sayacı).

## Zorlandığımız Kısımlar
* **Işık ve Açı Değişimleri:** Template Matching (Şablon eşleştirme) yaparken, aranılan nesnenin boyutu veya açısı değiştiğinde algoritmanın çaresiz kalması büyük bir zorluktu.
* **Geleneksel Algoritmaların Kusurları:** Haar Cascades ve HOG algoritmalarıyla insan tespit etmeye çalışırken çok fazla "False Positive" (yanlış algılama) aldık. Arka plandaki bir ağacı veya gölgeyi insan sanabiliyordu. Bunları filtrelemek için parametreleri (scaleFactor, minNeighbors) ayarlamak oldukça zaman aldı.
* **Video Döngüleri (While Loops):** Tek bir fotoğrafı işlemekten farklı olarak, videodaki saniyede 30 kareyi (FPS) eş zamanlı işlemek ve frame (kare) atlamadan doğru mantığı kurmak performans ve senkronizasyon zorlukları yarattı.

## Neler Öğrendik?
Bu hafta, modern yapay zekanın (Deep Learning) neden geleneksel yöntemlerin yerini aldığını uygulamalı olarak anladım. Geleneksel CV teknikleri (Haar, HOG) kontrollü ortamlarda iyi çalışsa da, dinamik ve karmaşık videolarda oldukça kırılgandı. Ayrıca video işlemenin temelde bir `while True:` döngüsü içinde saniyede onlarca fotoğrafı art arda işlemekten ibaret olduğunu ve sayım işlemlerinin nesnelerin "bounding box" merkez noktalarının matematiksel takibiyle yapıldığını öğrendim.
