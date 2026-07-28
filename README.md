# Bilgisayarlı Görü ve Nesne Tespiti Staj Projesi

Bu proje, 4 haftalık staj programı kapsamında bilgisayarlı görü (Computer Vision) alanında temel seviyeden ileri seviyeye (Derin Öğrenme) kadar uzanan gelişim sürecini içermektedir. Proje boyunca klasik görüntü işleme algoritmalarından başlayarak, modern yapay zeka modelleriyle nesne tespiti yapılmış ve tüm bu süreç modern bir web arayüzü ile taçlandırılmıştır.

## Kullanılan Teknikler ve Teknolojiler
* **Görüntü İşleme & Klasik CV:** OpenCV, Numpy, Matplotlib, Scipy
* **Algoritmalar:** Haar Cascades, HOG (Histogram of Oriented Gradients), Shi-Tomasi, Watershed Segmentasyonu, Template Matching
* **Derin Öğrenme & Yapay Zeka:** Ultralytics YOLOv8 (Nesne Tespiti), MediaPipe (El/Vücut İskelet Takibi)
* **Web & Arayüz Geliştirme:** Reflex (Pure Python Full-Stack Framework)

## Sanal Ortam (Virtual Environment) Mimarisi
Tüm bu proje **`negentra_env`** adında özel bir sanal ortam (virtual environment) içerisinde geliştirilmiş ve çalıştırılmıştır. 

**Neden Sanal Ortam Kullandık?**
1. **Çakışmaları Önlemek:** `opencv-python`, `mediapipe`, `ultralytics` ve `reflex` gibi kütüphanelerin belirli sürüm gereksinimleri vardır. Bunların bilgisayardaki global Python kurulumunu bozmaması için izole bir alan yarattık.
2. **Taşınabilirlik (Reproducibility):** Projeyi sunum yapacağımız başka bir bilgisayara veya mentörün cihazına taşıdığımızda, tüm bağımlılıkların eksiksiz çalışacağından emin olmak istedik.
3. **Subprocess (Arka Plan) Kararlılığı:** Reflex web sitemizdeki butonlara tıklandığında ağır OpenCV ve YOLO algoritmaları çalışmaktadır. Eğer bu kodlar doğrudan sitenin içinde çalıştırılsaydı web sitemiz kilitlenirdi. Bunun yerine kodların web sitesinden bağımsız olarak "arka planda" (Subprocess ile) ve kendi özel kütüphane ortamında (negentra_env) çalışmasını sağladık. Böylece sitemiz her zaman hızlı ve akıcı kaldı.

## Kurulum ve Çalıştırma 
1. **Gerekli Kütüphaneleri Kurun:**

2. **Web Arayüzünü (Reflex) Başlatın:**
   Kütüphaneler başarıyla kurulduktan sonra, web sitesini ayağa kaldırmak için terminalde `Hafta4` klasörüne girin ve Reflex sunucusunu başlatın:
   ```bash
   cd Hafta4
   reflex run
   ```
   
> **Not:** Sistem çalıştıktan sonra tarayıcınızdan `http://localhost:3000` adresine giderek portfolyoyu görüntüleyebilir ve tüm algoritmaları test edebilirsiniz.
