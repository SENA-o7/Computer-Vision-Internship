import cv2
import time
from ultralytics import YOLO

import os

base_dir = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(base_dir, "..", "yolo11m.pt")
model = YOLO(model_path)

# YOLO modelinin standart COCO veri kümesindeki hedef masaüstü/günlük nesne sınıf ID'leri:
# 39: bottle, 41: cup, 64: keyboard, 65: mouse, 73: book, 76: scissors
target_classes = [39, 41, 64, 65, 73, 76]

# Her nesne sınıfı için BGR formatında farklı ve belirgin renkler atıyorum.
class_colors = {
    39: (255, 105, 180),  # Sise -> Pembe/Lila
    41: (0, 165, 255),    # Kupa Bardak -> Turuncu
    64: (255, 255, 0),    # Klavye -> Turkuaz
    65: (0, 255, 255),    # Fare -> Sarı
    73: (0, 255, 0),      # Kitap -> Yeşil
    76: (0, 0, 255)       # Makas -> Kırmızı
}

class_names = {
    39: "Sise",
    41: "Kupa Bardak",
    64: "Klavye",
    65: "Fare",
    73: "Kitap",
    76: "Makas"
}

# 2. KAMERA VE VIDEO AYARLARI
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Kamera akışı başlatılamadı.")
    exit()

target_w, target_h = 1280, 720
cap.set(cv2.CAP_PROP_FRAME_WIDTH, target_w)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, target_h)

# İşlenen görüntüleri diske kaydetmek için VideoWriter bileşenini MP4 formatında ilklendiriyorum.
out_path = os.path.join(base_dir, "gunluk_nesne_tespiti.mp4")
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out_writer = cv2.VideoWriter(out_path, fourcc, 20.0, (target_w, target_h))

# Toplam kare sayısı ve FPS hesaplamalarında kullanacağım zaman değişkenlerini ilklendiriyorum.
total_frame_count = 0
prev_time = time.time()

# 3. ANA İŞLEME VE TAKİP DÖNGÜSÜ

while True:
    ret, frame = cap.read()
    if not ret:
        print("Kameradan kare okunamıyor.")
        break

    total_frame_count += 1

    current_time = time.time()
    #sıfıra bölünme hatasını engellemek için
    fps = 1 / (current_time - prev_time + 1e-6)
    prev_time = current_time


 
    # 4. YOLO MODEL TAHMİNİ VE KARE İŞLEME
    # Sadece önceden belirlediğim hedef sınıfları kapsayacak şekilde modeli %30 güven eşiği ile çalıştırıyorum.
    results = model(frame, classes=target_classes, verbose=False, conf=0.30)

    # Modelden dönen tahmin sonuç kümesini işliyorum.
    for result in results:
        for box in result.boxes:
            # Sınıf ID'sini ve doğrulukskorunu alıyorum.
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            
            # Nesneye özel olarak tanımladığım görsel BGR rengini seçiyorum.
            color = class_colors.get(cls_id, (0, 255, 0))
            
            # Nesnenin konumunu belirten Bounding Box çizimini yapıyorum.
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
      
            class_name = class_names.get(cls_id, "Bilinmeyen Nesne")
            label_text = f"{class_name} %{int(conf * 100)}"
            
            (text_w, text_h), _ = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(frame, (x1, y1 - 25), (x1 + text_w, y1), color, -1)
            
            # Güven skoru.
            cv2.putText(
                frame, label_text, (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA
            )


   
    # 5. FPS GÖSTERGESİ VE ÇIKTI YÖNETİMİ

    fps_text = f"Sistem FPS: {int(fps)}"
    cv2.rectangle(frame, (10, 10), (200, 45), (0, 0, 0), -1)
    cv2.putText(
        frame, fps_text, (20, 35),
        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2, cv2.LINE_AA
    )

    # İşlenmiş kareyi diske video dosyası olarak kaydediyorum.
    out_writer.write(frame)


    cv2.imshow("Gunluk Nesne Tespiti Modulu", frame)


    if cv2.waitKey(1) & 0xFF == ord('q'):
        break



cap.release()
out_writer.release()
cv2.destroyAllWindows()