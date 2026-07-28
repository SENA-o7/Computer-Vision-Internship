# YOLO11 - Resimde İnsan Tespiti ve Vurgulu Görselleştirme Projem
import cv2
from ultralytics import YOLO


import os

base_dir = os.path.dirname(os.path.abspath(__file__))
#  Projem için YOLOv11 Medium modelini yüklüyorum
model_path = os.path.join(base_dir, "..", "yolo11m.pt")
model = YOLO(model_path)

#  Üzerinde tespit yapacağım test görselini okuyorum
image_path = os.path.join(base_dir, "people.jpg")
image = cv2.imread(image_path)

if image is None:
    print("HATA")
    exit()


#  YOLO modelimi çalıştırıp tahminleri alıyorum
# Yanlış tespitleri engellemek ve m yanlış veya tekrarlı  kutuları temizlemek için eşiklerimi tanımlıyorum.
results = model(image, conf=0.40, iou=0.45)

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
                image,
                (x1, y1),
                (x2, y2),
                (128, 0, 128),  # Mor renk (BGR)
                12             
            )

          
            label = f"Person {confidence:.2f}"
            
            
            cv2.putText(
                image,
                label,
                (x1, y1 - 12),  # Kutunun biraz daha yukarısına taşıdım ki kalın çizgilerle çakışmasın
                cv2.FONT_HERSHEY_SIMPLEX,
                1.6,            # Yazı boyutu
                (128, 0, 128),  # Mor renk
                6               # yazı kalınlığı
            )


#  Görselin sol üst köşesine toplam kişi sayısını basıyorum
cv2.putText(
    image,
    f"People: {person_count}",
    (20, 50),
    cv2.FONT_HERSHEY_SIMPLEX,
    2,               #yazı boyutu
    (0, 0, 255),    # Kırmızı renk
    12              # yazı kalınlığı
)


#  Büyük çözünürlüklü resimlerin ekrana sığması için yeniden boyutlandırıyorum
max_width = 1200
h, w = image.shape[:2]

if w > max_width:
    scale = max_width / w
    new_w = int(w * scale)
    new_h = int(h * scale)
    image = cv2.resize(image, (new_w, new_h))



cv2.imshow("YOLO11 Person Detection", image)
cv2.waitKey(0)
cv2.destroyAllWindows()