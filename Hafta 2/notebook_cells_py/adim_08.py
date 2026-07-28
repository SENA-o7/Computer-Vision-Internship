import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
import math
import mediapipe as mp
import time
from scipy.signal import find_peaks

VIDEO_PATH = os.path.join(os.path.dirname(__file__), "../medya/video_count.mp4")
TRACKER_TYPE = "MIL"  

def create_tracker(name):
    """
    MIL nesne takip algoritmasını OpenCV üzerinden başlatıyorum.
    """
    return cv2.TrackerMIL_create()

# Video dosyasını okumak üzere açıyorum
cap = cv2.VideoCapture(VIDEO_PATH)
if not cap.isOpened():
    raise FileNotFoundError(f"Video acilamadi: {VIDEO_PATH}")


# ----1) VİDEOYU KÜÇÜLTME VE GERÇEK HIZINDA OYNATMA AYARLARIM----
TARGET_WIDTH = 600 # Videonun boyutunu yine küçük (600px) tutuyorum
orig_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
orig_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
aspect_ratio = orig_h / orig_w
TARGET_HEIGHT = int(TARGET_WIDTH * aspect_ratio)

fps = cap.get(cv2.CAP_PROP_FPS)
if fps == 0 or np.isnan(fps): fps = 30 
total_frames_in_video = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

# Oynatma hızının videonun orijinal hızıyla birebir aynı kalması için milisaniye cinsinden gecikmeyi hesaplıyorum
# Örneğin video 30 FPS ise her kare arası 33 ms bekleyerek gerçek hızı yakalıyorum
delay_ms = max(1, int(1000 / fps))


# DETEKTÖRÜMÜ HAZIRLIYORUM (HOG + SVM)
hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

trackers = []  
next_id = 1

# Hızın normal kalması için kare atlamayı (Frame Skip) kapatıyorum veya 1 seviyesinde tutuyorum
FRAME_SKIP = 1 
DETECT_EVERY = 10  

time_and_count = [] 
heatmap_points = []         

real_frame_idx = 0

while True:
    # Kare atlama döngümü çalıştırıyorum
    for _ in range(FRAME_SKIP):
        ret, frame = cap.read()
        # HIZLANMAYI ÖNLEME: Zaman indeksini olması gerektiği gibi 1'er 1'er artırıyorum
        real_frame_idx += 1
        if not ret:
            break
            
    if not ret:
        break

    frame = cv2.resize(frame, (TARGET_WIDTH, TARGET_HEIGHT))
    disp = frame.copy()

    # Mevcut takipçileri güncelliyorum ve hala aktif olanları ayıklıyorum
    alive = []
    for item in trackers:
        ok, box = item["tracker"].update(frame)
        if ok:
            x, y, w, h = [int(v) for v in box]
            cx, cy = x + w // 2, y + h // 2 
            heatmap_points.append((cx, cy))
            
            # Takip edilen kişiyi çerçeveye alıyorum
            cv2.rectangle(disp, (x, y), (x + w, y + h), (255, 0, 255), 2)
            cv2.putText(disp, f"ID:{item['id']}", (x, max(20, y - 8)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 255), 2, cv2.LINE_AA)
            alive.append(item)
    trackers = alive

    # Belirlediğim kare aralıklarında yeni insan tespiti yapıyorum
    if real_frame_idx % (DETECT_EVERY * FRAME_SKIP) < FRAME_SKIP: 
        rects, weights = hog.detectMultiScale(
            frame,
            winStride=(8, 8),
            padding=(8, 8),
            scale=1.05,
            hitThreshold=0.4  
        )

        boxes = []
        confidences = []
        for (x, y, w, h), score in zip(rects, weights):
            if h > w * 0.9 and h > 50:
                boxes.append([int(x), int(y), int(w), int(h)])
                try: confidences.append(float(score[0]))
                except: confidences.append(float(score))

        final_boxes = []
        if len(boxes) > 0:
            indices = cv2.dnn.NMSBoxes(boxes, confidences, score_threshold=0.3, nms_threshold=0.4)
            if len(indices) > 0:
                if isinstance(indices, (list, tuple, np.ndarray)):
                    try: indices = np.array(indices).flatten()
                    except: pass
                for i in indices:
                    try: idx = int(i)
                    except: idx = i
                    final_boxes.append(boxes[idx])

        existing_boxes = []
        for t in trackers:
            ok, b = t["tracker"].update(frame)
            if ok:
                existing_boxes.append([int(v) for v in b])

        for (x, y, w, h) in final_boxes:
            cx, cy = x + w // 2, y + h // 2
            duplicate = False
            for ex, ey, ew, eh in existing_boxes:
                if ex - 20 <= cx <= ex + ew + 20 and ey - 20 <= cy <= ey + eh + 20:
                    duplicate = True
                    break
            if duplicate:
                continue

            tr = create_tracker(TRACKER_TYPE)
            tr.init(frame, (x, y, w, h))
            trackers.append({"id": next_id, "tracker": tr})
            next_id += 1

    # Zaman indeksim normal aktığı için saniye hesabım artık videoyla kusursuz eşleşiyor
    current_time_sec = real_frame_idx / fps
    time_and_count.append((current_time_sec, len(trackers)))
    
    cv2.putText(disp, f"TOPLAM INSAN: {next_id - 1}", (15, 40), 
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 255), 3)
    
    cv2.putText(disp, f"Ekranda Gorunen: {len(trackers)}", (15, 80), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    cv2.imshow("Gercek Insan Sayaci (HOG + MIL)", disp)
    if (cv2.waitKey(delay_ms) & 0xFF) == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()



# ----2) MATPLOTLIB İLE ANALİZ GRAFİKLERİNİ ÇİZDİRİYORUM----
print(f"Video bitti! Sayilan toplam kisi: {next_id - 1}")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

if time_and_count:
    times = [item[0] for item in time_and_count]
    counts = [item[1] for item in time_and_count]
    
    ax1.plot(times, counts, color='royalblue', linewidth=2)
    ax1.fill_between(times, counts, color='royalblue', alpha=0.2)
    ax1.set_title("Zaman Icinde Ekranda Gorunen Insan Sayisi", fontweight='bold')
    ax1.set_xlabel("Videonun Gercek Suresi (Saniye)")
    ax1.set_ylabel("Insan Sayisi")
    
    total_duration = total_frames_in_video / fps if fps > 0 else times[-1]
    ax1.set_xlim(0, total_duration)
    
    from matplotlib.ticker import MaxNLocator
    ax1.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax1.grid(True, linestyle='--', alpha=0.6)

if heatmap_points:
    x_points = [p[0] for p in heatmap_points]
    y_points = [p[1] for p in heatmap_points]
    
    hb = ax2.hexbin(x_points, y_points, gridsize=40, cmap='inferno', bins='log', extent=[0, TARGET_WIDTH, 0, TARGET_HEIGHT])
    cb = fig.colorbar(hb, ax=ax2, label='Bulunma Yogunlugu')
    
    ax2.set_xlim(0, TARGET_WIDTH)
    ax2.set_ylim(TARGET_HEIGHT, 0) 
    
    ax2.set_title("Insan Hareket Yogunlugu (Isı Haritasi)", fontweight='bold')
    ax2.set_xlabel("Kamera Genisligi (Piksel)")
    ax2.set_ylabel("Kamera Yuksekligi (Piksel)")
else:
    ax2.text(0.5, 0.5, "Yeterli Hareket Verisi Yok", ha='center', va='center')

plt.tight_layout()
plt.show()