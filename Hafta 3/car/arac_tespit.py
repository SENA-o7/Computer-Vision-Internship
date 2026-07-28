import cv2
import time
from ultralytics import YOLO

import os

# Kodun bulunduğu dizini dinamik olarak tespit ediyorum.
base_dir = os.path.dirname(os.path.abspath(__file__))

# Gelişmiş nesne tespiti için YOLOv11 Medium modelini projeme dahil ediyorum.
# Model dosyası (yolo11m.pt) "Hafta 3" ana klasöründe bulunduğu için bir üst dizine (..) yönlendiriyorum.
model_path = os.path.join(base_dir, "..", "yolo11m.pt")
model = YOLO(model_path)

# YOLO modelinin standart COCO veri kümesindeki hedef sınıf ID'lerini tanımlıyorum:
# 2: car, 3: motorcycle, 5: bus, 7: truck, 1: bicycle
target_classes = [1, 2, 3, 5, 7]


class_colors = {
    1: (255, 0, 255),  # Bicycle -> Pembe
    2: (0, 255, 0),    # Car -> Yeşil
    3: (255, 255, 0),  # Motorcycle -> Turkuaz 
    5: (0, 165, 255),  # Bus -> Turuncu
    7: (0, 0, 255)     # Truck -> Kırmızı
}

class_names_tr = {
    1: "Bisiklet",
    2: "Otomobil",
    3: "Motosiklet",
    5: "Otobus",
    7: "Kamyon"
}




# İşleyeceğim 4 adet video dosyasının yollarını bir liste içinde topluyorum.
video_paths = ["car1.mp4", "car2.mp4", "car3.mp4", "car4.mp4"]
caps = []

# Tüm videoları OpenCV VideoCapture nesnesi olarak açıyorum.
for path in video_paths:
    full_path = os.path.join(base_dir, path)
    cap = cv2.VideoCapture(full_path)
    if not cap.isOpened():
        # Eğer videolardan biri bile açılmazsa programı güvenli şekilde sonlandırıyorum.
        print("KRİTİK HATA")
        exit()
    caps.append(cap)

# Kare görünüm (Grid) oluşturabilmek için her bir alt videonun çözünürlüğünü sabitliyorum.
# 640x360 boyutları, birleştiğinde tam 1280x720 (720p) HD bir matris oluşturacaktır.
target_w, target_h = 640, 360


prev_time = time.time()



# 3. ANA İŞLEME DÖNGÜSÜ

while True:
    frames = []
    all_videos_active = True

    # 4 videodan da sırayla birer kare (frame) okuyorum.
    for i, cap in enumerate(caps):
        # Videoyu hızlandırmak için aradaki bazı kareleri atlıyoruz (Fast-forward)
        cap.read()
        cap.read()
        
        ret, frame = cap.read()
        
        # Eğer videolardan biri biterse, akışı başa sararak (loop) süreklilik sağlıyorum.
        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = cap.read()
            if not ret:
                all_videos_active = False
                break

        # Videoları 2x2 matrise hatasız yerleştirebilmek için hedef boyuta yeniden boyutlandırıyorum.
        frame = cv2.resize(frame, (target_w, target_h))
        frames.append(frame)

    # Olağanüstü bir durumda videolardan kare okunamazsa döngüden güvenli çıkış yapıyorum.
    if not all_videos_active:
        print("Video akış hatası meydana geldi.")
        break

    # FPS hesaplamasını, YOLO tahminlerinden hemen önce zaman farkını alarak başlatıyorum.
    current_time = time.time()
    # Sıfıra bölünme hatasını (ZeroDivisionError) engellemek için küçük bir tolerans
    fps = 1 / (current_time - prev_time + 1e-6)
    prev_time = current_time


    # 4. YOLO MODEL TAHMİNİ VE KARELERİN İŞLENMESİ
   
    results = model(frames, classes=target_classes, verbose=False, conf=0.25)

    processed_frames = []

    # Modelden dönen sonuçları her bir video karesi için tek tek işliyorum.
    for idx, result in enumerate(results):
        # Üzerine çizim yapacağım orijinal kareyi alıyorum.
        current_frame = frames[idx]
        
        # Tespit edilen her bir bounding box dönüyorum.
        for box in result.boxes:
            # Sınıf ID'sini ve confidence skorunu alıyorum.
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            
            # Koordinatları integer piksel değerlerine dönüştürüyorum.
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            
            # Sınıfa özel olarak tanımladığım rengi seçiyorum.
            color = class_colors.get(cls_id, (0, 255, 0))
            

            cv2.rectangle(current_frame, (x1, y1), (x2, y2), color, 1)
            
            label_text = f"{class_names_tr[cls_id]} {conf:.2f}"
            
            (text_w, text_h), _ = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            cv2.rectangle(current_frame, (x1, y1 - 20), (x1 + text_w, y1), color, -1)
            
            #Güven skoru
            cv2.putText(
                current_frame, label_text, (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2, cv2.LINE_AA
            )
            
        processed_frames.append(current_frame)


    # 5. KARE MATRİS (GRID) OLUŞTURMA
    # 3 videomuz kaldığı için (car4'ü sildik), grid'i 2 üstte 1 altta (veya yan yana 3 tane) gösterecek şekilde ayarlamalıyız.
    # car4 olmadığı için processed_frames'te 3 eleman var. Grid hatası almamak için 4. bir boş kare (siyah ekran) ekleyelim.
    if len(processed_frames) == 3:
        import numpy as np
        blank_frame = np.zeros((target_h, target_w, 3), dtype=np.uint8)
        cv2.putText(blank_frame, "Video 4 Kaldirildi", (150, target_h//2), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)
        processed_frames.append(blank_frame)

    # Yatayda üstteki iki videoyu (1 ve 2) birleştiriyorum.
    top_row = cv2.hconcat([processed_frames[0], processed_frames[1]])
    # Yatayda alttaki iki videoyu (3 ve 4) birleştiriyorum.
    bottom_row = cv2.hconcat([processed_frames[2], processed_frames[3]])
    combined_grid = cv2.vconcat([top_row, bottom_row])

    
    # 6. FPS GÖSTERGESİ VE EKRAN ÇIKTISI
    # Hesapladığım anlık FPS değerini sol üst köşeye entegre ediyorum.
    fps_text = f"Sistem FPS: {int(fps)}"

    cv2.rectangle(combined_grid, (10, 10), (190, 45), (0, 0, 0), -1)
    cv2.putText(
        combined_grid, fps_text, (20, 35),
        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 1, cv2.LINE_AA
    )


    cv2.imshow("Coklu Arac Takip Sistemi ", combined_grid)

   
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break


for cap in caps:
    cap.release()
cv2.destroyAllWindows()
