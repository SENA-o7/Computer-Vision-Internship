import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
import math
import mediapipe as mp
import time
from scipy.signal import find_peaks

# 1. BEYAZ HAP SEGMENTASYON FONKSİYONUM
def segment_pills_white_on_yellow(image_path, boundary_thickness=4):

    # Görüntüyü diskten okuyorum
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Hata: {image_path} dosyasını bulamadım!")

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)  # Matplotlib için RGB formatına çeviriyorum

    # Beyaz hapları gölgelerden ve sarı arka plandan ayırmak için HSV renk uzayına geçiyorum
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # Beyaz renk için eşik değerlerimi tanımlıyorum
    # Saturation (S) değerini düşük, Value (V) değerini yüksek tutarak gölgede kalan kısımları eliyorum
    lower_white = np.array([0, 0, 150], dtype=np.uint8)
    upper_white = np.array([180, 85, 255], dtype=np.uint8)
    mask = cv2.inRange(hsv, lower_white, upper_white)

    # Gürültü temizleme ve delik kapatma işlemleri için elips çekirdek (kernel) oluşturuyorum
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    
    # Açma (opening) işlemiyle arka plandaki küçük beyaz parazitleri siliyorum
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
    # Kapatma (closing) işlemiyle hapların içinde kalan olası boşlukları dolduruyorum
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)

    # Kesin arka planı (sure background) belirlemek için maskeyi biraz genişletiyorum
    sure_bg = cv2.dilate(mask, kernel, iterations=2)

    # Mesafe dönüşümüyle piksellerin en yakın siyah piksele olan mesafelerini hesaplıyorum
    distance_transform = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    
    # Haplar zaten ayrık durduğu için maksimum mesafenin %30'unu dinamik eşik alarak kesin ön planı buluyorum
    _, sure_fg = cv2.threshold(distance_transform, 0.30 * distance_transform.max(), 255, cv2.THRESH_BINARY)
    sure_fg = np.uint8(sure_fg)

    # Kesin arka plandan kesin ön planı çıkararak belirsiz (unknown) sınır bölgesini elde ediyorum
    unknown = cv2.subtract(sure_bg, sure_fg)

    # Ön plandaki her bağımsız hap bölgesine benzersiz bir etiket (marker) numarası atıyorum
    _, markers = cv2.connectedComponents(sure_fg)
    
    # Arka plan etiketini 1 yapmak için tüm marker değerlerini 1 artırıyorum
    markers = markers + 1
    
    # Sınır çizgisi adayları olan belirsiz bölgeleri 0 değerine çekerek Watershed'e hazırlıyorum
    markers[unknown == 255] = 0

    # Havzaları doldurmak üzere orijinal görüntüyü ve markerları Watershed algoritmasına gönderiyorum
    markers = cv2.watershed(img, markers)
    boundary_mask = np.uint8(markers == -1) * 255
    
    # Belirttiğim kalınlık değerine uygun eliptik bir genişletme çekirdeği hazırlıyorum
    kernel_thick = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE, (boundary_thickness * 2 + 1, boundary_thickness * 2 + 1)
    )
    thick_boundary = cv2.dilate(boundary_mask, kernel_thick, iterations=1)
    output_img = img_rgb.copy()
    output_img[thick_boundary > 0] = [255, 0, 0]
    
    return output_img

# 2. BİTİŞİK DÜĞME SEGMENTASYON FONKSİYONUM
def segment_touching_buttons(image_path, boundary_thickness=4):
    """
    Birbirine temas eden bitişik düğmeleri Otsu eşikleme, 
    gürültü filtresi ve hassas mesafe dönüşümü ile ayırıp segmente ediyorum.
    """
   
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Hata: {image_path} dosyasını bulamadım!")

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB) 
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)  
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    # Otsu eşikleme ile düğmeleri arka plandan ters çevirerek (nesneler beyaz olacak şekilde) ayırıyorum
    _, binary_img = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # Morfolojik düzeltmeler için dairesel çekirdeğimi tanımlıyorum
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    # Açma ve kapatma işlemleri uygulayarak düğme sınırlarını pürüzsüzleştiriyorum
    binary_img = cv2.morphologyEx(binary_img, cv2.MORPH_OPEN, kernel, iterations=1)
    binary_img = cv2.morphologyEx(binary_img, cv2.MORPH_CLOSE, kernel, iterations=2)
    sure_bg = cv2.dilate(binary_img, kernel, iterations=2) # Kesin arka plan alanını bulmak için pikselleri genişletiyorum
    distance_transform = cv2.distanceTransform(binary_img, cv2.DIST_L2, 5) # Mesafe dönüşümüyle piksellerin en yakın siyah kenara uzaklığını hesaplıyorum

    # Bitişik nesneleri merkezlerinden yakalamak için eşiği biraz daha düşük  tutuyorum
    _, sure_fg = cv2.threshold(distance_transform, 0.15 * distance_transform.max(), 255, cv2.THRESH_BINARY)
    sure_fg = np.uint8(sure_fg)

    # Kesin ön planda kalan aşırı küçük parazit noktaları temizlemek için connected components analizi yapıyorum
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(sure_fg, connectivity=8)
    clean_fg = np.zeros_like(sure_fg)
    for i in range(1, num_labels):
        # Alanı 20 pikselden küçük olan sahte ön planları eliyorum
        if stats[i, cv2.CC_STAT_AREA] >= 20:
            clean_fg[labels == i] = 255
    sure_fg = clean_fg

    #Belirsiz geçiş bölgesini hesaplıyorum
    unknown = cv2.subtract(sure_bg, sure_fg)

    # Bağlantılı bileşenleri etiketleyip her bağımsız nesneye kimlik veriyorum
    _, markers = cv2.connectedComponents(sure_fg)
    # Watershed sınırlarını hazırlamak için etiket değerlerini kaydırıp belirsiz bölgeleri sıfırlıyorum
    markers = markers + 1
    markers[unknown == 255] = 0

    # Watershed algoritması ile sınır hatlarını çiziyorum
    markers = cv2.watershed(img, markers)

    # Bulduğum ince sınırları kalınlaştırmak üzere maske haline getiriyorum
    boundary_mask = np.uint8(markers == -1) * 255
    kernel_thick = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE, (boundary_thickness * 2 + 1, boundary_thickness * 2 + 1)
    )
    thick_boundary = cv2.dilate(boundary_mask, kernel_thick, iterations=1)

    
    output_img = img_rgb.copy()
    output_img[thick_boundary > 0] = [255, 0, 0]
    
    return output_img



# 3. KODU ÇALIŞTIRMA VE GÖRSELLEŞTİRME ADIMI

pills_result = segment_pills_white_on_yellow(os.path.join(os.path.dirname(__file__), "../medya/hap_uzaklar.jpg"), boundary_thickness=4)
buttons_result = segment_touching_buttons(os.path.join(os.path.dirname(__file__), "../medya/dugme_yakinlar.jpg"), boundary_thickness=4)
plt.figure(figsize=(12, 5))

# ---Sol panele segmentasyon uyguladığım hap görüntüsünü çizdiriyorum---
plt.subplot(1, 2, 1)
plt.imshow(pills_result)
plt.title("Hap Segmentasyon Sonucum")
plt.axis("off")

#--- Sağ panele segmentasyon uyguladığım düğme görüntüsünü çizdiriyorum---
plt.subplot(1, 2, 2)
plt.imshow(buttons_result)
plt.title("Düğme Segmentasyon Sonucum")
plt.axis("off")

# ---Yerleşimi optimize edip pencereleri ekranda gösteriyorum---
plt.tight_layout()
plt.show()