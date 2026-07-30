import cv2
import mediapipe as mp
import pygame
import sys
import numpy as np
import math

"""
Görünmezlik Karesi AR (Invisibility Cloak)
------------------------------------------
Önce arkanızdaki boş arka planı (Background) hafızaya alır.
Daha sonra iki elinizin işaret parmaklarıyla ekranda bir dikdörtgen çizersiniz.
Eğer parmaklarınızla çimdik (pinch) hareketi yaparsanız, çizdiğiniz o karenin
içi görünmez olur (Yani kameradaki o anki görüntünüz silinir ve yerine 
hafızaya alınan boş arka plan yapıştırılır).
"""

# ============================================================================
# AYARLAR
# ============================================================================
WIDTH, HEIGHT = 1024, 768
FPS = 60

WHITE = (255, 255, 255)
BLUE = (0, 140, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

STATE_BG_CAPTURE = 0
STATE_INVISIBILITY = 1
PINCH_THRESHOLD = 0.05

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def norm_to_px(lm):
    return int(lm.x * WIDTH), int(lm.y * HEIGHT)

def rect_from_corners(x1, y1, x2, y2):
    """
    İki noktanın (iki elin işaret parmaklarının) koordinatlarını alarak
    ekranda çizilecek olan dikdörtgenin alanını hesaplar.
    x1, y1 -> Birinci el, x2, y2 -> İkinci el
    """
    min_x = clamp(min(x1, x2), 0, WIDTH - 1)
    min_y = clamp(min(y1, y2), 0, HEIGHT - 1)
    max_x = clamp(max(x1, x2), 1, WIDTH)
    max_y = clamp(max(y1, y2), 1, HEIGHT)
    return pygame.Rect(min_x, min_y, max_x - min_x, max_y - min_y)

def is_pinch_closed(hand_landmarks):
    """
    Kullanıcının o eliyle çimdik (pinch) yapıp yapmadığını ölçer.
    Başparmak (4) ve işaret parmağı (8) arasındaki mesafe eşik değerinden (0.05) küçükse çimdik atılmıştır.
    """
    thumb = hand_landmarks.landmark[4]
    index = hand_landmarks.landmark[8]
    dist = math.hypot(thumb.x - index.x, thumb.y - index.y)
    return dist < PINCH_THRESHOLD

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Görünmezlik Karesi AR")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("comicsansms", 24, bold=True)

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7,
    )

    cap = cv2.VideoCapture(0)
    # Bazen kamera cozunurlugu farkli olabilir, bu yuzden manuel ayarlayalim
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)

    state = STATE_BG_CAPTURE
    bg_frame = None
    invisibility_end_time = 0
    locked_rect = None

    # FPS ve performansi arttirmak icin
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
                elif event.key == pygame.K_b and state == STATE_BG_CAPTURE:
                    # Kullanıcı B tuşuna bastığında: O anki kamera görüntüsünü
                    # boş arka plan (Background) olarak kopyala ve hafızaya al.
                    bg_frame = frame.copy()
                    state = STATE_INVISIBILITY
                elif event.key == pygame.K_r:
                    # R tuşu: Sistemi sıfırla ve arka planı yeniden çekmeye hazırlan.
                    state = STATE_BG_CAPTURE
                    bg_frame = None
                    invisibility_end_time = 0
                    locked_rect = None

        if state == STATE_BG_CAPTURE:
            cam_surf = pygame.image.frombuffer(rgb_frame.tobytes(), rgb_frame.shape[1::-1], "RGB")
            screen.blit(cam_surf, (0, 0))
            
            txt = font.render("B'ye basin", True, RED)
            screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, 30))

        elif state == STATE_INVISIBILITY:
            results = hands.process(rgb_frame)
            
            left_hand = None
            right_hand = None

            if results.multi_hand_landmarks:
                detected_hands = list(results.multi_hand_landmarks)
                
                # Sadece 2 el tespit edildiginde islemleri yapalim
                if len(detected_hands) >= 2:
                    hand_with_x = []
                    for h in detected_hands[:2]:
                        ix, iy = norm_to_px(h.landmark[8])
                        hand_with_x.append((ix, h))

                    # Soldaki el ve sagdaki el olarak sirala
                    hand_with_x.sort(key=lambda t: t[0])
                    left_hand = hand_with_x[0][1]
                    right_hand = hand_with_x[1][1]

            output_frame = frame.copy()
            crop_rect = None

            current_time = pygame.time.get_ticks()
            
            if locked_rect and current_time >= invisibility_end_time:
                locked_rect = None

            is_pinching = False
            
            if left_hand and is_pinch_closed(left_hand):
                is_pinching = True
            if right_hand and is_pinch_closed(right_hand):
                is_pinching = True

            if left_hand and right_hand:
                l_index = left_hand.landmark[8]
                r_index = right_hand.landmark[8]
                
                lx, ly = norm_to_px(l_index)
                rx, ry = norm_to_px(r_index)

                crop_rect = rect_from_corners(lx, ly, rx, ry)

            if is_pinching and not locked_rect and crop_rect:
                # ELLER ÇİMDİK YAPTIYSA:
                # O anki dikdörtgen alanını "locked_rect" olarak kilitle ve 
                # görünmezliği 3000 milisaniye (3 saniye) boyunca başlat.
                locked_rect = crop_rect.copy()
                invisibility_end_time = current_time + 3000

            # Ekranda uygulanacak aktif dikdörtgeni seç
            active_rect = locked_rect if locked_rect else None

            # BÜYÜNÜN (GÖRÜNMEZLİĞİN) GERÇEKLEŞTİĞİ KISIM (IMAGE MASKING):
            if active_rect and active_rect.width > 0 and active_rect.height > 0:
                # Kameranın o anki görüntüsünün "sadece dikdörtgenin içindeki" piksellerini siliyoruz,
                # onun yerine en başta hafızaya aldığımız boş "bg_frame" arka planının o piksellerini yapıştırıyoruz!
                output_frame[active_rect.y:active_rect.y+active_rect.height, active_rect.x:active_rect.x+active_rect.width] = \
                    bg_frame[active_rect.y:active_rect.y+active_rect.height, active_rect.x:active_rect.x+active_rect.width]

            rgb_output = cv2.cvtColor(output_frame, cv2.COLOR_BGR2RGB)
            cam_surf = pygame.image.frombuffer(rgb_output.tobytes(), rgb_output.shape[1::-1], "RGB")
            screen.blit(cam_surf, (0, 0))

            if locked_rect:
                pass # Istege bagli olarak kilitli kareye yesil cizgi eklenebilir: pygame.draw.rect(screen, GREEN, locked_rect, 2)
            elif crop_rect:
                pygame.draw.rect(screen, BLUE, crop_rect, 2)
                
            if left_hand and right_hand:
                pygame.draw.circle(screen, GREEN, (lx, ly), 8)
                pygame.draw.circle(screen, GREEN, (rx, ry), 8)

        pygame.display.flip()

    cap.release()
    pygame.quit()
    sys.exit(0)

if __name__ == "__main__":
    main()
