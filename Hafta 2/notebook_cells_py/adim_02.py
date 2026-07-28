import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
import math
import mediapipe as mp
import time
from scipy.signal import find_peaks

# 1. GÖRSELİ YÜKLÜYORUM VE ÖN İŞLİYORU
img_original = cv2.imread(os.path.join(os.path.dirname(__file__), '../medya/ahsap_masa.jpg'))
if img_original is None:
    raise FileNotFoundError("Ahşap masa görselini bulamadım, lütfen dosya yolunu kontrol et!")

# Görüntünün en-boy oranını koruyarak genişliğini 800 piksele çekiyorum
target_width = 800
h, w = img_original.shape[:2]
aspect_ratio = h / w
target_height = int(target_width * aspect_ratio)
img = cv2.resize(img_original, (target_width, target_height), interpolation=cv2.INTER_AREA)

# İşlemlerin kararlılığı için gri tonlamalı kopyasını çıkarıp hafifçe yumuşatıyorum (gürültü azaltıyorum)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
blurred = cv2.GaussianBlur(gray, (5, 5), 0)


# A. KENAR TESPİTİ (CANNY EDGE DETECTION)
# Gri görüntünün medyan değerini hesaplayarak dinamik alt ve üst eşik değerlerimi belirliyorum
median_val = np.median(gray)
low_threshold = int(max(0, (1.0 - 0.33) * median_val))
high_threshold = int(min(255, (1.0 + 0.33) * median_val))
edges = cv2.Canny(blurred, low_threshold, high_threshold)


# B. KÖŞE TESPİTİ (HARRIS & SHI-TOMASI)
harris_img = img.copy()
shitomasi_img = img.copy()

# Harris Corner yöntemini uyguluyorum
gray_f32 = np.float32(gray)
dst = cv2.cornerHarris(gray_f32, blockSize=2, ksize=3, k=0.04)
# Maksimum köşe yanıtının %20'sinden büyük olan yerleri KIRMIZI olarak işaretliyorum
harris_img[dst > 0.2 * dst.max()] = [0, 0, 255]

# Shi-Tomasi (Good Features to Track) yöntemini çalıştırıyorum
corners = cv2.goodFeaturesToTrack(gray, maxCorners=120, qualityLevel=0.01, minDistance=10)

if corners is not None:
    # Koordinatları tam sayıya çevirip yeşil küçük dairelerle işaretliyorum
    corners = corners.astype(int)
    for corner in corners:
        x, y = corner.ravel()
        cv2.circle(shitomasi_img, (x, y), 5, (0,  green_val := 255, 0), -1)


# C. KONTUR TESPİTİ VE HİYERARŞİ (CONTOURS)
contour_img = img.copy()
# Eşikleme ile görüntüyü ikili (binary) siyah-beyaz formata getiriyorum
_, thresh = cv2.threshold(blurred, 127, 255, cv2.THRESH_BINARY)
# İki seviyeli (RETR_CCOMP) hiyerarşik konturları buluyorum
contours, hierarchy = cv2.findContours(thresh, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)

if hierarchy is not None:
    hierarchy = hierarchy[0]
    for i, contour in enumerate(contours):
        if hierarchy[i][3] == -1: # Dış Kontur ise MAVİ çiziyorum
            cv2.drawContours(contour_img, [contour], -1, (255, 0, 0), 3)
        else: # İç Kontur ise YEŞİL çiziyorum
            cv2.drawContours(contour_img, [contour], -1, (0, 255, 0), 1)



# D. RENK TABANLI TESPİT (KIRMIZI MASKESİ)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

# Kırmızı rengin HSV uzayında iki farklı bölgeye yayılan alt ve üst limitlerini tanımlıyorum
lower_red1 = np.array([0, 70, 50])
upper_red1 = np.array([10, 255, 255])
mask1 = cv2.inRange(hsv, lower_red1, upper_red1)

lower_red2 = np.array([170, 70, 50])
upper_red2 = np.array([180, 255, 255])
mask2 = cv2.inRange(hsv, lower_red2, upper_red2)

# İki maskeyi birleştiriyorum
red_mask = mask1 + mask2

# Morfolojik Açma (Opening) işlemiyle maskedeki küçük gürültüleri yok ediyorum
kernel = np.ones((5, 5), np.uint8)
cleaned_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel)

# Maskeyi kullanarak sadece kırmızı alanları koruyup diğer yerleri siyah yapıyorum
masked_red_image = cv2.bitwise_and(img, img, mask=cleaned_mask)



# 3. MATPLOTLIB İLE HER ŞEYİ TEK EKRANDA GÖSTERİYORUM
# OpenCV BGR formatını kullandığı için renkli görselleri çizdirmeden önce RGB formatına dönüştürüyorum
img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
harris_rgb = cv2.cvtColor(harris_img, cv2.COLOR_BGR2RGB)
shitomasi_rgb = cv2.cvtColor(shitomasi_img, cv2.COLOR_BGR2RGB)
contour_rgb = cv2.cvtColor(contour_img, cv2.COLOR_BGR2RGB)
masked_red_rgb = cv2.cvtColor(masked_red_image, cv2.COLOR_BGR2RGB)

# 3 satır ve 2 sütundan oluşan geniş bir grafik penceresi oluşturuyorum
plt.figure(figsize=(18, 15))

# --- 1) Orijinal Görsel ---
plt.subplot(3, 2, 1)
plt.imshow(img_rgb)
plt.title("Orijinal Görsel (Yeniden Boyutlandırılmış)", fontsize=12, fontweight='bold')
plt.axis("off")

# --- 2) Canny Kenarlar (Tek kanal/Gri olduğu için 'gray' haritasıyla çizdiriyorum) ---
plt.subplot(3, 2, 2)
plt.imshow(edges, cmap='gray')
plt.title("A) Canny Kenar Tespiti", fontsize=12, fontweight='bold')
plt.axis("off")

# --- 3) Harris Köşeleri ---
plt.subplot(3, 2, 3)
plt.imshow(harris_rgb)
plt.title("B) Harris Köşe Tespiti (Kırmızı Noktalar)", fontsize=12, fontweight='bold')
plt.axis("off")

# --- 4) Shi-Tomasi Köşeleri ---
plt.subplot(3, 2, 4)
plt.imshow(shitomasi_rgb)
plt.title("B) Shi-Tomasi Köşe Tespiti (Yeşil Noktalar)", fontsize=12, fontweight='bold')
plt.axis("off")

# --- 5) Konturlar (Mavi: Dış, Yeşil: İç) ---
plt.subplot(3, 2, 5)
plt.imshow(contour_rgb)
plt.title("C) Kontur Tespiti (Mavi: Dış Sınır, Yeşil: İç Sınır)", fontsize=12, fontweight='bold')
plt.axis("off")

# --- 6) Sadece Kırmızı Kartlar (Renk Maskesi) ---
plt.subplot(3, 2, 6)
plt.imshow(masked_red_rgb)
plt.title("D) Renk Maskeleme (Sadece Kırmızı Kartlar)", fontsize=12, fontweight='bold')
plt.axis("off")

# Subplotların birbirine girmemesi için yerleşimi optimize edip ekranı açıyorum
plt.tight_layout()
plt.show()