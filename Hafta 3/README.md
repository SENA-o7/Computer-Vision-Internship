# Hafta 3 - YOLOv11 ile Nesne, Araç ve İnsan Tespiti Sistemleri

Üçüncü hafta, klasik görüntü işleme yöntemlerinin yetersizliklerini aşıp "Derin Öğrenme" (Deep Learning) ve yapay zeka dünyasına adım attığımız, projenin teknik olarak en doyurucu kısmıydı. Bu haftada çeşitli yapay zeka modelleriyle farklı tespit ve sayım senaryoları üzerinde çalıştık.

## Kullanılan Teknolojiler
* **Ultralytics YOLOv11 (You Only Look Once):** Nesne tespiti (Object Detection) için kullandığımız "State-of-the-Art" (en güncel ve başarılı) yapay zeka mimarisi.
* **cvzone:** YOLO çıktılarını ve tespit kutularını görüntü üzerine çizerken bize hız ve pratiklik sağlayan yardımcı kütüphane.
* **OpenCV:** Videoyu kare kare işlemek, çizimleri yapmak ve görüntüleri ekrana yansıtmak için temel araç olarak kullanılmaya devam edildi.

## Neler Yaptık ve Deneyimledik?

### 1. Araç Tespiti ve Sayımı (car/)
Akan trafik videosu üzerinde gerçek zamanlı araç (araba, kamyon, otobüs vb.) tespiti yaptık. Video ortasına sanal bir referans çizgisi çektik ve YOLO'nun tespit ettiği araçların merkez noktaları bu çizgiden aşağı yönde geçtiğinde sayacı bir artıracak mantıksal bir algoritma yazdık. Aynı zamanda her araca bir benzersiz kimlik (ID) atayarak aynı aracın birden fazla kez sayılmasını engelledik (Tracking).

### 2. Genel Nesne Tespiti (nesne/)
YOLOv11'in COCO veri seti üzerinde eğitilmiş geniş sınıflı yapısını kullanarak, günlük hayattaki çeşitli nesneleri gerçek zamanlı olarak tanıyan genel bir nesne tespit sistemi geliştirdik. Modelin farklı nesneleri eşzamanlı olarak ne kadar yüksek doğrulukla bulabildiğini test ettik.

### 3. İnsan Sayma ve Tespiti (people/)
İnsan tespiti konusunu farklı zorluk derecelerinde üç aşamada ele aldık:
* **Fotoğraf Üzerinde İnsan Sayma:** Sabit bir görüntüdeki insanları tespit edip sayma işlemini gerçekleştirdik.
* **Video Üzerinde İnsan Sayma:** Hareketli bir videoda, araç tespitine benzer şekilde çizgiden geçen insanları takip ederek sayım yaptık.
* **Kalabalık Ortamlarda Tespit:** İnsanların iç içe geçtiği (occlusion - örtüşme) zorlu kalabalık videolarda YOLO'nun sınırlarını test ederek orta performanslı sonuçlar elde ettik.

## Neden YOLO'yu Seçtik? (Genel Değerlendirme)
İlk iki haftada Haar Cascades ve HOG ile insan/yüz bulmaya çalışırken, ortamdaki aydınlatma, nesnenin açısı ve arka planın karışıklığı nedeniyle sistem çok fazla hata veriyor ve yavaş çalışıyordu. YOLOv11 ise tek bir yapay sinir ağı geçişi ile çok hızlı ve muazzam bir doğrulukla tespit işlemini gerçekleştirdi. Geleneksel algoritmaların elle özellik çıkarma (feature extraction) zorunluluğundan kurtulup, modelin milyarlarca veriyle kendi kendine öğrendiği ağırlıklara güvenmenin ne kadar büyük bir devrim olduğunu tecrübe ettik. Bu hafta, "Neden modern AI kullanıyoruz?" sorusunun en net cevabıydı.
