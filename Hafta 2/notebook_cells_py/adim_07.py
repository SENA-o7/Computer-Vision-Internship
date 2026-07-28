import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
import math
import mediapipe as mp
import time
from scipy.signal import find_peaks

image_path = os.path.join(os.path.dirname(__file__), '../medya/yuz.jpg')
img = cv2.imread(image_path)

if img is None:
    raise FileNotFoundError("Görsel yüklenmedi!")


# 2. HAAR CASCADE YÜZ MODELİNİ ÇAĞIRIYORUM
# OpenCV'nin içine gömülü olan frontal face modeline doğrudan erişiyorum.
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')


# Haar Cascade gri tonlamalı görüntülerde çok daha kararlı ve hızlı çalıştığı için bu dönüşümü yapıyorum.
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# scaleFactor: Görüntüyü her adımda %10 oranında küçülterek farklı boyutlardaki yüzleri arıyorum.
# minNeighbors: Yanlış tespitleri engellemek için etrafta en az 5 komşu dikdörtgen olmasını şart koşuyorum.
faces = face_cascade.detectMultiScale(
    gray, 
    scaleFactor=1.1, 
    minNeighbors=5, 
    minSize=(30, 30) # Aramak istediğim en küçük yüz sınırını çiziyorum.
)

img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

fig, ax = plt.subplots(figsize=(10, 8))
ax.imshow(img_rgb)


# 3. YÜZLERİ "KARE" İÇİNE ALIP MATPLOTLIB İLE ÇİZDİRİYORUM
for i, (x, y, w, h) in enumerate(faces):
    # En uzun kenarı bularak dikdörtgen yerine tam bir "Kare" oluşturuyorum
    side = max(w, h)
    
    rect = plt.Rectangle((x, y), side, side, fill=False, edgecolor='lime', linewidth=3)
    ax.add_patch(rect)
    ax.text(x, y - 10, f"Yuz #{i+1}", color='lime', fontsize=12, fontweight='bold',
            bbox=dict(facecolor='black', alpha=0.5, edgecolor='none'))

plt.title(f"Haar Cascade: Toplam {len(faces)} Yüz Bulundu!", fontsize=14, fontweight='bold')
plt.axis("off")
plt.show()
