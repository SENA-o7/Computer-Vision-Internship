"""
Kawaii Fruit Ninja (pygame + mediapipe)
---------------------------
Bu dosya; kamera üzerinden el takibi ile oynanan, pastel/kızsal temalı
bir Fruit Ninja varyasyonudur. İşaret parmağınızı kullanarak meyveleri kesebilirsiniz.
"""

import math
import os
import random
import sys

import cv2
import mediapipe as mp
import pygame


# ============================================================
# 1) OYUN AYARLARI / SABİTLER
# ============================================================
WIDTH, HEIGHT = 1280, 720
FPS = 60

# Pastel tema renkleri
PASTEL_BG_TOP = (255, 236, 246)
PASTEL_BG_BOTTOM = (221, 241, 255)
WHITE = (255, 255, 255)
PINK = (255, 120, 185)
HOT_PINK = (255, 70, 150)
SOFT_RED = (255, 120, 120)
LAVENDER = (214, 186, 255)
MINT = (182, 246, 225)

# Oyun hedefleri
LEVEL_1_TARGET = 20
LEVEL_2_TARGET = 50
MAX_LIVES = 3

# Level 1'de kullanılacak temel meyveler
FRUIT_NAMES_L1 = ["cilek", "karpuz", "muz", "ananas", "armut", "elma"]
FRUIT_SCORE = 1


# ============================================================
# 2) YARDIMCI FONKSİYONLAR
# ============================================================
def safe_load_image(candidate_paths, size=(90, 90)):
    for p in candidate_paths:
        if os.path.exists(p):
            try:
                image = pygame.image.load(p).convert_alpha()
                if size:
                    image = pygame.transform.smoothscale(image, size)
                return image
            except Exception:
                continue
    return None


def draw_vertical_gradient(surface, top_color, bottom_color):
    h = surface.get_height()
    w = surface.get_width()
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(top_color[0] + (bottom_color[0] - top_color[0]) * t)
        g = int(top_color[1] + (bottom_color[1] - top_color[1]) * t)
        b = int(top_color[2] + (bottom_color[2] - top_color[2]) * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (w, y))


def point_segment_distance(px, py, ax, ay, bx, by):
    abx = bx - ax
    aby = by - ay
    apx = px - ax
    apy = py - ay
    ab_len2 = abx * abx + aby * aby

    if ab_len2 == 0:
        return math.hypot(px - ax, py - ay)

    t = max(0, min(1, (apx * abx + apy * aby) / ab_len2))
    cx = ax + abx * t
    cy = ay + aby * t
    return math.hypot(px - cx, py - cy)


# ============================================================
# 3) MEDIAPIPE EL TAKİBİ FONKSİYONLARI VE SINIFI
# ============================================================
def lm_dist(lm1, lm2):
    return math.hypot(lm1.x - lm2.x, lm1.y - lm2.y)

def is_finger_open(landmarks, tip_idx, pip_idx):
    wrist = landmarks[0]
    return lm_dist(landmarks[tip_idx], wrist) > lm_dist(landmarks[pip_idx], wrist)

def is_index_only_open(landmarks):
    """
    Loglardan elde edilen verilere göre stabilize edilmiş kontrol:
    - Tam açık işaret parmağında Tip-Pip farkı ~0.08 civarıdır.
    - Yumruk yapıldığında işaret parmağının Tip-Pip farkı 0.006 gibi çok küçük veya negatif olur.
    """
    wrist = landmarks[0]
    
    # İşaret parmağı
    idx_tip_dist = lm_dist(landmarks[8], wrist)
    idx_pip_dist = lm_dist(landmarks[6], wrist)
    
    # Orta parmak
    mid_tip_dist = lm_dist(landmarks[12], wrist)
    mid_pip_dist = lm_dist(landmarks[10], wrist)
    
    # Yüzük parmağı
    ring_tip_dist = lm_dist(landmarks[16], wrist)
    ring_pip_dist = lm_dist(landmarks[14], wrist)
    
    # Serçe parmak
    pinky_tip_dist = lm_dist(landmarks[20], wrist)
    pinky_pip_dist = lm_dist(landmarks[18], wrist)
    
    # İşaret parmağı belirgin şekilde açık olmalı (fark > 0.02)
    index_open = (idx_tip_dist - idx_pip_dist) > 0.02
    
    # Diğer parmaklar kapalı olmalı (fark çok küçük veya negatif olmalı)
    middle_closed = (mid_tip_dist - mid_pip_dist) < 0.01
    ring_closed = (ring_tip_dist - ring_pip_dist) < 0.01
    pinky_closed = (pinky_tip_dist - pinky_pip_dist) < 0.01
    
    return index_open and middle_closed and ring_closed and pinky_closed

class HandTracker:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        self.mp_draw = mp.solutions.drawing_utils

    def get_index_point_if_active(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        hand_point = None
        cut_active = False

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                
                # Sadece işaret parmağı açıksa kesme aktif
                if is_index_only_open(hand_landmarks.landmark):
                    cut_active = True
                
                idx_tip = hand_landmarks.landmark[self.mp_hands.HandLandmark.INDEX_FINGER_TIP]
                # Koordinatları oyun penceresine (WIDTH, HEIGHT) ölçekle
                x = int(idx_tip.x * WIDTH)
                y = int(idx_tip.y * HEIGHT)
                hand_point = (x, y)
                break  # Tek eli işle
                
        return hand_point, cut_active, frame


# ============================================================
# 4) OYUN NESNELERİ (CLASS'LAR)
# ============================================================
class Fruit:
    def __init__(self, x, y, vx, vy, kind, image, dangerous=False):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)

        self.kind = kind
        self.image = image
        self.dangerous = dangerous

        self.alive = True
        self.radius = 38 if dangerous else 42 

        self.rotation = random.uniform(0, 360)
        self.rotation_speed = random.uniform(-6, 6)

    def update(self, gravity):
        self.x += self.vx
        self.y += self.vy
        self.vy += gravity
        self.rotation += self.rotation_speed

    def draw(self, screen):
        if self.image:
            rotated = pygame.transform.rotate(self.image, self.rotation)
            rect = rotated.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(rotated, rect)
        else:
            color = (255, 80, 140) if self.dangerous else (255, 170, 80)
            pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.radius)
            if self.dangerous:
                pygame.draw.circle(screen, (255, 255, 255), (int(self.x), int(self.y)), self.radius, 3)

    def is_out(self):
        return self.y > HEIGHT + 120 or self.x < -120 or self.x > WIDTH + 120


class Particle:
    def __init__(self, x, y, kind=None):
        self.x = float(x)
        self.y = float(y)

        self.vx = random.uniform(-4.0, 4.0)
        self.vy = random.uniform(-5.5, -1.0)

        self.life = random.randint(22, 40)
        self.max_life = self.life
        self.size = random.randint(3, 8)

        if kind == "explosion":
            self.kind = "explosion"
            self.is_smoke = random.random() < 0.35
            if self.is_smoke:
                g = random.randint(80, 140)
                self.color = (g, g, g)
                self.size = random.randint(12, 24)
                self.vx = random.uniform(-3.0, 3.0)
                self.vy = random.uniform(-4.0, 0.0)
                self.life = random.randint(30, 50)
            else:
                self.color = random.choice([(255, 50, 20), (255, 140, 10), (255, 220, 40), (255, 255, 180)])
                self.size = random.randint(5, 15)
                self.vx = random.uniform(-12.0, 12.0)
                self.vy = random.uniform(-12.0, 12.0)
                self.life = random.randint(15, 35)
            self.max_life = self.life
        else:
            self.kind = random.choice(["sparkle", "heart", "confetti"])
            self.color = random.choice([
                (255, 150, 210),
                (255, 210, 130),
                (190, 240, 255),
                (225, 190, 255),
                (200, 255, 220),
            ])

    def update(self):
        self.x += self.vx
        self.y += self.vy
        if getattr(self, "kind", None) == "explosion":
            self.vx *= 0.92  # Sürtünme ile yavaşlama
            self.vy *= 0.92
            if getattr(self, "is_smoke", False):
                self.size += 0.3  # Duman genişler
                self.vy -= 0.04   # Duman hafifçe yükselir
            else:
                self.vy += 0.08   # Ateş parçaları hafif yerçekimine maruz kalır
        else:
            self.vy += 0.16
        self.life -= 1

    def draw(self, screen):
        if self.life <= 0:
            return

        alpha = max(0, int(255 * (self.life / self.max_life)))
        surf = pygame.Surface((32, 32), pygame.SRCALPHA)

        if self.kind == "sparkle":
            cx, cy = 16, 16
            pygame.draw.line(surf, (*self.color, alpha), (cx, cy - self.size), (cx, cy + self.size), 2)
            pygame.draw.line(surf, (*WHITE, alpha), (cx - self.size, cy), (cx + self.size, cy), 2)
        elif self.kind == "heart":
            px, py = 16, 16
            r = max(2, self.size // 2)
            pygame.draw.circle(surf, (*self.color, alpha), (px - r, py - r), r)
            pygame.draw.circle(surf, (*self.color, alpha), (px + r, py - r), r)
            pygame.draw.polygon(
                surf,
                (*self.color, alpha),
                [(px - 2 * r, py - r), (px + 2 * r, py - r), (px, py + 2 * r)],
            )
        elif self.kind == "explosion":
            s = int(self.size)
            exp_surf = pygame.Surface((s * 2 + 4, s * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(exp_surf, (*self.color, alpha), (s + 2, s + 2), s)
            if not getattr(self, "is_smoke", False) and s > 3:
                pygame.draw.circle(exp_surf, (255, 255, 255, alpha), (s + 2, s + 2), s // 2)
            screen.blit(exp_surf, (self.x - (s + 2), self.y - (s + 2)))
            return  # Patlama için yüzey ve çizim direkt screen'e blit edildi, aşağıya inmesin
        else:
            pygame.draw.rect(surf, (*self.color, alpha), (12, 12, self.size + 2, self.size + 2), border_radius=2)

        screen.blit(surf, (self.x - 16, self.y - 16))

    @property
    def dead(self):
        return self.life <= 0



class ImageParticle:
    def __init__(self, x, y, image):
        self.x = float(x)
        self.y = float(y)
        self.image = image
        self.life = 40
        self.max_life = 40
        self.scale = 0.5
        self.scale_speed = 0.05
        
    def update(self):
        self.scale += self.scale_speed
        self.life -= 1
        
    def draw(self, screen):
        if self.life <= 0 or not self.image:
            return
        alpha = max(0, int(255 * (self.life / self.max_life)))
        w, h = self.image.get_size()
        scaled = pygame.transform.smoothscale(self.image, (int(w * self.scale), int(h * self.scale)))
        scaled.set_alpha(alpha)
        rect = scaled.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(scaled, rect)
        
    @property
    def dead(self):
        return self.life <= 0

# ============================================================
# 5) ANA OYUN FONKSİYONU
# ============================================================
def main():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Kawaii Fruit Ninja - Hand Tracking")
    clock = pygame.time.Clock()

    font_huge = pygame.font.SysFont("comicsansms", 92, bold=True)
    font_big = pygame.font.SysFont("comicsansms", 48, bold=True)
    font_mid = pygame.font.SysFont("comicsansms", 32, bold=True)
    font_small = pygame.font.SysFont("comicsansms", 24, bold=True)

    fruit_images = {
        "cilek": safe_load_image([os.path.join("assets", "cilek.png"), "cilek.png"]),
        "karpuz": safe_load_image([os.path.join("assets", "karpuz.png"), "karpuz.png"]),
        "muz": safe_load_image([os.path.join("assets", "muz.png"), "muz.png"]),
        "ananas": safe_load_image([os.path.join("assets", "ananas.png"), "ananas.png"], size=(190, 190)),
        "armut": safe_load_image([os.path.join("assets", "armut.png"), "armut.png"], size=(190, 190)),
        "elma": safe_load_image([os.path.join("assets", "elma.png"), "elma.png"], size=(190, 190)),
    }
    dangerous_img = safe_load_image([
        os.path.join("assets", "aci_biber.png"),
        os.path.join("assets", "kalp_bomba.png"),
        os.path.join("assets", "bomba.png"),
        "bomba.png",
    ], size=(86, 86))

    patlama_img = safe_load_image([
        os.path.join("assets", "patlama.png"),
        "patlama.png"
    ], size=(300, 300))





    running = True
    game_state = "PLAYING"

    level = 1
    score = 0
    lives = MAX_LIVES

    fruits = []
    particles = []
    slash_points = []

    spawn_timer = 0.0
    transition_timer = 0
    damage_flash = 0

    # Kamera ve Hand Tracker başlat
    cap = cv2.VideoCapture(0)
    hand_tracker = HandTracker()
    _active_count = 0

    def reset_game():
        nonlocal game_state, level, score, lives, fruits, particles, slash_points
        nonlocal spawn_timer, transition_timer, damage_flash
        nonlocal _active_count

        game_state = "PLAYING"
        level = 1
        score = 0
        lives = MAX_LIVES
        fruits = []
        particles = []
        slash_points = []
        spawn_timer = 0.0
        transition_timer = 0
        damage_flash = 0
        _active_count = 0

    def spawn_fruit():
        nonlocal level
        x = random.randint(100, WIDTH - 100)
        y = HEIGHT + 40

        if level == 1:
            vx = random.uniform(-3.2, 3.2)
            vy = random.uniform(-17.5, -14.5)
            kind = random.choice(FRUIT_NAMES_L1)
            return Fruit(x, y, vx, vy, kind, fruit_images.get(kind), dangerous=False)

        vx = random.uniform(-4.8, 4.8)
        vy = random.uniform(-20.5, -16.5)
        is_danger = random.random() < 0.24

        if is_danger:
            return Fruit(x, y, vx, vy, "danger", dangerous_img, dangerous=True)
        kind = random.choice(FRUIT_NAMES_L1)
        return Fruit(x, y, vx, vy, kind, fruit_images.get(kind), dangerous=False)

    while running:
        dt = clock.tick(FPS) / 1000.0

        # ----------------------------------------------------
        # KAMERA VE EL TAKİBİ GÜNCELLEMESİ
        # ----------------------------------------------------
        ret, frame = cap.read()
        if not ret:
            print("Kamera okunamadı, çıkılıyor...")
            break
            
        frame = cv2.flip(frame, 1)  # Ayna hissi

        new_hand_point, new_cut_active, annotated_frame = hand_tracker.get_index_point_if_active(frame)

        # Basit debounce: sadece art arda algılanırsa aktif et
        if new_cut_active:
            _active_count = min(3, _active_count + 1)
        else:
            _active_count = max(0, _active_count - 1)

        cut_active = _active_count >= 2
        hand_point = new_hand_point if cut_active else None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r and game_state in ("WIN", "LOSE"):
                    reset_game()

        # Sadece işaret parmağı açıkken slash izini büyüt
        if cut_active and hand_point is not None:
            slash_points.append(hand_point)
            if len(slash_points) > 24:
                slash_points.pop(0)
        else:
            # Yumrukta/kapalı elde kesme yapmaması için izi söndür
            if slash_points:
                slash_points = slash_points[-4:]
                if slash_points:
                    slash_points.pop(0)

        # ----------------------------------------------------
        # OYUN MANTIĞI
        # ----------------------------------------------------
        if game_state == "PLAYING":
            spawn_timer += dt
            if level == 1:
                spawn_interval = 0.86
                gravity = 0.42
            else:
                spawn_interval = 0.56
                gravity = 0.5

            while spawn_timer >= spawn_interval:
                spawn_timer -= spawn_interval
                fruits.append(spawn_fruit())

            if score >= LEVEL_1_TARGET and level == 1:
                level = 2
                transition_timer = FPS * 2

            if score >= LEVEL_2_TARGET:
                game_state = "WIN"

            for f in fruits:
                f.update(gravity)

            # Kesme kontrolü SADECE cut_active True iken yapılır
            if cut_active and len(slash_points) >= 2:
                for f in fruits:
                    if not f.alive:
                        continue
                    hit = False
                    for i in range(1, len(slash_points)):
                        ax, ay = slash_points[i - 1]
                        bx, by = slash_points[i]
                        d = point_segment_distance(f.x, f.y, ax, ay, bx, by)
                        if d <= f.radius:
                            hit = True
                            break
                    if hit:
                        f.alive = False

                        if f.dangerous:
                            if patlama_img:
                                particles.append(ImageParticle(f.x, f.y, patlama_img))
                            for _ in range(random.randint(30, 45)):
                                particles.append(Particle(f.x, f.y, kind="explosion"))
                            lives -= 1
                            damage_flash = 14

                            if lives <= 0:
                                game_state = "LOSE"
                        else:
                            for _ in range(random.randint(14, 24)):
                                particles.append(Particle(f.x, f.y))
                            score += FRUIT_SCORE

            fruits = [f for f in fruits if f.alive and not f.is_out()]

            for p in particles:
                p.update()
            particles = [p for p in particles if not p.dead]

            if transition_timer > 0:
                transition_timer -= 1
            if damage_flash > 0:
                damage_flash -= 1

        # ----------------------------------------------------
        # ÇİZİM
        # ----------------------------------------------------
        draw_vertical_gradient(screen, PASTEL_BG_TOP, PASTEL_BG_BOTTOM)

        t = pygame.time.get_ticks() * 0.001
        for i in range(12):
            px = int((i * 120 + math.sin(t * 0.7 + i) * 60) % WIDTH)
            py = int((80 + i * 45 + math.cos(t * 0.9 + i * 0.8) * 28) % HEIGHT)
            r = 12 + (i % 4) * 3
            c = [(255, 210, 230), (220, 240, 255), (230, 220, 255), (220, 255, 240)][i % 4]
            pygame.draw.circle(screen, c, (px, py), r)

        for f in fruits:
            f.draw(screen)
        for p in particles:
            p.draw(screen)

        # Slash trail (pembe + parlak)
        if len(slash_points) >= 2:
            for i in range(1, len(slash_points)):
                a = slash_points[i - 1]
                b = slash_points[i]
                thickness = max(2, int(2 + i * 0.7))
                pygame.draw.line(screen, (255, 180, 220), a, b, thickness + 4)
                pygame.draw.line(screen, (255, 110, 185), a, b, thickness)
                if random.random() < 0.35:
                    sx = int((a[0] + b[0]) * 0.5)
                    sy = int((a[1] + b[1]) * 0.5)
                    pygame.draw.circle(screen, (255, 255, 255), (sx, sy), 2)

        # İşaret ucu göstergesi (aktifse daha parlak)
        if hand_point is not None:
            color = (255, 80, 190) if cut_active else (180, 180, 180)
            pygame.draw.circle(screen, color, hand_point, 10)
            pygame.draw.circle(screen, (255, 255, 255), hand_point, 4)

        score_text = font_big.render(f"Skor: {score}", True, (100, 70, 120))
        level_text = font_mid.render(f"Level: {level}", True, (120, 85, 145))
        target_val = LEVEL_1_TARGET if level == 1 else LEVEL_2_TARGET
        target_text = font_small.render(f"Hedef: {target_val}", True, (130, 90, 150))
        
        mode_text = font_small.render(
            "KESME AKTIF (isaret acik)" if cut_active else "KESME PASIF (yumruk/kapali)",
            True,
            (255, 90, 140) if cut_active else (140, 140, 140),
        )

        screen.blit(score_text, (24, 20))
        screen.blit(level_text, (28, 78))
        screen.blit(target_text, (30, 118))
        screen.blit(mode_text, (30, 152))

        # Kalp can göstergesi
        for i in range(MAX_LIVES):
            hx = WIDTH - 42 - i * 46
            hy = 40
            color = (255, 80, 140) if i < lives else (180, 165, 180)
            pygame.draw.circle(screen, color, (hx - 8, hy - 2), 10)
            pygame.draw.circle(screen, color, (hx + 8, hy - 2), 10)
            pygame.draw.polygon(screen, color, [(hx - 20, hy), (hx + 20, hy), (hx, hy + 24)])

        # Kamera Görüntüsünü (PiP) sağ alt köşeye çizme
        pip_w, pip_h = 240, 180
        pip_frame = cv2.resize(annotated_frame, (pip_w, pip_h))
        # OpenCV BGR to RGB
        pip_frame = cv2.cvtColor(pip_frame, cv2.COLOR_BGR2RGB)
        pip_surf = pygame.image.frombuffer(pip_frame.tobytes(), pip_frame.shape[1::-1], "RGB")
        
        # Hafif saydamlık için yüzey ayarlama
        pip_surf.set_alpha(200)
        screen.blit(pip_surf, (WIDTH - pip_w - 20, HEIGHT - pip_h - 20))
        
        # Kamera çerçevesi
        pygame.draw.rect(screen, WHITE, (WIDTH - pip_w - 20, HEIGHT - pip_h - 20, pip_w, pip_h), 2, border_radius=4)

        if transition_timer > 0 and game_state == "PLAYING":
            alpha = min(220, int(transition_timer * 2))
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((255, 190, 230, alpha // 3))
            screen.blit(overlay, (0, 0))
            pulse = 1.0 + 0.06 * math.sin(pygame.time.get_ticks() * 0.02)
            txt = font_big.render("LEVEL 2: Daha Hızlı ve Çılgın!", True, HOT_PINK)
            txt = pygame.transform.rotozoom(txt, 0, pulse)
            rect = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            screen.blit(txt, rect)

        if damage_flash > 0:
            alpha = int(110 * (damage_flash / 14))
            flash = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            flash.fill((255, 70, 120, alpha))
            screen.blit(flash, (0, 0))

        # Oyun sonu ekranı
        if game_state in ("WIN", "LOSE"):
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((35, 20, 40, 155))
            screen.blit(overlay, (0, 0))

            wave = math.sin(pygame.time.get_ticks() * 0.009)
            zoom = 1.0 + 0.08 * wave

            if game_state == "WIN":
                txt = font_huge.render("KAZANDIN!", True, MINT)
                shadow = font_huge.render("KAZANDIN!", True, (80, 150, 120))
            else:
                txt = font_huge.render("KAYBETTIN!", True, SOFT_RED)
                shadow = font_huge.render("KAYBETTIN!", True, (140, 70, 70))

            txt = pygame.transform.rotozoom(txt, 0, zoom)
            shadow = pygame.transform.rotozoom(shadow, 0, zoom)
            rect = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30))
            shadow_rect = shadow.get_rect(center=(WIDTH // 2 + 4, HEIGHT // 2 - 24))
            screen.blit(shadow, shadow_rect)
            screen.blit(txt, rect)

            info = font_mid.render("Yeniden başlamak için R", True, LAVENDER if game_state == "WIN" else (255, 190, 190))
            info_rect = info.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 70))
            screen.blit(info, info_rect)

            esc_info = font_small.render("Çıkış: ESC", True, (230, 220, 235))
            esc_rect = esc_info.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 115))
            screen.blit(esc_info, esc_rect)

        pygame.display.flip()

    cap.release()
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
