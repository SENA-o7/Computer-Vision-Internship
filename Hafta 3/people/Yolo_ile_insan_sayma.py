# YOLO11 - Videoda Anlık İnsan Tespiti Projem

import cv2
from ultralytics import YOLO


import os

base_dir = os.path.dirname(os.path.abspath(__file__))
# Projem için YOLO11 Medium modelini yüklüyorum
model_path = os.path.join(base_dir, "..", "yolo11m.pt")
model = YOLO(model_path)


# Üzerinde tespit yapacağım video dosyasını açıyorum
video_path = os.path.join(base_dir, "people.mp4")
cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("HATA")
    exit()


# Videonun teknik bilgilerini alıp ekrana yazdırıyorum
video_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
video_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
video_fps = cap.get(cv2.CAP_PROP_FPS)

print("=" * 45)
print("İŞLENECEK VİDEO BİLGİLERİ")
print("=" * 45)
print(f"Genişlik : {video_width} piksel")
print(f"Yükseklik: {video_height} piksel")
print(f"FPS      : {video_fps}")
print("=" * 45)


# Büyük çözünürlüklü karelerin ekrana sığması için yeniden boyutlandırma yapıyorum
def resize_for_screen(frame):
    max_width = 1400

    h, w = frame.shape[:2]

    if w > max_width:
        scale = max_width / w
        new_w = int(w * scale)
        new_h = int(h * scale)
        frame = cv2.resize(frame, (new_w, new_h))

    return frame


while True:

    ret, frame = cap.read()

    if not ret:
        break


    # YOLO modelimi güncel kare üzerinde çalıştırıyorum
    # Yanlış tespitleri azaltmak ve üst üste gelen kutuları temizlemek için eşiklerimi belirliyorum.
    results = model(frame, conf=0.50, iou=0.45)

    person_count = 0


    
    for result in results:
        for box in result.boxes:

            class_id = int(box.cls[0])
            confidence = float(box.conf[0])

            # Sadece insan sınıfını (Class ID: 0) filtreliyorum
            if class_id == 0:

                person_count += 1

                
                x1, y1, x2, y2 = map(int, box.xyxy[0])

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (6, 29, 255),
                    2
                )

              
                label = f"Person {confidence:.2f}"

                cv2.putText(
                    frame,
                    label,
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.2,
                    (6, 29, 255),
                    2
                )


    # toplam kişi sayısı
    cv2.putText(
        frame,
        f"People: {person_count}",
        (120, 120),
        cv2.FONT_HERSHEY_SIMPLEX,
        3,
        (128, 0, 128),
        6
    )


 
    frame = resize_for_screen(frame)


 
    cv2.imshow("YOLO11 Person Detection", frame)


    if cv2.waitKey(1) == ord("q"):
        break


cap.release()
cv2.destroyAllWindows()