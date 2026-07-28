# Hafta 3 - YOLOv8 ile Araç Tespiti ve Gelişmiş Sayım Sistemleri

Üçüncü hafta, klasik yöntemlerin yetersizliklerini aşıp "Derin Öğrenme" (Deep Learning) ve yapay zeka dünyasına adım attığımız, projenin teknik olarak en doyurucu kısmıydı. 

## Kullanılan Teknolojiler
* **Ultralytics YOLOv8 (You Only Look Once):** Nesne tespiti (Object Detection) için kullandığımız "State-of-the-Art" (en güncel ve başarılı) yapay zeka mimarisi.
* **cvzone:** YOLO çıktılarını ve kutuları video üzerine çizerken bize hız ve kolaylık sağlayan yardımcı kütüphane.
* **OpenCV:** Videoyu kare kare işlemek ve referans çizgilerini çizmek için kullanılmaya devam edildi.

## Neler Yaptık ve Deneyimledik?
Akan trafik videosu üzerinde gerçek zamanlı araç (araba, kamyon, otobüs) tespiti yaptık. Video ortasına sanal bir referans çizgisi çektik ve YOLO'nun tespit ettiği araçların merkez noktaları bu çizgiden aşağı yönde geçtiğinde sayacı bir artıracak mantıksal bir algoritma yazdık. Aynı zamanda her araca bir benzersiz kimlik (ID) atayarak aynı aracın birden fazla kez sayılmasını engelledik (Tracking).

## Neden YOLO'yu Seçtik? (Genel Değerlendirme)
İlk iki haftada Haar Cascades ve HOG ile insan/yüz bulmaya çalışırken, ortamdaki aydınlatma, nesnenin açısı ve arka planın karışıklığı nedeniyle sistem çok fazla hata veriyordu ve yavaştı. YOLOv8 ise tek bir yapay sinir ağı geçişi ile (çok hızlı) ve muazzam bir doğrulukla araçları tespit etti. Geleneksel CV'nin elle özellik çıkarma (feature extraction) zorunluluğundan kurtulup, modelin milyarlarca veriyle kendi kendine öğrendiği ağırlıklara güvenmenin ne kadar büyük bir devrim olduğunu birebir tecrübe ettik. Bu hafta, 3 haftalık stajın "Neden modern AI kullanıyoruz?" sorusunun kesin cevabıydı.
