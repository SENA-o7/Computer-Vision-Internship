import cv2
import sys

# varsayılan kaynak 0, yani bilgisayarın kendi kamerası
s = 0
# komut satırında bir argüman verdiysem (ör. video dosyası ya da başka kamera) onu kullanıyorum
if len(sys.argv) > 1:
    s = sys.argv[1]

# kaynaktan görüntü okumak için VideoCapture nesnesi oluşturuyorum
source = cv2.VideoCapture(s)

# görüntüyü göstereceğim pencerenin adı
win_name = 'Camera Preview'
# WINDOW_NORMAL ile pencerenin boyutunu elle değiştirebiliyorum
cv2.namedWindow(win_name, cv2.WINDOW_NORMAL)

# ESC (27) tuşuna basılana kadar döngü devam ediyor, waitKey(1) her karede 1 ms bekliyor
while cv2.waitKey(1) != 27: # Escape
    # kameradan bir kare (frame) okuyorum, has_frame okuma başarılı mı onu söylüyor
    has_frame, frame = source.read()
    # kare gelmediyse döngüden çıkıyorum
    if not has_frame:
        break
    # kareyi pencerede gösteriyorum
    cv2.imshow(win_name, frame)

# kamerayı serbest bırakıyorum
source.release()
# pencereyi kapatıyorum
cv2.destroyWindow(win_name)
