import cv2
import time
from ultralytics import YOLO


model = YOLO("yolo11m.pt")

# Takip edilecek nesne sınıf ID listesi (şişe, kupa, klavye, fare, kitap, makas).
hedef_sinif_idleri = [39, 41, 64, 65, 73, 76]


sinif_isimleri = {
    39: "Sise",
    41: "Kupa Bardak",
    64: "Klavye",
    65: "Fare",
    73: "Kitap",
    76: "Makas"
}

toplam_kare_sayisi = 0


kamera = cv2.VideoCapture(0)

# Kamera çözünürlüğü HD (1280x720) olarak ayarlanıyor.
kamera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
kamera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# Video kayıt ayarları yapılıyor.
video_kodlayici = cv2.VideoWriter_fourcc(*'mp4v')
video_kaydedici = cv2.VideoWriter(
    "gunluk_nesne_tespiti.mp4",
    video_kodlayici,
    20,  # FPS değeri
    (1280, 720)
)

onceki_zaman = time.time()

while True:
    kare_okundu, kare = kamera.read()
    if not kare_okundu:
        print("Kameradan görüntü alınamıyor")
        break

    toplam_kare_sayisi += 1

    # Sadece belirlenen hedef sınıflar için tahmin üretiliyor.
    tahmin_sonuclari = model(kare, classes=hedef_sinif_idleri, verbose=False, conf=0.30)

    for sonuc in tahmin_sonuclari:
        for kutu in sonuc.boxes:
            sinif_id = int(kutu.cls[0])
            guven_skoru = float(kutu.conf[0])
            x1, y1, x2, y2 = map(int, kutu.xyxy[0])

            sinif_adi = sinif_isimleri.get(sinif_id, "Bilinmeyen Nesne")

            # Nesne etrafına sınırlayıcı kutu çiziliyor.
            cv2.rectangle(kare, (x1, y1), (x2, y2), (0, 255, 0), 2)

            # Bilgi etiketi .
            etiket = f"{sinif_adi} %{int(guven_skoru * 100)}"
            
            # Etiket arka planı çiziliyor.
            (yazi_genislik, yazi_yukseklik), _ = cv2.getTextSize(etiket, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(kare, (x1, y1 - 25), (x1 + yazi_genislik, y1), (0, 255, 0), -1)
            
            # Etiket 
            cv2.putText(
                kare, etiket, (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA
            )


    video_kaydedici.write(kare)

    cv2.imshow("Gunluk Nesne Tespiti Modulu", kare)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

kamera.release()
video_kaydedici.release()
cv2.destroyAllWindows()