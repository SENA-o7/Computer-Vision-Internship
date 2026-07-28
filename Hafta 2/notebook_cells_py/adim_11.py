import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
import math
import mediapipe as mp
import time
from scipy.signal import find_peaks

"""
Ben squat hareketini analiz edebilmek için bacak eklemlerini takip ediyorum.
Kullandığım referans noktaları:
Kalça (23) -  Diz (25) -  Ayak Bileği (27)
Ben bu üç nokta arasındaki açıyı hesaplayarak squat hareketinin doğru yapılıp yapılmadığını analiz ediyorum.
"""


# Ben üç nokta arasındaki eklem açısını hesaplıyorum.
#Açının merkez noktası p2'dir (örneğin diz eklemi).
def findAngle(img, p1, p2, p3, lmList, draw=True):

    # Ben ilgili landmark noktalarının piksel koordinatlarını alıyorum.
    x1, y1 = lmList[p1][1:]
    x2, y2 = lmList[p2][1:]
    x3, y3 = lmList[p3][1:]

    # Ben iki vektör arasındaki açıyı atan2 fonksiyonu ile hesaplıyor ve sonucu dereceye çeviriyorum.
    angle = math.degrees(
        math.atan2(y3 - y2, x3 - x2) -
        math.atan2(y1 - y2, x1 - x2)
    )

    # Ben açının negatif çıkması durumunda değeri 0-360 derece aralığına taşıyorum.
    if angle < 0:
        angle += 360


    if draw:

        # Eklem noktalarını kırmızı çizgiler ile birbirine bağlıyorum.
        cv2.line(img, (x1, y1), (x2, y2), (0, 0, 255), 3)
        cv2.line(img, (x3, y3), (x2, y2), (0, 0, 255), 3)

        # Eklem noktalarını belirgin hale getirmek için içi dolu daireler çiziyorum.
        cv2.circle(img, (x1, y1), 10, (0, 255, 255), cv2.FILLED)
        cv2.circle(img, (x2, y2), 10, (0, 255, 255), cv2.FILLED)
        cv2.circle(img, (x3, y3), 10, (0, 255, 255), cv2.FILLED)

        # Eklem noktalarının çevresine ikinci bir çember ekleyerek görünürlüğü artırıyorum.
        cv2.circle(img, (x1, y1), 15, (0, 255, 255))
        cv2.circle(img, (x2, y2), 15, (0, 255, 255))
        cv2.circle(img, (x3, y3), 15, (0, 255, 255))

        #Hesapladığım açı değerini diz ekleminin yakınına yazdırıyorum.
        cv2.putText(img, str(int(angle)), (x2 - 35, y2 + 35),
            cv2.FONT_HERSHEY_PLAIN, 1.5, (180, 0, 180), 2)
    return angle


print("2. Video: Squat - Bacak/Kalça açısı ile sayma")

cap2 = cv2.VideoCapture(os.path.join(os.path.dirname(__file__), "../medya/video2.mp4"))

# MediaPipe Pose modelini ve çizim yardımcılarını başlatıyorum.
mpPose = mp.solutions.pose
pose = mpPose.Pose()
mpDraw = mp.solutions.drawing_utils

# 0 = Ayakta
# 1 = Çömelmiş
dir2 = 0

count2 = 0

while True:
    success, img = cap2.read()
    if not success:
        break

   
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    results = pose.process(imgRGB)

    #landmark koordinatlarını saklamak için boş bir liste 
    lmList = []
    if results.pose_landmarks:
        mpDraw.draw_landmarks(img,
                              results.pose_landmarks,
                              mpPose.POSE_CONNECTIONS)
        for id, lm in enumerate(results.pose_landmarks.landmark):

            h, w, _ = img.shape

            cx = int(lm.x * w)
            cy = int(lm.y * h)

            # landmarkın ID ve koordinatlarını listeye ekleniyor.
            lmList.append([id, cx, cy])
    if len(lmList) != 0:

        # Sol bacağın diz açısını 
        angle = findAngle(img, 23, 25, 27, lmList)

        # 65 derece = %0
        # 145 derece = %100
        per = np.interp(angle, (65, 145), (0, 100))

        # Kişi tamamen ayağa kalktığında hareketin yarısını tamamlanmış Kabul ediliyor.
        if per >= 99:
            if dir2 == 0:
                count2 += 0.5
                dir2 = 1

        # Kişi tamamen çömeldiğinde hareketin diğer yarısını tamamlanmış kabul ediliyor.
        if per <= 1:
            if dir2 == 1:
                count2 += 0.5
                dir2 = 0

        # Güncel squat sayısını görüntü üzerine yazılıyor.
        cv2.putText(img, f"Squat: {int(count2)}", (45, 100),
            cv2.FONT_HERSHEY_PLAIN, 3, (180, 0, 180), 3)

        # Anlık diz açısını görüntü üzerine yazılıyor.
        cv2.putText(img, f"Angle: {int(angle)}", (45, 145),
            cv2.FONT_HERSHEY_PLAIN, 2, (180, 0, 180), 2)

    cv2.imshow("Squat", img)

    if cv2.waitKey(40) & 0xFF == ord('q'):
        break

cap2.release()
cv2.destroyAllWindows()