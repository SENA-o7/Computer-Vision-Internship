"""
Çiçek Büyütme AR (Artırılmış Gerçeklik)
---------------------------------------
NOT: Normalde bu tarz interaktif parçacık (particle), fraktal ağaç ve jeneratif
görsel efekt (VFX) projeleri profesyonel sektörde "TouchDesigner" gibi
node tabanlı araçlarla yapılmaktadır. Ancak ben mantığını kavrayabilmek,
matematiğini ve bilgisayarlı görü entegrasyonunu (MediaPipe) test etmek
amacıyla bu sistemi tamamen sıfırdan Python ile kodlayarak modelledim.
"""

import cv2
import mediapipe as mp
import pygame
import sys
import math
import numpy as np

# ============================================================================
# AYARLAR
# ============================================================================
WIDTH, HEIGHT = 1024, 768
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 140, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
PINK = (255, 105, 180)
ORANGE = (255, 165, 0)

def norm_to_px(lm):
    return int(lm.x * WIDTH), int(lm.y * HEIGHT)

def calculate_distance(lm1, lm2):
    return math.hypot(lm1.x - lm2.x, lm1.y - lm2.y)

def load_image_clean_bg(filepath):
    """
    Arka planı tam temizlenmemiş (hafif beyazlık veya siyahlık kalmış) çiçek resimlerinin 
    kenarlarındaki istenmeyen pürüzleri (halo/tırtık) siler ve oyun motoru (Pygame)
    için şeffaf (saydam/alpha) arka planlı kaliteli bir görsele çevirir.
    """
    img = cv2.imread(filepath)
    if img is None:
        surf = pygame.Surface((50, 50), pygame.SRCALPHA)
        return surf
    
    # Gri tonda maske oluştur (Arka plan ile objeyi ayırmak için)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Çok agresif eşikleme (thresholding): 50'nin altındaki koyu alanlar tamamen görünmez (siyah) yapılır.
    _, mask = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY)
    
    # Kenarlardaki "koyu halo/halka" izlerini tamamen kazımak için Erozyon (Erode) uygula
    # Bu sayede çiçeğin etrafı sanki makasla kesilmiş gibi net olur.
    kernel = np.ones((7,7), np.uint8)
    mask = cv2.erode(mask, kernel, iterations=1)
    
    # Keskin kesilmiş kenarları hafifçe yumuşat (siyahlık olmadan pürüzsüz Alpha Blending)
    mask = cv2.GaussianBlur(mask, (5,5), 0)
    
    # Görüntüyü Pygame'in anlayacağı RGB formatına çevir
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # RGB renkleri ve Alpha (şeffaflık) maskesini üst üste yapıştırarak 4 kanallı RGBA elde et
    rgba = np.dstack((img, mask))
    surf = pygame.image.frombuffer(rgba.tobytes(), rgba.shape[1::-1], "RGBA")
    return surf.convert_alpha()


def draw_fractal_plant(surface, x, y, angle, length, thickness, depth, max_depth, scale, flower_img, leaf_img):
    """
    Öz Yinelemeli (Recursive) Fraktal Ağaç Çizim Algoritması.
    Ana gövdeden başlayarak kendi kendini çağıran bir fonksiyon sayesinde, 
    her bir dalın ucuna yeni ve daha ince 2 tane dal ekler. 
    Bu matematiksel tekrar, doğadaki gerçek ağaç dallanmasını taklit eder.
    """
    # Taban Şartı (Base Case): En uç noktalara geldiysek (derinlik 0 ise) dal çizme, sadece çiçek çiz!
    if depth == 0 or length < 5:
        # Çiçek boyutu dalın uzunluğuyla orantılı ama belli bir sınır aralığında (20-200px) olsun
        flower_size = int(120 * scale * (length / 80.0))
        flower_size = max(20, min(200, flower_size))
        
        if flower_size > 5:
            scaled_flower = pygame.transform.scale(flower_img, (flower_size, flower_size))
            rect = scaled_flower.get_rect(center=(x, y))
            surface.blit(scaled_flower, rect.topleft)
        return
        
    # Dalın biteceği noktanın X ve Y eksenindeki konumunu (Trigonometri ile) hesapla
    end_x = x + math.cos(math.radians(angle)) * length
    end_y = y + math.sin(math.radians(angle)) * length
    
    # Dal rengi ve çizimi (kahverengi tonları)
    pygame.draw.line(surface, (75, 54, 33), (x, y), (end_x, end_y), max(1, int(thickness)))
    
    # Dalın üzerine asimetrik bir şekilde yaprak yerleştir
    if depth < max_depth:
        leaf_size = int(60 * scale)
        if leaf_size > 5:
            scaled_leaf = pygame.transform.scale(leaf_img, (leaf_size, leaf_size))
            # Yaprak rotasyonunu doğal göstermek için dalların sağ/sol durumuna göre zıt açı ver
            rot_angle = -angle - 45 if depth % 2 == 0 else -angle + 45
            rot_leaf = pygame.transform.rotate(scaled_leaf, rot_angle)
            
            # Yaprağı tam dalın ortasına yerleştir (Orta Nokta formülü)
            mid_x = x + (end_x - x) * 0.5
            mid_y = y + (end_y - y) * 0.5
            rect = rot_leaf.get_rect(center=(mid_x, mid_y))
            surface.blit(rot_leaf, rect.topleft)

    # RECURSIVE ÇAĞRI: Mevcut dalın ucundan (end_x, end_y) bir sağa bir de sola iki yeni dal çıkar!
    # Asimetrik açılar (-22 ve +28) ağacın robot gibi değil doğal ve organik görünmesini sağlar.
    draw_fractal_plant(surface, end_x, end_y, angle - 22, length * 0.8, thickness * 0.7, depth - 1, max_depth, scale, flower_img, leaf_img)
    draw_fractal_plant(surface, end_x, end_y, angle + 28, length * 0.7, thickness * 0.7, depth - 1, max_depth, scale, flower_img, leaf_img)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Çiçek Büyütme AR - Tam Sürüm")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 16, bold=True)
    big_font = pygame.font.SysFont("arial", 24, bold=True)
    
    # Resimleri Yükle ve Kenarlarini Temizle
    try:
        magnolia = load_image_clean_bg("magnolia_flower.png")
        rose = load_image_clean_bg("rose_flower.png")
        sunflower = load_image_clean_bg("sunflower_flower.png")
        daisy = load_image_clean_bg("daisy_flower.png")
        flower_imgs = [magnolia, rose, sunflower, daisy]
    except Exception as e:
        print("Cicek yukleme hatasi:", e)
        fallback = pygame.Surface((100, 100), pygame.SRCALPHA)
        flower_imgs = [fallback, fallback, fallback, fallback]
        
    try:
        leaf_img = load_image_clean_bg("magnolia_leaf.png")
    except:
        leaf_img = pygame.Surface((50, 50), pygame.SRCALPHA)
    
    flower_names = ["Magnolia", "Rose", "Sunflower", "Daisy"]

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7,
    )

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)

    # Çiçek Başlangıç Değerleri
    current_scale = 1.0
    current_depth = 1
    flower_idx = 0

    running = True
    while running:
        clock.tick(FPS)

        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        frame = cv2.resize(frame, (WIDTH, HEIGHT))
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                    running = False

        results = hands.process(rgb_frame)
        
        right_dist = 0.0
        left_dist = 0.0
        right_hand_found = False
        left_hand_found = False
        left_h = None
        right_h = None

        if results.multi_hand_landmarks:
            detected_hands = list(results.multi_hand_landmarks)
            
            hands_data = []
            for h in detected_hands:
                ix = h.landmark[8].x
                hands_data.append((ix, h))

            hands_data.sort(key=lambda t: t[0])
            
            if len(hands_data) == 1:
                if hands_data[0][0] < 0.5:
                    left_h = hands_data[0][1]
                    left_dist = calculate_distance(left_h.landmark[4], left_h.landmark[8])
                    left_hand_found = True
                else:
                    right_h = hands_data[0][1]
                    right_dist = calculate_distance(right_h.landmark[4], right_h.landmark[8])
                    right_hand_found = True
            elif len(hands_data) >= 2:
                left_h = hands_data[0][1]
                right_h = hands_data[1][1]
                left_dist = calculate_distance(left_h.landmark[4], left_h.landmark[8])
                right_dist = calculate_distance(right_h.landmark[4], right_h.landmark[8])
                left_hand_found = True
                right_hand_found = True

        # Kamerayı çiz
        cam_surf = pygame.image.frombuffer(rgb_frame.tobytes(), rgb_frame.shape[1::-1], "RGB")
        screen.blit(cam_surf, (0, 0))

        # === ÇİÇEK MANTIĞI ===
        # Sol El: Bitkinin dallanma karmasikligini (fractal depth) belirler
        if left_hand_found:
            # 1 ile 7 arasinda bir derinlik (7 inanilmaz dalli budakli bir agac yapar)
            target_depth = int(np.interp(left_dist, [0.03, 0.20], [1, 7]))
            current_depth = target_depth
            
            # El çizimi
            tx, ty = norm_to_px(left_h.landmark[4])
            ix, iy = norm_to_px(left_h.landmark[8])
            pygame.draw.line(screen, YELLOW, (tx, ty), (ix, iy), 3)
            pygame.draw.circle(screen, YELLOW, (tx, ty), 6)
            pygame.draw.circle(screen, YELLOW, (ix, iy), 6)
            
            txt_left = font.render(" Left Hand: Bloom ", True, WHITE)
            # Arka plan cizimi
            bg_rect = txt_left.get_rect(topleft=(ix - txt_left.get_width() - 20, iy - 20))
            pygame.draw.rect(screen, (30, 30, 30), bg_rect, border_radius=10)
            screen.blit(txt_left, bg_rect.topleft)

        # Sağ El: Çiçek boyutunu (scale) ve Türünü belirler
        if right_hand_found:
            # Tasmamasi icin max degeri 1.4 yaptik (eskiden 3.5'ti)
            target_scale = np.interp(right_dist, [0.03, 0.20], [0.4, 1.4])
            # Yumuşak büyüme/küçülme (Smooth transition)
            current_scale += (target_scale - current_scale) * 0.15
            
            # Isaret parmaginin yonunu bulma (Bilekten parmak ucuna aci)
            lm0 = right_h.landmark[0]
            lm8 = right_h.landmark[8]
            dx = lm8.x - lm0.x
            dy = lm8.y - lm0.y
            angle = math.degrees(math.atan2(dy, dx))
            
            # Aci -180 ile 180 arasindadir. Bunu 4 tipe paylastiralim.
            idx = int(((angle + 180) / 360) * 4)
            flower_idx = max(0, min(3, idx))
            
            # El çizimi
            tx, ty = norm_to_px(right_h.landmark[4])
            ix, iy = norm_to_px(right_h.landmark[8])
            pygame.draw.line(screen, BLUE, (tx, ty), (ix, iy), 3)
            pygame.draw.circle(screen, BLUE, (tx, ty), 6)
            pygame.draw.circle(screen, BLUE, (ix, iy), 6)
            
            txt_right = font.render(f" Right Hand: Grow / {flower_names[flower_idx]} ", True, WHITE)
            bg_rect = txt_right.get_rect(topleft=(ix + 20, iy - 20))
            pygame.draw.rect(screen, (30, 30, 30), bg_rect, border_radius=10)
            screen.blit(txt_right, bg_rect.topleft)

        # Bitkiyi Ekranin sol tarafina ciz (X koordinatini 0.35 * WIDTH yaptik)
        base_x = int(WIDTH * 0.35)
        base_y = HEIGHT # En alt
        
        # Fraktal cizim cagrisi
        start_length = 150 * current_scale
        start_thickness = 18 * current_scale
        draw_fractal_plant(screen, base_x, base_y, -90, start_length, start_thickness, current_depth, current_depth, current_scale, flower_imgs[flower_idx], leaf_img)

        # Top Left Status Box
        status_surf = pygame.Surface((180, 90), pygame.SRCALPHA)
        status_surf.fill((30, 30, 30, 180))
        screen.blit(status_surf, (20, 20))
        
        bloom_txt = font.render(f"Bloom: {left_dist:.2f} (Depth: {current_depth})", True, (255, 105, 180))
        grow_txt = font.render(f"Grow: {right_dist:.2f}", True, (120, 200, 100))
        type_txt = font.render(f"Type: {flower_names[flower_idx]}", True, (255, 200, 100))
        
        screen.blit(bloom_txt, (30, 25))
        screen.blit(grow_txt, (30, 50))
        screen.blit(type_txt, (30, 75))

        pygame.display.flip()

    cap.release()
    pygame.quit()
    sys.exit(0)

if __name__ == "__main__":
    main()
