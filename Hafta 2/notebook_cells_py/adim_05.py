import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
import math
import mediapipe as mp
import time
from scipy.signal import find_peaks

def load_cascade(cascade_name):
    """
    OpenCV'nin hazır Haar Cascade modellerini diskten güvenli bir şekilde yüklüyorum.
    """
    path = cv2.data.haarcascades + cascade_name
    cascade = cv2.CascadeClassifier(path)
    if cascade.empty():
        raise FileNotFoundError(f"Cascade dosyasını yüklenmedi: {path}")
    return cascade


def main():
    # Yüz ve gülümseme tespiti yapacak olan sınıflandırıcı modellerimi yüklüyorum
    face_cascade = load_cascade("haarcascade_frontalface_default.xml")
    smile_cascade = load_cascade(os.path.join(os.path.dirname(__file__), "../medya/haarcascade_smile.xml"))

    # Kameraya erişim
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Kamerayı aktif hale getiremedi.")


    while True:
        # Kameradan anlık kareyi okuyorum
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)

        # Görüntü üzerindeki yüzleri tespit ediyorum
        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=6,
            minSize=(80, 80)
        )

        smiling_now = False

        # Tespit ettiğim her bir yüz için döngü başlatıyorum
        for (x, y, w, h) in faces:
            # Yüzün etrafına maviye yakın tatlı bir çerçeve çiziyorum
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 200, 0), 2)

            # Gülümseme araması yapmak için sadece yüzün olduğu bölgeyi (ROI) kırpıyorum
            roi_gray = gray[y:y + h, x:x + w]
            roi_color = frame[y:y + h, x:x + w]

            # Kırptığım yüz bölgesi içerisinde gülümseme arıyorum
            smiles = smile_cascade.detectMultiScale(
                roi_gray,
                scaleFactor=1.5,
                minNeighbors=12,
                minSize=(max(25, w // 8), max(25, h // 8))
            )

            # Eğer bir gülümseme tespit ettiysem durumu güncelliyorum
            if len(smiles) > 0:
                smiling_now = True
                for (sx, sy, sw, sh) in smiles:
                    # Gülümseyen ağız bölgesini yeşil bir kutu içine alıyorum
                    cv2.rectangle(roi_color, (sx, sy), (sx + sw, sy + sh), (0, 255, 0), 2)
            

        # Ekranın sol üst köşesine yazdıracağım genel durum metnini ve rengini belirliyorum
        if smiling_now:
            status_text = "Durum: Guluyor :)"
            status_color = (0, 255, 0)
        else:
            status_text = "Durum: Gulmuyor"
            status_color = (0, 0, 255)

        # Genel durumu ana ekran üzerinde gösteriyorum
        cv2.putText(frame,status_text,(20, 40),cv2.FONT_HERSHEY_SIMPLEX, 1.0,status_color,2,cv2.LINE_AA)

        cv2.imshow("Haar Cascade - Gulumseme Tespiti", frame)
        if (cv2.waitKey(1) & 0xFF) == ord('q'):
            break

   
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
