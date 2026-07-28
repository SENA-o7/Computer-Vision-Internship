# YOLO11 - Kuş Bakışı Kalabalık Video 

import cv2
from ultralytics import YOLO


import os
base_dir = os.path.dirname(os.path.abspath(__file__))

model_path = os.path.join(base_dir, "..", "yolo11m.pt")
model = YOLO(model_path)


video_path = os.path.join(base_dir, "crowded_people.mp4")
cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("HATA")
    exit()



total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))


# Videonun %25, %50 ve %75 noktalarındaki kareleri doğrulama amacıyla kaydedeceğim
point_1 = int(total_frames * 0.25)
point_2 = int(total_frames * 0.50)
point_3 = int(total_frames * 0.75)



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


    cv2.putText(
        frame,
        f"People: {person_count}",
        (50, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        2,
        (128, 0, 128),
        4
    )


  
    if person_count > max_people_detected:
        max_people_detected = person_count


    # Videonun belirlediğim noktalarına ulaşıldığında
    # doğrulama amacıyla ilgili kareleri kaydediyorum.
    # Böylece farklı zaman dilimlerindeki tespit sonuçlarını
    # daha sonra görsel olarak inceleyebiliyorum.

    if current_frame_idx >= point_1 and not saved_1:

        out_path = os.path.join(base_dir, "dogrulama_1_baslangic.jpg")
        cv2.imwrite(
            out_path,
            frame
        )

        print(
            f"1. Doğrulama karesi kaydedildi "
            f"(Kare: {current_frame_idx}, Sayılan: {person_count})"
        )

        saved_1 = True


    if current_frame_idx >= point_2 and not saved_2:

        out_path2 = os.path.join(base_dir, "dogrulama_2_orta.jpg")
        cv2.imwrite(
            out_path2,
            frame
        )

        print(
            f"2. Doğrulama karesi kaydedildi "
            f"(Kare: {current_frame_idx}, Sayılan: {person_count})"
        )

        saved_2 = True


    if current_frame_idx >= point_3 and not saved_3:

        out_path3 = os.path.join(base_dir, "dogrulama_3_son.jpg")
        cv2.imwrite(
            out_path3,
            frame
        )

        print(
            f"3. Doğrulama karesi kaydedildi "
            f"(Kare: {current_frame_idx}, Sayılan: {person_count})"
        )

        saved_3 = True



    frame = resize_for_screen(frame)



    cv2.imshow(
        "YOLO11 Bird's Eye Detection",
        frame
    )


    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


cap.release()
cv2.destroyAllWindows()