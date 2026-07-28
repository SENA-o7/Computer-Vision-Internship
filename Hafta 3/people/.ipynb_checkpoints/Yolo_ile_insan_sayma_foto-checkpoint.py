# YOLO11 - Resimde İnsan Tespiti ve Vurgulu Görselleştirme Projem
import cv2
from ultralytics import YOLO


#  Projem için YOLOv11 Medium modelini yüklüyorum
model = YOLO("yolo11m.pt")


#  Üzerinde tespit yapacağım test görselini okuyorum
image_path = "people.jpg"
image = cv2.imread(image_path)

if image is None:
    print("HATA")
    exit()


#  YOLO modelimi çalıştırıp tahminleri alıyorum
# Yanlış tespitleri engellemek ve m yanlış veya tekrarlı  kutuları temizlemek için eşiklerimi tanımlıyorum.
results = model(image, conf=0.40, iou=0.45)

person_count = 0


#  Modelden dönen kutuları döngüye alıp işliyorum
for result in results:
    for box in result.boxes:
        class_id = int(box.cls[0])
        confidence = float(box.conf[0])

        # Sadece insan sınıfını (Class ID: 0) filtreliyorum
        if class_id == 0:
            person_count += 1

            # Dikdörtgen için XYXY koordinatlarını alıyorum
            x1, y1, x2, y2 = map(int, box.xyxy[0])

           
            cv2.rectangle(
                image,
                (x1, y1),
                (x2, y2),
                (128, 0, 128),  # Mor renk (BGR)
                12             
            )

            # Sınıf ismi ve doğruluk skorunu içeren etiket metnini oluşturuyorum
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
# Sayacın okunabilirliğini maksimuma çıkarmak için kalınlığı %50 artırarak 5 piksel yapıyorum.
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