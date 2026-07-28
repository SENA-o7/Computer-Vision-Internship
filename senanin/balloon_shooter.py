"""
Balloon Shooter - Hand Tracking Game
------------------------------------
İşaret parmağı ucu ile nişan al, balona dokunarak veya pinch yaparak patlat!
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

# Renkler (siyah arka plan için parlak palet)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
NEON_CYAN = (80, 255, 255)
NEON_MAGENTA = (255, 80, 220)
NEON_LIME = (120, 255, 120)
NEON_RED = (255, 90, 90)

# Oyun dengesi
BALLOON_SPEED_MIN = -3.5
BALLOON_SPEED_MAX = -2.0
SPAWN_INTERVAL_MIN = 0.8
SPAWN_INTERVAL_MAX = 1.3
EXTRA_HIT_MARGIN = 22  # Parmak takibi için genişletilmiş hitbox

# Hand tracking hassasiyet
SMOOTHING_ALPHA = 0.28  # EMA: küçük değer = daha yumuşak/kararlı
PINCH_THRESHOLD = 0.200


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
            min_detection_confidence=0.72,
            min_tracking_confidence=0.72,
        )
        self.mp_draw = mp.solutions.drawing_utils

        self.smooth_alpha = SMOOTHING_ALPHA
        self.smoothed_x = None
        self.smoothed_y = None

    def _smooth_point(self, x, y):
        if self.smoothed_x is None or self.smoothed_y is None:
            self.smoothed_x = float(x)
            self.smoothed_y = float(y)
        else:
            self.smoothed_x = self.smooth_alpha * x + (1.0 - self.smooth_alpha) * self.smoothed_x
            self.smoothed_y = self.smooth_alpha * y + (1.0 - self.smooth_alpha) * self.smoothed_y
        return int(self.smoothed_x), int(self.smoothed_y)

    def process_frame(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)

        crosshair_pos = None
        is_pinching = False

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            self.mp_draw.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)

            idx_tip = hand_landmarks.landmark[8]  # INDEX_FINGER_TIP
            idx_pip = hand_landmarks.landmark[6]
            mid_tip = hand_landmarks.landmark[12]
            mid_pip = hand_landmarks.landmark[10]
            ring_tip = hand_landmarks.landmark[16]
            ring_pip = hand_landmarks.landmark[14]
            pinky_tip = hand_landmarks.landmark[20]
            pinky_pip = hand_landmarks.landmark[18]
            thumb_tip = hand_landmarks.landmark[4]
            wrist = hand_landmarks.landmark[0]
            idx_mcp = hand_landmarks.landmark[5]

            # Pinch: başparmak-işaret mesafesini normalize ederek hassas tetik
            pinch_dist = lm_dist(thumb_tip, idx_tip)
            hand_scale = max(0.08, lm_dist(wrist, idx_mcp))
            pinch_ratio = pinch_dist / hand_scale
            
            # Log yazdırmak için (frame sayacı gibi bir şey olmadığı için rastgele küçük bir ihtimalle veya her an yazdırabiliriz)
            # Terminali çok doldurmamak adına yaklaşık 20 frame'de 1 yazdıralım
            if random.random() < 0.05:
                print(f"[LOG] Pinch Ratio (Çimdik Oranı): {pinch_ratio:.3f} (Eşik: {PINCH_THRESHOLD})")

            if pinch_ratio < PINCH_THRESHOLD:
                is_pinching = True

            # Yumruk (Kapalı el) kontrolü
            idx_diff = lm_dist(idx_tip, wrist) - lm_dist(idx_pip, wrist)
            mid_diff = lm_dist(mid_tip, wrist) - lm_dist(mid_pip, wrist)
            ring_diff = lm_dist(ring_tip, wrist) - lm_dist(ring_pip, wrist)
            pinky_diff = lm_dist(pinky_tip, wrist) - lm_dist(pinky_pip, wrist)
            
            # Eğer işaret ve orta parmak bariz şekilde kapalıysa (içe bükükse) eli kapalı kabul et
            is_hand_closed = (idx_diff < 0 and mid_diff < 0 and ring_diff < 0)

            if not is_hand_closed:
                # İşaret parmağı ucunu imleç olarak kullan + EMA smoothing
                raw_x = int(idx_tip.x * WIDTH)
                raw_y = int(idx_tip.y * HEIGHT)
                smooth_x, smooth_y = self._smooth_point(raw_x, raw_y)
                crosshair_pos = (
                    max(0, min(WIDTH - 1, smooth_x)),
                    max(0, min(HEIGHT - 1, smooth_y)),
                )
            else:
                crosshair_pos = None

        return crosshair_pos, is_pinching, frame


# ============================================================
# 3) OYUN NESNELERİ
# ============================================================
class Balloon:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.radius = random.randint(34, 48)
        self.color = random.choice(
            [
                (255, 90, 90),
                (110, 255, 140),
                (100, 170, 255),
                (255, 230, 110),
                (255, 130, 245),
                (100, 255, 255),
            ]
        )
        self.vy = random.uniform(BALLOON_SPEED_MIN, BALLOON_SPEED_MAX)
        self.vx = random.uniform(-0.35, 0.35)
        self.alive = True
        self.wobble_offset = random.uniform(0, 100)

    def update(self):
        self.y += self.vy
        self.x += self.vx + math.sin(pygame.time.get_ticks() * 0.0022 + self.wobble_offset) * 0.42

    def draw(self, screen):
        # Balon ipi
        pygame.draw.arc(
            screen,
            (200, 200, 200),
            (int(self.x) - 10, int(self.y) + self.radius, 20, 30),
            math.pi,
            math.pi * 2,
            2,
        )
        # Balon düğümü
        pygame.draw.polygon(
            screen,
            self.color,
            [
                (self.x, self.y + self.radius + 2),
                (self.x - 5, self.y + self.radius + 8),
                (self.x + 5, self.y + self.radius + 8),
            ],
        )

        # Glow + gövde
        glow = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(
            glow,
            (*self.color, 42),
            (self.radius * 2, self.radius * 2),
            int(self.radius * 1.5),
        )
        screen.blit(glow, (self.x - self.radius * 2, self.y - self.radius * 2))

        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(
            screen,
            (255, 255, 255),
            (int(self.x - self.radius * 0.30), int(self.y - self.radius * 0.30)),
            int(self.radius * 0.20),
        )

    def is_out(self):
        return self.y < -110


class Particle:
    def __init__(self, x, y, color):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-5.8, 5.8)
        self.vy = random.uniform(-5.8, 5.8)
        self.life = random.randint(22, 48)
        self.max_life = self.life
        self.color = color
        self.size = random.randint(3, 8)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.19
        self.life -= 1

    def draw(self, screen):
        if self.life > 0:
            alpha = int(255 * (self.life / self.max_life))
            surf = pygame.Surface((self.size * 5, self.size * 5), pygame.SRCALPHA)

            # Parçacık parlama katmanı
            pygame.draw.circle(
                surf,
                (*self.color, max(0, int(alpha * 0.30))),
                (self.size * 2, self.size * 2),
                self.size * 2,
            )
            pygame.draw.circle(
                surf,
                (*self.color, alpha),
                (self.size * 2, self.size * 2),
                self.size,
            )
            screen.blit(surf, (self.x - self.size * 2, self.y - self.size * 2))


# ============================================================
# 4) YARDIMCI FONKSİYONLAR
# ============================================================
def safe_load_sound(path):
    try:
        return pygame.mixer.Sound(path)
    except Exception:
        return None


def safe_play(sound_obj):
    if sound_obj:
        try:
            sound_obj.play()
        except Exception:
            pass


def draw_neon_crosshair(screen, pos, pinching=False):
    cx, cy = pos
    core_color = NEON_RED if pinching else NEON_CYAN
    ring_color = NEON_MAGENTA if pinching else NEON_LIME

    # Glow katmanı
    glow = pygame.Surface((180, 180), pygame.SRCALPHA)
    pygame.draw.circle(glow, (*ring_color, 45), (90, 90), 44, 0)
    pygame.draw.circle(glow, (*core_color, 80), (90, 90), 28, 0)
    screen.blit(glow, (cx - 90, cy - 90))

    # Lazer/nişangah çizgileri
    pygame.draw.circle(screen, ring_color, (cx, cy), 22, 3)
    pygame.draw.line(screen, core_color, (cx - 34, cy), (cx + 34, cy), 3)
    pygame.draw.line(screen, core_color, (cx, cy - 34), (cx, cy + 34), 3)
    pygame.draw.circle(screen, WHITE, (cx, cy), 4)


# ============================================================
# 5) ANA OYUN DÖNGÜSÜ
# ============================================================
def main():
    pygame.init()
    try:
        pygame.mixer.init()
    except Exception:
        pass

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Balloon Shooter - Hand Tracking")
    clock = pygame.time.Clock()

    font_big = pygame.font.SysFont("comicsansms", 46, bold=True)
    font_small = pygame.font.SysFont("comicsansms", 24, bold=True)

    sfx_pop = safe_load_sound("patlama.wav")

    cap = cv2.VideoCapture(0)
    hand_tracker = HandTracker()

    balloons = []
    particles = []

    score = 0
    spawn_timer = 0.0
    next_spawn_interval = random.uniform(SPAWN_INTERVAL_MIN, SPAWN_INTERVAL_MAX)

    # Pinch spam'ini engellemek için tetik kapısı
    pinch_ready = True
    flash_alpha = 0
    game_state = "PLAYING"

    # Arka plan ışıltıları (Sparkles)
    bg_sparkles = [(random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.002, 0.005)) for _ in range(60)]

    def pop_first_hit(cx, cy):
        nonlocal score, flash_alpha
        for b in balloons:
            if not b.alive:
                continue
            dist = math.hypot(cx - b.x, cy - b.y)
            if dist <= (b.radius + EXTRA_HIT_MARGIN):
                b.alive = False
                score += 10
                safe_play(sfx_pop)
                for _ in range(26):
                    particles.append(Particle(b.x, b.y, b.color))
                flash_alpha = max(flash_alpha, 120)
                return True
        return False

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        crosshair_pos, is_pinching, annotated_frame = hand_tracker.process_frame(frame)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_q:
                running = False

        if game_state == "PLAYING":
            # Balon doğurma (daha yavaş ve tatlı akış)
            spawn_timer += dt
            if spawn_timer >= next_spawn_interval:
                spawn_timer = 0.0
                next_spawn_interval = random.uniform(SPAWN_INTERVAL_MIN, SPAWN_INTERVAL_MAX)
                balloons.append(Balloon(random.randint(100, WIDTH - 100), HEIGHT + 60))

            # Pinch tetiklemesi: başparmak-index pinch olduğunda anında pop dene
            if is_pinching and pinch_ready and crosshair_pos:
                cx, cy = crosshair_pos
                pop_first_hit(cx, cy)
                pinch_ready = False
            elif not is_pinching:
                pinch_ready = True

            # Güncellemeler
            for b in balloons:
                b.update()
            for p in particles:
                p.update()

            balloons = [b for b in balloons if b.alive and not b.is_out()]
            particles = [p for p in particles if p.life > 0]

            if score >= 300:
                game_state = "WIN"

        if flash_alpha > 0:
            flash_alpha -= 8

        # Çizim: Tam siyah arka plan
        screen.fill(BLACK)

        # Arka plan ışıltıları
        sparkle_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        t = pygame.time.get_ticks()
        for x, y, speed in bg_sparkles:
            alpha = int(abs(math.sin(t * speed)) * 200)
            pygame.draw.circle(sparkle_surf, (255, 255, 255, alpha), (x, y), 2)
            if alpha > 180:
                pygame.draw.circle(sparkle_surf, (255, 255, 255, alpha), (x, y), 4)
        screen.blit(sparkle_surf, (0, 0))

        for b in balloons:
            b.draw(screen)
        for p in particles:
            p.draw(screen)

        if game_state == "PLAYING":
            # Nişangah + lazer etkisi
            if crosshair_pos:
                draw_neon_crosshair(screen, crosshair_pos, pinching=is_pinching)

        # Hafif parlama (hit anı)
        if flash_alpha > 0:
            flash_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            flash_surf.fill((255, 255, 255, max(0, flash_alpha)))
            screen.blit(flash_surf, (0, 0))

        # Kamera PiP
        pip_w, pip_h = 240, 180
        pip_frame = cv2.resize(annotated_frame, (pip_w, pip_h))
        pip_frame = cv2.cvtColor(pip_frame, cv2.COLOR_BGR2RGB)
        pip_surf = pygame.image.frombuffer(pip_frame.tobytes(), pip_frame.shape[1::-1], "RGB")
        pip_surf.set_alpha(178)

        pip_x, pip_y = WIDTH - pip_w - 20, HEIGHT - pip_h - 20
        screen.blit(pip_surf, (pip_x, pip_y))
        pygame.draw.rect(screen, (220, 220, 220), (pip_x, pip_y, pip_w, pip_h), 2, border_radius=4)

        # UI
        score_txt = font_big.render(f"Skor: {score}", True, WHITE)
        screen.blit(score_txt, (20, 20))

        if game_state == "WIN":
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            
            win_txt = font_big.render("KAZANDIN!", True, NEON_LIME)
            win_rect = win_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
            screen.blit(win_txt, win_rect)
            
            info_win = font_small.render("Cikis icin Q", True, WHITE)
            info_rect = info_win.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40))
            screen.blit(info_win, info_rect)

        pygame.display.flip()

    cap.release()
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
