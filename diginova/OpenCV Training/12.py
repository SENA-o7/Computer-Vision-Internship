import cv2
import sys

# varsayılan kaynak kamera (0), argüman verirsem onu kullanıyorum
s = 0
if len(sys.argv) > 1:
    s = sys.argv[1]

# kamerayı açıyorum
source = cv2.VideoCapture(s)

# pencereyi oluşturuyorum
win_name = "Camera Preview"
cv2.namedWindow(win_name, cv2.WINDOW_NORMAL)

# önceden eğitilmiş yüz tespit modelini (Caffe) okuyorum: mimari (.prototxt) + ağırlıklar (.caffemodel)
net = cv2.dnn.readNetFromCaffe("deploy.prototxt", "res10_300x300_ssd_iter_140000_fp16.caffemodel")
# modelin parametreleri
# model 300x300 giriş bekliyor
in_width = 300
in_height = 300
# eğitimde kullanılan ortalama değerler (B, G, R), her pikselden çıkarılıyor
mean = [104, 117, 123]
# güven skoru 0.7'den büyükse yüz sayıyorum
conf_threshold = 0.7

# ESC'ye basılana kadar devam ediyorum
while cv2.waitKey(1) != 27:
    # kameradan bir kare okuyorum
    has_frame, frame = source.read()
    if not has_frame:
        break
    # ayna gibi görünsün diye yatay çeviriyorum
    frame = cv2.flip(frame, 1)
    # karenin yüksekliği ve genişliği, kutuları piksele çevirirken lazım
    frame_height = frame.shape[0]
    frame_width = frame.shape[1]

    # kareden 4 boyutlu bir blob yapıyorum: 300x300'e küçültüp ortalamayı çıkarıyorum
    # model BGR ile eğitildiği için swapRB=False, kırpma yok
    blob = cv2.dnn.blobFromImage(frame, 1.0, (in_width, in_height), mean, swapRB=False, crop=False)
    # blob'u modele verip tahmini yapıyorum
    net.setInput(blob)
    detections = net.forward()

    # bulunan her tespit için
    for i in range(detections.shape[2]):
        # tespitin güven skoru
        confidence = detections[0, 0, i, 2]
        if confidence > conf_threshold:
            # koordinatlar 0-1 arası, karenin boyutuyla çarpıp piksele çeviriyorum
            x_left_bottom = int(detections[0, 0, i, 3] * frame_width)
            y_left_bottom = int(detections[0, 0, i, 4] * frame_height)
            x_right_top = int(detections[0, 0, i, 5] * frame_width)
            y_right_top = int(detections[0, 0, i, 6] * frame_height)

            # yüzün etrafına yeşil bir kutu çiziyorum
            cv2.rectangle(frame, (x_left_bottom, y_left_bottom), (x_right_top, y_right_top), (0, 255, 0))
            # güven skorunu yazı olarak hazırlıyorum
            label = "Confidence: %.4f" % confidence
            # yazının kaplayacağı alanı öğreniyorum
            label_size, base_line = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)

            # yazı okunsun diye arkasına beyaz, içi dolu bir dikdörtgen çiziyorum
            cv2.rectangle(
                frame,
                (x_left_bottom, y_left_bottom - label_size[1]),
                (x_left_bottom + label_size[0], y_left_bottom + base_line),
                (255, 255, 255),
                cv2.FILLED,
            )
            # skoru siyah yazıyla yazıyorum
            cv2.putText(frame, label, (x_left_bottom, y_left_bottom), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0))

    # modelin bu karede ne kadar sürede tahmin yaptığını hesaplıyorum
    t, _ = net.getPerfProfile()
    label = "Inference time: %.2f ms" % (t * 1000.0 / cv2.getTickFrequency())
    # süreyi sol üst köşeye yazıyorum
    cv2.putText(frame, label, (0, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0))
    # kareyi gösteriyorum
    cv2.imshow(win_name, frame)

# kamerayı bırakıp pencereyi kapatıyorum
source.release()
cv2.destroyWindow(win_name)
