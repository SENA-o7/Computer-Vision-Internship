import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
import math
import mediapipe as mp
import time
from scipy.signal import find_peaks

def detect_people(image_path, target_width=800):
  
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f" Görseli bulunamadı: {image_path}")


    # 2. GÖRSELİ BOYUTLANDIRIYORUM (Hız kazanmak için) 
    h, w = img.shape[:2]
    aspect = h / float(w)                       # Orijinal en-boy oranını koruyorum
    target_height = int(target_width * aspect)   # Orantılı olarak yeni yüksekliği hesaplıyorum
    img_resized = cv2.resize(img, (target_width, target_height), interpolation=cv2.INTER_AREA)

  
    # 3. HOG + SVM DEDEKTÖRÜMÜ HAZIRLIYORUM 
    hog = cv2.HOGDescriptor()
    # OpenCV'nin insan tespiti için önceden eğittiği varsayılan SVM modelini yüklüyorum
    hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())


    # 4. GÖRSEL ÜZERİNDE İNSAN ARIYORUM 
    rects, weights = hog.detectMultiScale(
        img_resized,
        winStride=(4, 4), # Tarama penceremin adım boyutu (ne kadar küçükse o kadar hassas)
        padding=(8, 8),   # Görüntü kenarlarına eklediğim koruyucu boşluklar
        scale=1.03,       # Piramit ölçeklendirme adımım (her adımda resmi %3 küçültüyorum)
        hitThreshold=0.0  # Tespit hassasiyeti eşiğim (NMS kullanacağım için esnek tutuyorum)
    )

    # Bulduğum tüm ham kutuları ve güven skorlarını listelerime ekliyorum
    boxes = []
    confidences = []
    for (x, y, ww, hh), score in zip(rects, weights):
        boxes.append([int(x), int(y), int(ww), int(hh)])
        try:
            confidences.append(float(score[0]))
        except Exception:
            confidences.append(float(score))

   
    # 5. YALANCI VE ÜST ÜSTE BİNEN KUTULARI ELİYORUM (NMS) 
    final_boxes = []
    if len(boxes) > 0:
        # DNN modülünün NMSBoxes fonksiyonuyla aynı insanı gösteren mükerrer kutuları eliyorum
        indices = cv2.dnn.NMSBoxes(boxes, confidences, score_threshold=0., nms_threshold=0.6)
        
        if len(indices) > 0:
            # OpenCV sürümlerindeki olası indeks yapısı farklılıklarını önlemek için listeyi düzleştiriyorum
            if isinstance(indices, (list, tuple, np.ndarray)):
                try:
                    indices = np.array(indices).flatten()
                except Exception:
                    pass
            # Sadece NMS süzgecinden başarıyla geçen "kesin" kutuları listeme kaydediyorum
            for i in indices:
                try:
                    idx = int(i)
                except Exception:
                    idx = i
                final_boxes.append(boxes[idx])

 
    # 6. ÇIKTIYI MATPLOTLIB İLE ÇİZİYORUM VE SÜSLÜYORUM 
    result = img_resized.copy()
    

    rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB) 
    fig, ax = plt.subplots(figsize=(10, 12))
    ax.imshow(rgb)

    for i, (x, y, ww, hh) in enumerate(final_boxes):
        rect = plt.Rectangle((x, y), ww, hh, fill=False, edgecolor='magenta', linewidth=3)
        ax.add_patch(rect)
        ax.text(x, y - 10, f"Insan #{i+1}", color='magenta', fontsize=12, fontweight='bold',
                bbox=dict(facecolor='black', alpha=0.5, edgecolor='none'))

    plt.title(f"HOG+SVM Analizim — Toplam {len(final_boxes)} insan tespit edildi ", fontsize=14, fontweight='bold')
    plt.axis('off')

  
    # 7. EKRANDA GÖSTERİYORUM 
    plt.show()

    return len(final_boxes)


# 8. KODUMU ÇALIŞTIRIYORUM (TEST AŞAMASI) 
gorsel_yolu = os.path.join(os.path.dirname(__file__), '../medya/yanyana_insan.jpg') 
detected_count = detect_people(image_path=gorsel_yolu)
print(f"Görsel üzerinde tam olarak {detected_count} insan buldu ! ")