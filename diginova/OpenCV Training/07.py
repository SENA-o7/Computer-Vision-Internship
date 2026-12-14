import cv2
import sys
import numpy

# hangi filtrenin açık olduğunu tutmak için mod numaraları
PREVIEW  = 0  # Preview Mode: filtresiz, kameranın kendisi
BLUR     = 1  # Blurring Filter: bulanıklaştırma
FEATURES = 2  # Corner Feature Detector: köşe noktalarını bulma
CANNY    = 3  # Canny Edge Detector: kenar bulma

# köşe bulma ayarları: en fazla 500 köşe, kalite eşiği 0.2, köşeler arası en az 15 piksel, blok boyutu 9
feature_params = dict(maxCorners=500, qualityLevel=0.2, minDistance=15, blockSize=9)
# varsayılan kaynak kamera (0), argüman verirsem onu kullanıyorum
s = 0
if len(sys.argv) > 1:
    s = sys.argv[1]

# başlangıçta filtresiz modda başlıyorum
image_filter = PREVIEW
# döngüyü durdurmak için bayrak
alive = True

# pencereyi oluşturuyorum
win_name = "Camera Filters"
cv2.namedWindow(win_name, cv2.WINDOW_NORMAL)
result = None

# kamerayı açıyorum
source = cv2.VideoCapture(s)

while alive:
    # kameradan bir kare okuyorum
    has_frame, frame = source.read()
    if not has_frame:
        break

    # ayna gibi görünsün diye kareyi yatay çeviriyorum
    frame = cv2.flip(frame, 1)

    if image_filter == PREVIEW:
        # filtre yok, kareyi olduğu gibi gösteriyorum
        result = frame
    elif image_filter == CANNY:
        # Canny ile kenarları buluyorum, alt eşik 80, üst eşik 150
        result = cv2.Canny(frame, 80, 150)
    elif image_filter == BLUR:
        # 13x13'lük bir kutu filtresiyle (ortalama) bulanıklaştırıyorum
        result = cv2.blur(frame, (13, 13))
    elif image_filter == FEATURES:
        result = frame
        # köşe bulmak için kareyi griye çeviriyorum
        frame_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        # takip etmeye uygun iyi köşeleri buluyorum
        corners = cv2.goodFeaturesToTrack(frame_gray, **feature_params)
        if corners is not None:
            # her köşenin etrafına yeşil bir daire çiziyorum
            for x, y in numpy.float32(corners).reshape(-1, 2):
                # circle tam sayı koordinat istiyor, o yüzden int'e çeviriyorum
                cv2.circle(result, (int(x), int(y)), 10, (0, 255, 0), 1)

    # sonucu pencerede gösteriyorum
    cv2.imshow(win_name, result)

    # klavyeden basılan tuşa göre modu değiştiriyorum
    key = cv2.waitKey(1)
    if key == ord("Q") or key == ord("q") or key == 27:
        # Q ya da ESC: çıkış
        alive = False
    elif key == ord("C") or key == ord("c"):
        # C: Canny kenar bulma
        image_filter = CANNY
    elif key == ord("B") or key == ord("b"):
        # B: bulanıklaştırma
        image_filter = BLUR
    elif key == ord("F") or key == ord("f"):
        # F: köşe noktaları
        image_filter = FEATURES
    elif key == ord("P") or key == ord("p"):
        # P: filtresiz önizleme
        image_filter = PREVIEW

# kamerayı bırakıp pencereyi kapatıyorum
source.release()
cv2.destroyWindow(win_name)
