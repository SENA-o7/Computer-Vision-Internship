import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
import math
import mediapipe as mp
import time
from scipy.signal import find_peaks

# 1. AYARLARIMI VE PARAMETRELERİMİ BELİRLİYORUM
MAIN_IMAGE_PATH = os.path.join(os.path.dirname(__file__), "../medya/cikolata.jpg")
TEMPLATE_IMAGE_PATH = os.path.join(os.path.dirname(__file__), "../medya/cikolata_kes.jpg")

TARGET_MAIN_WIDTH = 900

# Şablon eşleme için deneyeceğim ölçek aralığını tanımlıyorum (0.4 katından 1.6 katına kadar)
SCALES = np.linspace(0.4, 1.6, 25)   
TM_METHOD = cv2.TM_CCOEFF_NORMED
TM_SCORE_THRESHOLD = 0.45            # Bu eşiğin altındaki eşleşmeleri güvensiz kabul ediyorum

# Özellik noktası eşleştirme parametrelerimi ayarlıyorum
RATIO_TEST = 0.75
MIN_GOOD_MATCHES = 10
RANSAC_REPROJ_THRESH = 5.0



# 2. YARDIMCI FONKSİYONLARIMI TANIMLIYORUM
def safe_resize_keep_aspect(img, target_width):
    """
    Görsellerin orijinal en-boy oranını bozmadan, güvenli bir şekilde yeniden boyutlandırıyorum.
    """
    h, w = img.shape[:2]
    ratio = target_width / float(w)
    return cv2.resize(img, (target_width, int(h * ratio)), interpolation=cv2.INTER_AREA)

def multiscale_template_match(gray_main, gray_template, scales, method):
    """
    Şablon görselimi farklı ölçeklerde test ederek ana görsel içinde en iyi eşleşen bölgeyi arıyorum.
    """
    H, W = gray_main.shape[:2]
    tH0, tW0 = gray_template.shape[:2]

    best_score = -1.0
    best_top_left = None
    best_bottom_right = None
    best_scale = None

    for s in scales:
        tW = int(tW0 * s)
        tH = int(tH0 * s)

        # Ana görselden büyük veya çok küçük ekstrem boyutları eliyorum
        if tW < 12 or tH < 12:
            continue
        if tW >= W or tH >= H:
            continue

        # Şablonu ölçeklendiriyorum (Küçültürken AREA, büyütürken CUBIC interpolasyonu kullanıyorum)
        tpl_scaled = cv2.resize(gray_template, (tW, tH), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        res = cv2.matchTemplate(gray_main, tpl_scaled, method)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)

        # Eğer şimdiye kadarki en yüksek benzerlik skorunu bulduysam güncelliyorum
        if max_val > best_score:
            best_score = max_val
            best_top_left = max_loc
            best_bottom_right = (max_loc[0] + tW, max_loc[1] + tH)
            best_scale = s

    return best_score, best_top_left, best_bottom_right, best_scale

def feature_localization(gray_template, gray_main, color_main, detector_name="SIFT"):
    """
    SIFT veya ORB algoritmalarıyla anahtar noktaları çıkarıp, Homografi matrisiyle nesne tespiti yapıyorum.
    Görsel kirliliği önlemek için üzerine herhangi bir hata metni yazdırmıyorum!
    """
    if detector_name == "SIFT":
        detector = cv2.SIFT_create()
        norm_type = cv2.NORM_L2
    elif detector_name == "ORB":
        detector = cv2.ORB_create(nfeatures=2000, scaleFactor=1.2, nlevels=8)
        norm_type = cv2.NORM_HAMMING
    else:
        raise ValueError("Dedektör adı sadece 'SIFT' veya 'ORB' olabilir!")

    # Özellik noktalarını ve tanımlayıcılarını çıkarıyorum
    kp1, des1 = detector.detectAndCompute(gray_template, None)
    kp2, des2 = detector.detectAndCompute(gray_main, None)

    # Eğer yeterli nokta bulamadıysam orijinal ana görsel kopyasını temizce geri döndürüyorum
    if des1 is None or des2 is None or len(kp1) < 2 or len(kp2) < 2:
        return color_main.copy(), None, [], []

    # KNN (k=2) kullanarak eşleştirme yapıyorum
    bf = cv2.BFMatcher(norm_type, crossCheck=False)
    knn = bf.knnMatch(des1, des2, k=2)

    # Lowe's Ratio Test süzgecimi uyguluyorum
    good = []
    for pair in knn:
        if len(pair) < 2:
            continue
        m, n = pair
        if m.distance < RATIO_TEST * n.distance:
            good.append(m)

    result_img = color_main.copy()

    # Eğer belirlediğim limitten daha az eşleşme varsa görseli temizce döndürüyorum
    if len(good) < MIN_GOOD_MATCHES:
        return result_img, None, kp1, kp2

    # Noktaların koordinatlarını numpy matrisine dönüştürüyorum
    src_pts = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst_pts = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)

    # RANSAC algoritmasıyla Homografi matrisini hesaplayıp hatalı eşleşmeleri temizliyorum
    H, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, RANSAC_REPROJ_THRESH)

    if H is None or mask is None:
        return result_img, None, kp1, kp2

    # RANSAC süzgecinden başarıyla geçen (inlier) nokta sayısını buluyorum
    inliers = int(mask.ravel().sum())
    if inliers < MIN_GOOD_MATCHES:
        return result_img, H, kp1, kp2

    # Şablonun köşe koordinatlarını belirleyip Homografi matrisiyle ana görsele yansıtıyorum
    hT, wT = gray_template.shape[:2]
    corners = np.float32([[0, 0], [wT - 1, 0], [wT - 1, hT - 1], [0, hT - 1]]).reshape(-1, 1, 2)
    projected = cv2.perspectiveTransform(corners, H)

    # Ana görsel üzerinde tespit ettiğim bölgeyi YEŞİL çokgen çizgilerle çiziyorum
    cv2.polylines(result_img, [np.int32(projected)], True, (0, 255, 0), 3, cv2.LINE_AA)

    return result_img, H, kp1, kp2

def draw_match_panel(template_color, main_color, detector_name="SIFT"):
    """
    Eşleşmeleri gösteren paneli hazırlıyorum. RANSAC maskesini kullanarak 
    sağa sola saçılan hatalı çizgileri (outliers) tamamen temizliyorum!
    """
    if detector_name == "SIFT":
        detector = cv2.SIFT_create()
        norm_type = cv2.NORM_L2
        ratio_thresh = RATIO_TEST
    else:
        detector = cv2.ORB_create(nfeatures=2000, scaleFactor=1.2, nlevels=8)
        norm_type = cv2.NORM_HAMMING
        ratio_thresh = 0.85  # ORB için eşik değerini biraz daha esnek tutuyorum

    gray_t = cv2.cvtColor(template_color, cv2.COLOR_BGR2GRAY)
    gray_m = cv2.cvtColor(main_color, cv2.COLOR_BGR2GRAY)

    kp1, des1 = detector.detectAndCompute(gray_t, None)
    kp2, des2 = detector.detectAndCompute(gray_m, None)

    if des1 is None or des2 is None:
        # Eğer tanımlayıcı yoksa temiz bir siyah panel döndürüyorum
        return np.zeros((400, 800, 3), dtype=np.uint8)

    bf = cv2.BFMatcher(norm_type)
    knn = bf.knnMatch(des1, des2, k=2)

    # Ratio test uygulayarak ilk elemeyi yapıyorum
    good = []
    for pair in knn:
        if len(pair) < 2:
            continue
        m, n = pair
        if m.distance < ratio_thresh * n.distance:
            good.append(m)

    # RANSAC doğrulamasını panele uygulayarak kirli çizgileri yok ediyorum
    if len(good) >= 4:
        src_pts = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
        dst_pts = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
        
        _, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, RANSAC_REPROJ_THRESH)
        
        if mask is not None:
            # Sadece maske değeri 1 olan (RANSAC onaylı) kararlı noktaları çizim için saklıyorum
            matches_mask = mask.ravel().tolist()
            inlier_matches = [good[i] for i in range(len(good)) if matches_mask[i] == 1]
            
            # En iyi 40 eşleşmeyi sıralayarak çizdiriyorum
            inlier_matches = sorted(inlier_matches, key=lambda x: x.distance)[:40]
            match_img = cv2.drawMatches(template_color, kp1, main_color, kp2, inlier_matches, None,
                                        flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS)
            return match_img

    # Eşleşme sayısı 4'ten azsa veya RANSAC başarısız olduysa standart eşleşmeleri gösteriyorum
    good = sorted(good, key=lambda x: x.distance)[:40]
    match_img = cv2.drawMatches(template_color, kp1, main_color, kp2, good, None,
                                flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS)
    return match_img



# 3. ANA AKIŞI BAŞLATIYORUM
img_main = cv2.imread(MAIN_IMAGE_PATH)
img_template = cv2.imread(TEMPLATE_IMAGE_PATH)

if img_main is None or img_template is None:
    raise FileNotFoundError("Görsel okunamadı!")

# Ana görseli en-boy oranını koruyarak hedeflediğim genişliğe getiriyorum
img_main = safe_resize_keep_aspect(img_main, TARGET_MAIN_WIDTH)

gray_main = cv2.cvtColor(img_main, cv2.COLOR_BGR2GRAY)
gray_template = cv2.cvtColor(img_template, cv2.COLOR_BGR2GRAY)

# ---- ADIM 1: Çoklu Ölçekli Şablon Eşleme (Multi-scale Template Matching) ----
tm_vis = img_main.copy()
best_score, tl, br, best_scale = multiscale_template_match(gray_main, gray_template, SCALES, TM_METHOD)

if tl is not None:
    # Eşik değerine göre kutu rengini yeşil (başarılı) veya kırmızı (riskli) yapıyorum
    color = (0, 255, 0) if best_score >= TM_SCORE_THRESHOLD else (0, 0, 255)
    cv2.rectangle(tm_vis, tl, br, color, 3)
else:
    # Başarısız olursa herhangi bir kırmızı yazı yazdırmadan doğrudan devam ediyorum
    pass

# ---- ADIM 2: ORB ile Nesne Lokalizasyonu ve Eşleştirme Paneli ----
orb_vis, _, _, _ = feature_localization(gray_template, gray_main, img_main, detector_name="ORB")
orb_match_panel = draw_match_panel(img_template, img_main, detector_name="ORB")

# ---- ADIM 3: SIFT ile Nesne Lokalizasyonu ve Eşleştirme Paneli ----
sift_vis, _, _, _ = feature_localization(gray_template, gray_main, img_main, detector_name="SIFT")
sift_match_panel = draw_match_panel(img_template, img_main, detector_name="SIFT")



# 4. MATPLOTLIB İLE GÖRSELLEŞTİRİYORUM
# OpenCV renk formatı BGR olduğu için çizimleri yapmadan önce RGB'ye dönüştürüyorum
tm_vis_rgb = cv2.cvtColor(tm_vis, cv2.COLOR_BGR2RGB)
orb_vis_rgb = cv2.cvtColor(orb_vis, cv2.COLOR_BGR2RGB)
orb_match_rgb = cv2.cvtColor(orb_match_panel, cv2.COLOR_BGR2RGB)
sift_vis_rgb = cv2.cvtColor(sift_vis, cv2.COLOR_BGR2RGB)
sift_match_rgb = cv2.cvtColor(sift_match_panel, cv2.COLOR_BGR2RGB)

# 3 satır ve 2 sütundan oluşan geniş bir figür hazırlıyorum
plt.figure(figsize=(20, 15))

# --- Sol Üst: Multi-Scale Template Matching Sonucu ---
plt.subplot(3, 2, 1)
plt.imshow(tm_vis_rgb)
plt.title("1) Multi-Scale Template Matching", fontsize=14, fontweight='bold')
plt.axis("off")

# --- Sağ Üst: Orijinal Şablon ---
plt.subplot(3, 2, 2)
template_rgb = cv2.cvtColor(img_template, cv2.COLOR_BGR2RGB)
plt.imshow(template_rgb)
plt.title("Orijinal Sablon (cikolata_kes.jpg)", fontsize=14, fontweight='bold')
plt.axis("off")

# --- Sol Orta: ORB - Nesne Lokalizasyonu ---
plt.subplot(3, 2, 3)
plt.imshow(orb_vis_rgb)
plt.title("2) ORB - Nesne Lokalizasyonu (RANSAC)", fontsize=14, fontweight='bold')
plt.axis("off")

# --- Sağ Orta: ORB - Kararlı Eşleştirme Paneli ---
plt.subplot(3, 2, 4)
plt.imshow(orb_match_rgb)
plt.title("3) ORB - Temizlenmis Eslestirme Paneli", fontsize=14, fontweight='bold')
plt.axis("off")

# --- Sol Alt: SIFT - Nesne Lokalizasyonu ---
plt.subplot(3, 2, 5)
plt.imshow(sift_vis_rgb)
plt.title("4) SIFT - Nesne Lokalizasyonu (RANSAC)", fontsize=14, fontweight='bold')
plt.axis("off")

# --- Sağ Alt: SIFT - Kararlı Eşleştirme Paneli ---
plt.subplot(3, 2, 6)
plt.imshow(sift_match_rgb)
plt.title("5) SIFT - Temizlenmis Eslestirme Paneli", fontsize=14, fontweight='bold')
plt.axis("off")

# Yerleşimi daraltıp ekranı tertemiz gösteriyorum
plt.tight_layout()
plt.show()