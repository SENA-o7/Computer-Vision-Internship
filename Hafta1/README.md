# Hafta 1 - Temel Görüntü İşleme (OpenCV)

Bu hafta, bilgisayarlı görünün temellerini atmak ve görüntülerin dijital dünyada (matrisler olarak) nasıl temsil edildiğini anlamak üzerine yoğunlaştı. Jupyter Notebook üzerinde adım adım ilerleyerek OpenCV kütüphanesinin temel yeteneklerini keşfettik.

## Yapılan Çalışmalar
* Görüntülerin BGR, Gri Tonlama (Grayscale) ve HSV uzaylarına dönüştürülmesi ve renk kanallarının analizi.
* Renk histogramları çıkarılarak piksel yoğunluklarının incelenmesi.
* **Eşikleme (Thresholding):** Sabit, Otsu ve Adaptive eşikleme yöntemleri ile nesneleri arka plandan ayırma.
* **Kenar Bulma:** Sobel, Scharr, Laplacian ve Canny algoritmaları arasındaki farkların analizi.
* **Kontur Çıkarma:** İkili (binary) görüntüler üzerinden nesne sınırlarının tespiti, alan/çevre hesaplamaları ve Bounding Box (Sınırlayıcı Kutu) çizimi.
* **Morfolojik İşlemler:** Erozyon, Genişleme (Dilation), Açma (Opening) ve Kapama (Closing) yöntemleriyle gürültü temizleme.

## Önemli Fonksiyonlar
* `cv2.imread() / cv2.imshow()`: Görüntüleri okuma ve ekranda gösterme işlemleri. Görüntü işleme ardışık düzeninin başlangıcıdır.
* `cv2.cvtColor()`: Renk uzayı dönüşümleri (Örn: Işık değişimlerine dayanıklı olan HSV uzayına geçiş).
* `cv2.threshold()`: Görüntüyü analiz edilebilir siyah-beyaz (0 ve 1) matrislere dönüştürmek için kritik fonksiyon.
* `cv2.findContours() / cv2.drawContours()`: Maskelenmiş görüntülerdeki nesne sınırlarını matematiksel koordinatlar olarak elde etmemizi sağladı.
* `cv2.morphologyEx()`: Özellikle maskeleme sonrasında nesne içindeki siyah boşlukları veya dışındaki beyaz gürültüleri filtrelemek için kullanıldı.

## Neler Deneyimledik?
Bu hafta, görüntülerin aslında sayılardan oluşan matrisler olduğunu kavramak çok ufuk açıcıydı. Özellikle kenar bulma veya kontur çıkarma işlemlerine geçmeden önce; görüntüyü gri tonlamaya çevirmenin, Blur (bulanıklaştırma) uygulayarak gürültüyü azaltmanın ve morfolojik işlemlerin ne kadar hayati olduğunu deneyimledim. Görüntü işlemede başarının sırrının **doğru ön işleme (preprocessing)** adımlarından geçtiğini öğrendim.
