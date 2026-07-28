# YOLO11 - Kuş Bakışı Kalabalık Video 

import cv2
from ultralytics import YOLO


# Projem için YOLO11 Medium modelini yüklüyorum
model = YOLO("yolo11m.pt")


# Üzerinde tespit yapacağım videoyu açıyorum
cap = cv2.VideoCapture("crowded_people.mp4")

if not cap.isOpened():
    print("HATA")
    exit()


# Videonun toplam kare sayısını alıyorum
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))


# Videonun %25, %50 ve %75 noktalarındaki kareleri doğrulama amacıyla kaydedeceğim
point_1 = int(total_frames * 0.25)
point_2 = int(total_frames * 0.50)
point_3 = int(total_frames * 0.75)


# Aynı karenin birden fazla kez kaydedilmesini önlemek için kontrol değişkenleri oluşturuyorum
saved_1 = False
saved_2 = False
saved_3 = False


current_frame_idx = 0
max_people_detected = 0


print("=" * 45)
print("VİDEO VE KAYIT NOKTASI BİLGİLERİ")
print("=" * 45)
print(f"Toplam Kare Sayısı : {total_frames}")
print(f"1. Kayıt Noktası   : {point_1}. kare")
print(f"2. Kayıt Noktası   : {point_2}. kare")
print(f"3. Kayıt Noktası   : {point_3}. kare")
print("=" * 45)


# Büyük çözünürlüklü videoların ekrana sığması için yeniden boyutlandırıyorum
def resize_for_screen(frame):

    max_width = 1200
    max_height = 1400

    h, w = frame.shape[:2]

    if w > max_width:
        scale = max_width / w
        new_w = int(w * scale)
        new_h = int(h * scale)
        frame = cv2.resize(frame, (new_w, new_h))

        h, w = frame.shape[:2]

    if h > max_height:
        scale = max_height / h
        new_w = int(w * scale)
        new_h = int(h * scale)
        frame = cv2.resize(frame, (new_w, new_h))

    return frame


# Videoyu kare kare okuyup analiz etmeye başlıyorum
while True:

    ret, frame = cap.read()

    if not ret:
        break

    current_frame_idx += 1


    # YOLO modelimi güncel kare üzerinde çalıştırıyorum.
    # Kuş bakışı görüntülerde insanlar oldukça küçük göründüğü için
    # uzak mesafedeki kişileri daha doğru tespit edebilmek amacıyla
    # giriş çözünürlüğünü (imgsz) artırıyorum.
    #
    # Aynı nedenle güven eşiğini biraz daha düşük tutarak
    # küçük insan nesnelerinin gözden kaçmasını azaltıyorum.
    results = model(
        frame,
        conf=0.25,
        iou=0.50,
        imgsz=1056
    )


    person_count = 0


    # Modelden dönen kutuları döngüye alıp işliyorum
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
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (6, 29, 255),
                    2
                )

                # Sınıf ismi ve doğruluk skorunu içeren etiket metnini oluşturuyorum
                label = f"P {confidence:.2f}"

                cv2.putText(
                    frame,
                    label,
                    (x1, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (6, 29, 255),
                    1
                )


    # Güncel karedeki toplam kişi sayısını sol üst köşeye yazdırıyorum
    cv2.putText(
        frame,
        f"People: {person_count}",
        (50, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        2,
        (128, 0, 128),
        4
    )


    # Video boyunca tespit ettiğim en yüksek kişi sayısını güncelliyorum
    if person_count > max_people_detected:
        max_people_detected = person_count


    # Videonun belirlediğim noktalarına ulaşıldığında
    # doğrulama amacıyla ilgili kareleri kaydediyorum.
    # Böylece farklı zaman dilimlerindeki tespit sonuçlarını
    # daha sonra görsel olarak inceleyebiliyorum.

    if current_frame_idx >= point_1 and not saved_1:

        cv2.imwrite(
            "dogrulama_1_baslangic.jpg",
            frame
        )

        print(
            f"1. Doğrulama karesi kaydedildi "
            f"(Kare: {current_frame_idx}, Sayılan: {person_count})"
        )

        saved_1 = True


    if current_frame_idx >= point_2 and not saved_2:

        cv2.imwrite(
            "dogrulama_2_orta.jpg",
            frame
        )

        print(
            f"2. Doğrulama karesi kaydedildi "
            f"(Kare: {current_frame_idx}, Sayılan: {person_count})"
        )

        saved_2 = True


    if current_frame_idx >= point_3 and not saved_3:

        cv2.imwrite(
            "dogrulama_3_son.jpg",
            frame
        )

        print(
            f"3. Doğrulama karesi kaydedildi "
            f"(Kare: {current_frame_idx}, Sayılan: {person_count})"
        )

        saved_3 = True


    # Görüntüyü monitöre sığdırıyorum
    frame = resize_for_screen(frame)


    # Sonucu ekranda gösteriyorum
    cv2.imshow(
        "YOLO11 Bird's Eye Detection",
        frame
    )


    # q tuşuna basıldığında programı sonlandırıyorum
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


cap.release()
cv2.destroyAllWindows()