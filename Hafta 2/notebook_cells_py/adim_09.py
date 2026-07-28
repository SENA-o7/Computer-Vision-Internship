import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
import math
import mediapipe as mp
import time
from scipy.signal import find_peaks

VIDEO_DOSYASI = os.path.join(os.path.dirname(__file__), "../medya/kosan_at.mp4")

# 1.ROI sınır yüzdelerimi ve geyik rengi için HSV sınırlarımı belirliyorum
REFERANSLAR = {
    'roi_ust_yuzde': 32,
    'roi_alt_yuzde': 34,
    'lower_color': [3, 70, 48],
    'upper_color': [18, 255, 255]
}


# 2. YARDIMCI FONKSİYONLARIMI TANIMLIYORUM
def ideal_ekran_boyutu_hesapla(video_path, max_yukseklik=600, max_genislik=1000):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f"Video dosyasını açamadım: {video_path}")

    gercek_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    gercek_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()

    # Ekran sınırlarına göre ölçekleme oranımı belirliyorum
    oran = min(max_yukseklik / gercek_h, max_genislik / gercek_w)
    ideal_w = max(1, int(gercek_w * oran))
    ideal_h = max(1, int(gercek_h * oran))
    return (ideal_w, ideal_h)


# Atı arka plandan ayırabilmek için kontrast iyileştirme ve renk tabanlı maskeleme yapıyorum.
def maske_uret(cropped_bgr, ayarlar, clahe):
  
    # Görüntüyü LAB renk uzayına geçirip CLAHE ile yerel parlaklığı (L kanalı) optimize ediyorum
    lab = cv2.cvtColor(cropped_bgr, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    l_eq = clahe.apply(l)
    enhanced = cv2.cvtColor(cv2.merge((l_eq, a, b)), cv2.COLOR_LAB2BGR)

    # Atların rengine odaklanabilmek için HSV renk uzayında filtreleme yapıyorum
    hsv = cv2.cvtColor(enhanced, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, np.array(ayarlar['lower_color']), np.array(ayarlar['upper_color']))

    # Morfolojik işlemlerle gürültüleri temizleyip Atın vücudunu tek bir bütün blob haline getiriyorum
    k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k_open, iterations=1)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k_close, iterations=2)

    return mask


# Videoyu baştan sona oynatmadan tarayarak hareketlilik verilerini topluyorum ve yoğunluk haritasını üretiyorum.
def otomatik_analiz(video_path, ayarlar):
    cap = cv2.VideoCapture(video_path)
    log_frames, log_activity = [], []
    heatmap = None
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

    frame_count = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        frame_count += 1
        h, w = frame.shape[:2]

        # İlgi alanımı (ROI) dikeyde üstten ve alttan keserek sadece Atların geçtiği yola odaklanıyorum
        crop_u = int(h * (ayarlar['roi_ust_yuzde'] / 100.0))
        crop_a = int(h * (ayarlar['roi_alt_yuzde'] / 100.0))
        if crop_u + crop_a >= h:
            break

        cropped = frame[crop_u: h - crop_a, :]

        # Yoğunluk haritam (heatmap) için boş bir matris başlatıyorum
        if heatmap is None:
            heatmap = np.zeros(cropped.shape[:2], dtype=np.float32)

        mask = maske_uret(cropped, ayarlar, clahe)

        # Kararlılığı artırmak için aktiviteyi beyaz piksel yerine anlamlı konturların alanlarının toplamıyla ölçüyorum
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        toplam_alan = sum(cv2.contourArea(c) for c in contours if cv2.contourArea(c) > 120)

        log_frames.append(frame_count)
        log_activity.append(toplam_alan)
        heatmap += (mask > 0).astype(np.float32)

    cap.release()

    # Sinyal gürültülerini ve ani sıçrama hatalarını azaltmak için aktivite listeme yumuşatma filtresi uyguluyorum
    if len(log_activity) >= 7:
        kernel = np.ones(7, dtype=np.float32) / 7.0
        log_activity = np.convolve(log_activity, kernel, mode='same')

    return log_frames, log_activity, heatmap


# Elde ettiğim hareketlilik Atların ve geçiş yapan Atın sayısını Matplotlib ile ekrana çizdiriyorum.
def grafikleri_cizdir(frames, activity, heatmap, min_height=1000, min_dist=12):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    # Aktivite sinyali üzerindeki tepe noktalarını (peaks) bularak kaç At geçtiğini hesaplıyorum
    activity_np = np.array(activity, dtype=np.float32)
    peaks, _ = find_peaks(activity_np, height=min_height, distance=min_dist)
    sayi = len(peaks)

    # Sol panele hareketlilik dalga grafiğimi ve tespit edilen Atları çizdiriyorum
    ax1.plot(frames, activity_np, color='blue', alpha=0.7, label='Hareketlilik')
    if len(peaks) > 0:
        ax1.plot(np.array(frames)[peaks], activity_np[peaks], "X", color='red', markersize=9, label=f'Sayim: {sayi}')
    ax1.set_title(f'At Gecis Analizim (Toplam Sayim: {sayi})', fontweight='bold')
    ax1.set_xlabel('Kare (Frame)')
    ax1.set_ylabel('Aktivite Yogunlugu (Toplam Alan)')
    ax1.grid(True, alpha=0.3)
    ax1.legend()

    # Sağ panele hareket yoğunluk haritasını (Heatmap) renklendirerek yerleştiriyorum
    heatmap_norm = cv2.normalize(heatmap, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    heatmap_renkli = cv2.applyColorMap(heatmap_norm, cv2.COLORMAP_JET)
    ax2.imshow(cv2.cvtColor(heatmap_renkli, cv2.COLOR_BGR2RGB))
    ax2.set_title('Hareket Yogunlugu Analizim (Heatmap)', fontweight='bold')
    ax2.axis('off')

    plt.tight_layout()
    plt.show()


def videoyu_izle(video_path, ayarlar, hedef_boyut):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f"Video acilamadi: {video_path}")

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

    # Orijinal video hızını yakalamak için dinamik bekleme süresini (delay_ms) hesaplıyorum
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps == 0 or np.isnan(fps): fps = 30
    delay_ms = max(1, int(1000 / fps))

    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    crop_u = int(height * (ayarlar['roi_ust_yuzde'] / 100.0))
    crop_a = int(height * (ayarlar['roi_alt_yuzde'] / 100.0))


    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        display_frame = frame.copy()
        cropped = frame[crop_u: height - crop_a, :]

        mask = maske_uret(cropped, ayarlar, clahe)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Konturları büyüklüklerine göre sıralıyorum ki en büyük (en yakın) objelere öncelik verebileyim
        contours = sorted(contours, key=cv2.contourArea, reverse=True)

        cizilen = 0
        for contour in contours:
            alan = cv2.contourArea(contour)
            if alan < 180:
                continue

            # Tespit edilen konturun etrafına sınırlayıcı kutu yerleştiriyorum
            x, y, w, h = cv2.boundingRect(contour)

            # Çok yatay/çok ince gürültüleri eliyorum
            if h < 20 or w < 20:
                continue

            # ROI kesimini hesaba katarak gerçek koordinatlara göre kutuyu çizdirip "At" etiketini basıyorum
            gercek_y = y + crop_u
            cv2.rectangle(display_frame, (x, gercek_y), (x + w, gercek_y + h), (0, 165, 255), 3)
            cv2.putText(display_frame, "At", (x, max(20, gercek_y - 8)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2, cv2.LINE_AA)
            cizilen += 1


        # Görseli ekranıma sığacak ideal boyuta ölçekleyip penceremde oynatıyorum
        final_view = cv2.resize(display_frame, hedef_boyut, interpolation=cv2.INTER_AREA)
        cv2.imshow("At Analiz Ekranim", final_view)

        # waitKey parametresini dinamik hesapladığım 'delay_ms' değeriyle güncel tutuyorum
        if cv2.waitKey(delay_ms) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


# 3. SÜRECİ TETİKLİYORUM
if __name__ == "__main__":
    IDEAL_BOYUT = ideal_ekran_boyutu_hesapla(VIDEO_DOSYASI)

    if IDEAL_BOYUT is not None:
        print(" Arka planda video akisindaki hareketlilik verileri toplanıyor.")
        f, a, isih = otomatik_analiz(VIDEO_DOSYASI, REFERANSLAR)

        print(" Gecis sayilarini hesaplayip Matplotlib uzerinde raporluyorum.")
        grafikleri_cizdir(f, a, isih, min_height=1200, min_dist=14)

        print(" Gercek zamanli isaretlenmis video onizlemesi baslatildi.")
        videoyu_izle(VIDEO_DOSYASI, REFERANSLAR, IDEAL_BOYUT)
        print("Islemi basariyla tamamlandi.")
