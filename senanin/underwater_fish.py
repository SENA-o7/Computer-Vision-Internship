"""
Underwater Fish - Hand Tracking Game
------------------------------------
Elinizi açarak balıkları toplayın, elinizi kapatarak (yumruk) balıkları serbest bırakın!
"""

import math
import random
import sys

import cv2
import mediapipe as mp
import pygame

# ============================================================
# 1) AYARLAR VE SABİTLER
# ============================================================
WIDTH, HEIGHT = 1280, 720
FPS = 60

# Renkler
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
WATER_TINT = (0, 100, 200, 110)  # Yarı saydam mavi su altı filtresi

# ============================================================
# 2) MEDIAPIPE VE EL TAKİBİ
# ============================================================
def lm_dist(lm1, lm2):
    return math.hypot(lm1.x - lm2.x, lm1.y - lm2.y)

class HandTracker:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
        )
        self.mp_draw = mp.solutions.drawing_utils

    def process_frame(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)

        hand_center = None
        is_attracting = False
        is_repelling = False

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            # İsteğe bağlı: Ekranda MediaPipe iskeletini çizmek (Sualtında gizlemek isteyebiliriz ama şimdilik kalsın)
            self.mp_draw.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)

            thumb_tip = hand_landmarks.landmark[4]
            idx_tip = hand_landmarks.landmark[8]
            mid_tip = hand_landmarks.landmark[12]
            ring_tip = hand_landmarks.landmark[16]
            pinky_tip = hand_landmarks.landmark[20]
            wrist = hand_landmarks.landmark[0]
            mid_mcp = hand_landmarks.landmark[9]

            # El büyüklüğü ölçeği
            hand_scale = max(0.08, lm_dist(wrist, mid_mcp))

            # Tüm parmak uçlarının başparmağa uzaklık oranları
            d_idx = lm_dist(thumb_tip, idx_tip) / hand_scale
            d_mid = lm_dist(thumb_tip, mid_tip) / hand_scale
            d_ring = lm_dist(thumb_tip, ring_tip) / hand_scale
            d_pinky = lm_dist(thumb_tip, pinky_tip) / hand_scale

            # Tüm parmak uçları birleşmiş mi? (Hepsi başparmağa yakınsa)
            # 5 parmak birleştiğinde biraz hacim olduğu için eşiği 0.8-0.9 civarında tutuyoruz
            is_all_pinched = (d_idx < 0.6 and d_mid < 0.8 and d_ring < 0.9 and d_pinky < 1.0)
            # Açık el (dağıtma) kontrolü: Parmaklar dışa doğru mu?
            idx_pip = hand_landmarks.landmark[6]
            mid_pip = hand_landmarks.landmark[10]
            ring_pip = hand_landmarks.landmark[14]

            idx_diff = lm_dist(idx_tip, wrist) - lm_dist(idx_pip, wrist)
            mid_diff = lm_dist(mid_tip, wrist) - lm_dist(mid_pip, wrist)
            ring_diff = lm_dist(ring_tip, wrist) - lm_dist(ring_pip, wrist)

            # Parmaklar bilekten uzağa uzanıyorsa (açık)
            is_open = (idx_diff > 0 and mid_diff > 0 and ring_diff > 0)

            is_attracting = is_all_pinched
            # Eğer tüm parmaklar birleşik değilse VE el açıksa dağıt (scatter)
            if is_open and not is_all_pinched:
                is_repelling = True

            # Elin merkezi (Toplanma noktası)
            palm_center = hand_landmarks.landmark[9]
            hand_center = (int(palm_center.x * WIDTH), int(palm_center.y * HEIGHT))

        return hand_center, is_attracting, is_repelling, frame

# ============================================================
# 3) OYUN NESNELERİ
# ============================================================
class Bubble:
    def __init__(self):
        self.x = random.uniform(0, WIDTH)
        self.y = HEIGHT + random.uniform(10, 100)
        self.radius = random.randint(3, 10)
        self.vy = random.uniform(-3.0, -1.0)
        self.vx = random.uniform(-0.5, 0.5)
        self.wobble_speed = random.uniform(0.01, 0.05)
        self.wobble_offset = random.uniform(0, 10)

    def update(self):
        self.y += self.vy
        self.x += self.vx + math.sin(pygame.time.get_ticks() * self.wobble_speed + self.wobble_offset) * 1.5
        if self.y < -20:
            self.y = HEIGHT + random.uniform(10, 100)
            self.x = random.uniform(0, WIDTH)

    def draw(self, screen):
        pygame.draw.circle(screen, (255, 255, 255, 120), (int(self.x), int(self.y)), self.radius, 1)


class Fish:
    def __init__(self):
        self.x = random.uniform(0, WIDTH)
        self.y = random.uniform(0, HEIGHT)
        self.size = random.randint(15, 25)
        self.color = random.choice([
            (255, 100, 100), (100, 255, 100), (100, 100, 255),
            (255, 255, 100), (255, 150, 50), (200, 50, 255)
        ])
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(2.0, 4.0)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.max_speed = speed * 1.5

        # Balık yüzeyi oluştur (yatay sağa bakan referans bir balık)
        self.base_image = pygame.Surface((self.size * 4, self.size * 2), pygame.SRCALPHA)
        # Kuyruk (Sol tarafta)
        pygame.draw.polygon(self.base_image, self.color, [
            (self.size, self.size),
            (0, self.size - int(self.size * 0.8)),
            (0, self.size + int(self.size * 0.8))
        ])
        # Gövde (Elips)
        pygame.draw.ellipse(self.base_image, self.color, (self.size, 0, self.size * 2.5, self.size * 2))
        # Göz
        pygame.draw.circle(self.base_image, BLACK, (int(self.size * 3), int(self.size * 0.7)), max(2, self.size // 6))

    def update(self, target_pos, is_attracting, is_repelling):
        current_max_speed = self.max_speed

        if is_attracting and target_pos:
            # Ele doğru çekim kuvveti
            tx, ty = target_pos
            dx = tx - self.x
            dy = ty - self.y
            dist = math.hypot(dx, dy)
            if dist > 0:
                force = 150.0 / max(50.0, dist)  # Uzaklaştıkça kuvvet azalır
                self.vx += (dx / dist) * force
                self.vy += (dy / dist) * force
        elif is_repelling and target_pos:
            # BOOM ETKİSİ! (Her yöne 360 derece rastgele patlama)
            current_max_speed = self.max_speed * 12.0  # Hız limitini devasa yapalım
            dist = math.hypot(self.x - target_pos[0], self.y - target_pos[1])
            if dist < 1000:
                # Sadece elden uzağa değil, tamamen RASTGELE her yöne dağılsınlar
                angle = random.uniform(0, math.pi * 2)
                # Aniden 50-100 arası inanılmaz bir ivme ekle
                explosion_force = random.uniform(50.0, 120.0) 
                self.vx += math.cos(angle) * explosion_force
                self.vy += math.sin(angle) * explosion_force
        else:
            # Rastgele gezinme (Wander)
            self.vx += random.uniform(-0.3, 0.3)
            self.vy += random.uniform(-0.3, 0.3)

        # Hız limiti
        current_speed = math.hypot(self.vx, self.vy)
        if current_speed > current_max_speed:
            self.vx = (self.vx / current_speed) * current_max_speed
            self.vy = (self.vy / current_speed) * current_max_speed
        elif current_speed < 1.0:
            # Durmasın, hareket etmeye devam etsin
            self.vx = (self.vx / current_speed) * 1.0 if current_speed > 0 else 1.0
            self.vy = (self.vy / current_speed) * 1.0 if current_speed > 0 else 0

        # Pozisyonu güncelle
        self.x += self.vx
        self.y += self.vy

        # Ekran sınırlarından sekme (Duvarlara çarpıp geri dönsünler ki kaos olsun)
        margin = 30
        if self.x < -margin: 
            self.x = -margin
            self.vx *= -1
        if self.x > WIDTH + margin: 
            self.x = WIDTH + margin
            self.vx *= -1
        if self.y < -margin: 
            self.y = -margin
            self.vy *= -1
        if self.y > HEIGHT + margin: 
            self.y = HEIGHT + margin
            self.vy *= -1

    def draw(self, screen):
        # Yönüne göre döndür
        angle = math.degrees(math.atan2(self.vy, self.vx))
        rotated_image = pygame.transform.rotate(self.base_image, -angle)
        rect = rotated_image.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(rotated_image, rect)

# ============================================================
# 4) ANA OYUN DÖNGÜSÜ
# ============================================================
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Underwater Fish - Hand Attraction")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("comicsansms", 28, bold=True)

    cap = cv2.VideoCapture(0)
    hand_tracker = HandTracker()

    fishes = [Fish() for _ in range(50)]  # Daha fazla balık (50 adet)
    bubbles = [Bubble() for _ in range(60)]

    running = True
    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                    running = False

        ret, frame = cap.read()
        if not ret:
            break

        # Kamerayı aynala ve el takibi yap
        frame = cv2.flip(frame, 1)
        hand_center, is_attracting, is_repelling, annotated_frame = hand_tracker.process_frame(frame)

        # OpenCV BGR -> Pygame RGB (Kamera Arka Planı)
        bgr_frame = cv2.resize(annotated_frame, (WIDTH, HEIGHT))
        rgb_frame = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        bg_surf = pygame.image.frombuffer(rgb_frame.tobytes(), rgb_frame.shape[1::-1], "RGB")
        screen.blit(bg_surf, (0, 0))

        # Sualtı Mavi Filtre
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill(WATER_TINT)
        screen.blit(overlay, (0, 0))

        # Kabarcıklar
        for b in bubbles:
            b.update()
            b.draw(screen)

        # Balıklar
        for f in fishes:
            f.update(hand_center, is_attracting, is_repelling)
            f.draw(screen)

        # Sadece çıkış bilgisi kalsın, mod yazısını sildik
        info_txt = font.render("Cikis icin Q", True, WHITE)
        screen.blit(info_txt, (20, 20))

        # Çekim merkezi efekti (Eğer topluyorsak elin ortasında bir parlama)
        if is_attracting and hand_center:
            cx, cy = hand_center
            pygame.draw.circle(screen, (255, 255, 255, 80), (cx, cy), 40, 2)
            pygame.draw.circle(screen, (255, 255, 255, 50), (cx, cy), 20)
            
        # BOOM! Şok dalgası efekti (Dağılırken)
        if is_repelling and hand_center:
            cx, cy = hand_center
            shock_radius = random.randint(100, 250)
            pygame.draw.circle(screen, (255, 255, 255, 100), (cx, cy), shock_radius, random.randint(3, 10))
            pygame.draw.circle(screen, (200, 255, 255, 50), (cx, cy), shock_radius + 20, 2)

        pygame.display.flip()

    cap.release()
    pygame.quit()
    sys.exit(0)

if __name__ == "__main__":
    main()
