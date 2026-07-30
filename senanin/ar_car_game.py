import cv2
import mediapipe as mp
import pygame
import random
import math
import sys

# ============================================================
# AYARLAR
# ============================================================
WIDTH, HEIGHT = 1280, 720
FPS = 60

ROAD_TOP_W = 320
ROAD_BOTTOM_W = 1080
ROAD_HORIZON_Y = 95
ROAD_BOTTOM_Y = HEIGHT

CAR_BASE_W = 88
CAR_BASE_H = 152
CAR_Y = HEIGHT - 165

GOLD_SIZE = 28
BASE_SCROLL_SPEED = 5.0
FAST_MULTIPLIER = 2.0

PINCH_THRESHOLD = 0.045
OPEN_EXTENDED_THRESHOLD = 0.020
FIST_FOLDED_THRESHOLD = 0.012

JUMP_DURATION = 0.55
JUMP_IMMUNE_DURATION = 0.50

# Renkler
BG_TOP = (88, 182, 255)
BG_BOTTOM = (20, 124, 212)
SKY_ACCENT = (210, 235, 255)
ROAD_DARK = (58, 58, 64)
ROAD_EDGE = (232, 232, 236)
LANE_COLOR = (255, 245, 120)
SIDE_WALL = (110, 120, 150)
SIDE_WALL_LIGHT = (170, 180, 210)
RAIL_COLOR = (175, 190, 210)
COIN_COLOR = (255, 210, 20)
COIN_HIGHLIGHT = (255, 245, 170)
CAR_RED = (225, 44, 44)
CAR_DARK = (28, 30, 35)
CAR_GLASS = (164, 214, 245)
CAR_HIGHLIGHT = (255, 140, 140)
CAR_HEADLIGHT = (255, 250, 190)
CAR_TAILLIGHT = (255, 90, 90)
WHEEL_DARK = (20, 20, 25)
WHEEL_RIM = (160, 170, 180)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (80, 255, 100)
RED = (255, 80, 80)
ORANGE = (255, 130, 30)


# ============================================================
# YARDIMCI FONKSİYONLAR (Çizim ve Matematiksel Hesaplamalar)
# Bu bölümdeki fonksiyonlar oyunun 3 boyutlu görünümünü (perspektif)
# ve ekrandaki nesnelerin (araba, engel, yol) çizimini yönetir.
# ============================================================
def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def draw_vertical_gradient(surface, top_color, bottom_color):
    h = surface.get_height()
    w = surface.get_width()
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(top_color[0] + (bottom_color[0] - top_color[0]) * t)
        g = int(top_color[1] + (bottom_color[1] - top_color[1]) * t)
        b = int(top_color[2] + (bottom_color[2] - top_color[2]) * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (w, y))


def road_half_width_at(y):
    t = (y - ROAD_HORIZON_Y) / max(1, (ROAD_BOTTOM_Y - ROAD_HORIZON_Y))
    t = clamp(t, 0.0, 1.0)
    w = ROAD_TOP_W + (ROAD_BOTTOM_W - ROAD_TOP_W) * t
    return w * 0.5


def lane_center_x_at(y, lane_index, lane_count=3):
    # lane_index: 0,1,2
    half_w = road_half_width_at(y)
    left_x = WIDTH * 0.5 - half_w
    lane_w = (half_w * 2) / lane_count
    return left_x + lane_w * (lane_index + 0.5)


def draw_car(surface, x, y, scale=1.0, jumping=False, tilt_angle=0.0):
    car_w = int(CAR_BASE_W * scale)
    car_h = int(CAR_BASE_H * scale)

    shadow_offset = int(28 * scale) if jumping else int(14 * scale)
    shadow_w = int(car_w * (1.05 if jumping else 1.12))
    shadow_h = max(10, int(24 * scale * (0.82 if jumping else 1.0)))

    shadow = pygame.Surface((shadow_w, shadow_h), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 98), (0, 0, shadow_w, shadow_h))
    surface.blit(shadow, (x - shadow_w // 2, y + car_h // 2 + shadow_offset))

    surf_size = int(max(car_w, car_h) * 1.8)
    car_surf = pygame.Surface((surf_size, surf_size), pygame.SRCALPHA)
    cx, cy = surf_size // 2, surf_size // 2

    body_w = int(car_w * 0.82)
    body_h = int(car_h * 0.96)
    body_rect = pygame.Rect(cx - body_w // 2, cy - body_h // 2, body_w, body_h)

    # Ana gövde
    pygame.draw.rect(car_surf, CAR_RED, body_rect, border_radius=max(8, int(22 * scale)))
    pygame.draw.rect(car_surf, CAR_DARK, body_rect, 3, border_radius=max(8, int(22 * scale)))

    # Kaput ve bagaj vurguları
    hood_rect = pygame.Rect(body_rect.x + int(body_w * 0.08), body_rect.y + int(body_h * 0.06), int(body_w * 0.84), int(body_h * 0.18))
    rear_rect = pygame.Rect(body_rect.x + int(body_w * 0.1), body_rect.bottom - int(body_h * 0.24), int(body_w * 0.8), int(body_h * 0.14))
    pygame.draw.rect(car_surf, CAR_HIGHLIGHT, hood_rect, border_radius=max(4, int(10 * scale)))
    pygame.draw.rect(car_surf, (180, 35, 35), rear_rect, border_radius=max(4, int(10 * scale)))

    # Tavan kabini
    cabin_w = int(body_w * 0.62)
    cabin_h = int(body_h * 0.42)
    cabin_rect = pygame.Rect(cx - cabin_w // 2, cy - int(body_h * 0.16), cabin_w, cabin_h)
    pygame.draw.rect(car_surf, (200, 45, 45), cabin_rect, border_radius=max(6, int(14 * scale)))

    # Ön ve arka cam
    windshield = pygame.Rect(cabin_rect.x + int(cabin_w * 0.08), cabin_rect.y + int(cabin_h * 0.05), int(cabin_w * 0.84), int(cabin_h * 0.4))
    rear_window = pygame.Rect(cabin_rect.x + int(cabin_w * 0.12), cabin_rect.bottom - int(cabin_h * 0.43), int(cabin_w * 0.76), int(cabin_h * 0.34))
    pygame.draw.rect(car_surf, CAR_GLASS, windshield, border_radius=max(3, int(8 * scale)))
    pygame.draw.rect(car_surf, CAR_GLASS, rear_window, border_radius=max(3, int(8 * scale)))

    # Yan panel çizgileri
    panel_y1 = body_rect.y + int(body_h * 0.36)
    panel_y2 = body_rect.y + int(body_h * 0.64)
    pygame.draw.line(car_surf, (245, 110, 110), (body_rect.x + int(body_w * 0.12), panel_y1), (body_rect.right - int(body_w * 0.12), panel_y1), max(1, int(2 * scale)))
    pygame.draw.line(car_surf, (160, 32, 32), (body_rect.x + int(body_w * 0.12), panel_y2), (body_rect.right - int(body_w * 0.12), panel_y2), max(1, int(2 * scale)))

    # Far ve stoplar
    light_r = max(4, int(6 * scale))
    pygame.draw.circle(car_surf, CAR_HEADLIGHT, (body_rect.left + int(body_w * 0.24), body_rect.top + int(body_h * 0.09)), light_r)
    pygame.draw.circle(car_surf, CAR_HEADLIGHT, (body_rect.right - int(body_w * 0.24), body_rect.top + int(body_h * 0.09)), light_r)
    pygame.draw.circle(car_surf, CAR_TAILLIGHT, (body_rect.left + int(body_w * 0.24), body_rect.bottom - int(body_h * 0.1)), light_r)
    pygame.draw.circle(car_surf, CAR_TAILLIGHT, (body_rect.right - int(body_w * 0.24), body_rect.bottom - int(body_h * 0.1)), light_r)

    # Tekerlekler
    wheel_r = max(5, int(9 * scale))
    wheel_positions = [
        (body_rect.left + int(body_w * 0.18), body_rect.y + int(body_h * 0.22)),
        (body_rect.right - int(body_w * 0.18), body_rect.y + int(body_h * 0.22)),
        (body_rect.left + int(body_w * 0.18), body_rect.bottom - int(body_h * 0.22)),
        (body_rect.right - int(body_w * 0.18), body_rect.bottom - int(body_h * 0.22)),
    ]
    for wx, wy in wheel_positions:
        pygame.draw.circle(car_surf, WHEEL_DARK, (wx, wy), wheel_r)
        pygame.draw.circle(car_surf, WHEEL_RIM, (wx, wy), max(2, wheel_r // 2))

    rotated_car = pygame.transform.rotate(car_surf, tilt_angle)
    rect = rotated_car.get_rect(center=(x, y))
    surface.blit(rotated_car, rect)


def draw_obstacle(surface, x, y, size, obstacle_type):
    """
    Ekrana engelleri çizer. İki tip engel vardır:
    1. "solid": Zıplanamayan kalın beton bariyer. Çarparsanız hasar alırsınız.
    2. "jumpable": Üzerinden zıplanabilen turuncu koni/bariyer.
    """
    if obstacle_type == "solid":
        # Zıplanamaz engel: kalın blok bariyer
        body_w = int(size * 1.9)
        body_h = int(size * 1.35)
        body_rect = pygame.Rect(int(x - body_w // 2), int(y - body_h), body_w, body_h)

        pygame.draw.rect(surface, (70, 75, 90), body_rect, border_radius=max(6, size // 5))
        pygame.draw.rect(surface, CAR_DARK, body_rect, 3, border_radius=max(6, size // 5))

        stripe_h = max(6, int(body_h * 0.22))
        stripe_rect = pygame.Rect(body_rect.x + int(body_w * 0.08), body_rect.y + int(body_h * 0.38), int(body_w * 0.84), stripe_h)
        pygame.draw.rect(surface, RED, stripe_rect, border_radius=4)
        pygame.draw.rect(surface, WHITE, stripe_rect, 2, border_radius=4)
    else:
        # Zıplanabilir engel: koni/bariyer
        body_w = int(size * 1.55)
        body_h = int(size * 1.8)

        base_rect = pygame.Rect(int(x - body_w // 2), int(y - body_h * 0.25), body_w, int(body_h * 0.35))
        cone_points = [
            (x, int(y - body_h)),
            (int(x - body_w * 0.42), int(y - body_h * 0.25)),
            (int(x + body_w * 0.42), int(y - body_h * 0.25)),
        ]

        pygame.draw.polygon(surface, ORANGE, cone_points)
        pygame.draw.polygon(surface, CAR_DARK, cone_points, 3)
        pygame.draw.rect(surface, (255, 150, 45), base_rect, border_radius=max(5, size // 6))
        pygame.draw.rect(surface, CAR_DARK, base_rect, 3, border_radius=max(5, size // 6))

        stripe_rect = pygame.Rect(base_rect.x + int(body_w * 0.1), base_rect.y + int(base_rect.h * 0.25), int(body_w * 0.8), int(base_rect.h * 0.38))
        pygame.draw.rect(surface, WHITE, stripe_rect, border_radius=max(3, size // 8))
        pygame.draw.rect(surface, CAR_DARK, stripe_rect, 2, border_radius=max(3, size // 8))


def finger_open_score(hand_landmarks):
    # 4 parmak (index, middle, ring, pinky) için "açık" ölçümü
    wrist = hand_landmarks.landmark[0]
    open_count = 0
    pairs = [(8, 6), (12, 10), (16, 14), (20, 18)]
    for tip_i, pip_i in pairs:
        tip = hand_landmarks.landmark[tip_i]
        pip = hand_landmarks.landmark[pip_i]
        tip_d = math.hypot(tip.x - wrist.x, tip.y - wrist.y)
        pip_d = math.hypot(pip.x - wrist.x, pip.y - wrist.y)
        if (tip_d - pip_d) > OPEN_EXTENDED_THRESHOLD:
            open_count += 1
    return open_count


def finger_fold_score(hand_landmarks):
    # Yumruk tahmini için kıvrık parmak sayısı
    wrist = hand_landmarks.landmark[0]
    folded_count = 0
    pairs = [(8, 6), (12, 10), (16, 14), (20, 18)]
    for tip_i, pip_i in pairs:
        tip = hand_landmarks.landmark[tip_i]
        pip = hand_landmarks.landmark[pip_i]
        tip_d = math.hypot(tip.x - wrist.x, tip.y - wrist.y)
        pip_d = math.hypot(pip.x - wrist.x, pip.y - wrist.y)
        if (tip_d - pip_d) < FIST_FOLDED_THRESHOLD:
            folded_count += 1
    return folded_count


def detect_gestures(hand_landmarks):
    """
    MediaPipe'tan gelen el iskeleti (21 nokta) verisini kullanarak
    kullanıcının hangi el hareketini yaptığını tespit eder.
    
    Dönüş Değerleri:
    - is_pinch: Başparmak ve işaret parmağı birleşik mi? (Zıplama)
    - is_open_hand: El tamamen açık mı? (Durdurma/Pause)
    - is_fist: El yumruk şeklinde mi? (Hızlanma/Boost)
    - index_tip: İşaret parmağının ucunun koordinatları (Sağ/Sol yönlendirme)
    """
    index_tip = hand_landmarks.landmark[8]
    index_pip = hand_landmarks.landmark[6]
    thumb_tip = hand_landmarks.landmark[4]
    wrist = hand_landmarks.landmark[0]

    pinch_dist = math.hypot(index_tip.x - thumb_tip.x, index_tip.y - thumb_tip.y)
    is_pinch = pinch_dist < PINCH_THRESHOLD

    open_count = finger_open_score(hand_landmarks)
    folded_count = finger_fold_score(hand_landmarks)

    # İşaret parmağının kıvrık olup olmadığını kontrol et (yumruk için şart)
    i_tip_d = math.hypot(index_tip.x - wrist.x, index_tip.y - wrist.y)
    i_pip_d = math.hypot(index_pip.x - wrist.x, index_pip.y - wrist.y)
    index_is_folded = (i_tip_d - i_pip_d) < FIST_FOLDED_THRESHOLD

    is_open_hand = open_count >= 4
    # Sadece en az 3 parmak kapalıysa VE işaret parmağı da kapalıysa yumruktur
    is_fist = folded_count >= 3 and index_is_folded and not is_open_hand

    # Eger sistem bunun kesinlikle bir yumruk olduguna karar verdiyse,
    # basparmak isaret parmagina degse bile bu bir Pinch (cimdik) degildir!
    if is_fist:
        is_pinch = False

    return is_pinch, is_open_hand, is_fist, index_tip


# ============================================================
# OYUN
# ============================================================
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("AR Car Runner - Hand Control")
    clock = pygame.time.Clock()

    font_ui = pygame.font.SysFont("arial", 28, bold=True)
    font_score = pygame.font.SysFont("arial", 74, bold=True)

    cap = cv2.VideoCapture(0)

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7,
    )

    # Araba ve oyun durumu
    car_x = WIDTH // 2
    score = 0

    scroll_offset = 0.0
    lane_dash_phase = 0.0

    coins = []
    coin_spawn_timer = 0.0
    next_coin_spawn = random.uniform(0.55, 1.05)

    obstacles = []
    obstacle_spawn_timer = 0.0
    next_obstacle_spawn = random.uniform(1.5, 3.0)

    particles = []  # [x, y, radius, alpha, color]
    hit_flash_timer = 0.0
    car_tilt = 0.0
    target_x = WIDTH // 2

    paused_by_open_hand = False
    speed_multiplier = 1.0

    # Jump state
    is_jumping = False
    jump_time = 0.0
    immune_timer = 0.0
    pinch_ready = True

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        # ---------------- Camera ----------------
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)

        # Varsayılan gesture durumları
        hand_seen = False
        pinch = False
        open_hand = False
        fist = False

        if results.multi_hand_landmarks:
            hand_seen = True
            hand = results.multi_hand_landmarks[0]
            
            # El hareketlerini analiz et
            pinch, open_hand, fist, index_tip = detect_gestures(hand)

            # --- SAĞ/SOL KONTROLÜ (İşaret Parmağı ile) ---
            import numpy as np
            # Kameradaki işaret parmağının X eksenindeki konumunu oyun ekranına uyarlıyoruz.
            # Parmağı çok uçlara götürmemek için [0.25 - 0.75] aralığını baz alıyoruz.
            target_x = int(np.interp(index_tip.x, [0.25, 0.75], [0, WIDTH]))

            # Arabanın sağa/sola kayarken yumuşak (smooth) hareket etmesi için
            # direkt yeni konuma atlamak yerine mevcut konumla yeni konum arasında geçiş yapıyoruz.
            prev_x = car_x
            car_x = int(0.22 * target_x + 0.78 * car_x)
            car_x = clamp(car_x, 130, WIDTH - 130)

            # Eğim (tilt) hesabı: Araba sağa kayarken sola yatması için fiziksel bir detay
            tilt_target = (prev_x - car_x) * 0.4
            tilt_target = clamp(tilt_target, -25, 25)
            car_tilt = 0.15 * tilt_target + 0.85 * car_tilt
        else:
            car_tilt = 0.9 * car_tilt  # Sıfıra dön

        paused_by_open_hand = hand_seen and open_hand
        speed_multiplier = FAST_MULTIPLIER if (hand_seen and fist and not paused_by_open_hand) else 1.0

        # Jump tetikleme (pinch)
        if pinch and pinch_ready and not is_jumping:
            is_jumping = True
            jump_time = 0.0
            immune_timer = JUMP_IMMUNE_DURATION
            pinch_ready = False
        elif not pinch:
            pinch_ready = True

        jump_arc = 0.0
        jump_forward_offset = 0
        if is_jumping:
            jump_time += dt
            t_norm = clamp(jump_time / JUMP_DURATION, 0.0, 1.0)
            jump_arc = math.sin(t_norm * math.pi)
            # Zıplarken yol boyunca biraz "öne" gitme etkisi (ekranda yukarı)
            jump_forward_offset = int(46 * jump_arc)
            if jump_time >= JUMP_DURATION:
                is_jumping = False
                jump_time = 0.0
                jump_arc = 0.0
                jump_forward_offset = 0

        if immune_timer > 0:
            immune_timer -= dt

        if hit_flash_timer > 0:
            hit_flash_timer -= dt

        # ---------------- Update world ----------------
        game_flow_speed = 0.0 if paused_by_open_hand else BASE_SCROLL_SPEED * speed_multiplier

        scroll_offset += game_flow_speed
        lane_dash_phase = (lane_dash_phase + game_flow_speed) % 120

        # Spawn logic
        if not paused_by_open_hand:
            coin_spawn_timer += dt
            if coin_spawn_timer >= next_coin_spawn:
                coin_spawn_timer = 0.0
                next_coin_spawn = random.uniform(0.45, 0.95) / max(1.0, speed_multiplier * 0.9)
                lane = random.randint(0, 2)
                coin_y = ROAD_HORIZON_Y + 15
                coins.append({"lane": lane, "y": coin_y, "x": lane_center_x_at(coin_y, lane)})

            obstacle_spawn_timer += dt
            if obstacle_spawn_timer >= next_obstacle_spawn:
                obstacle_spawn_timer = 0.0
                next_obstacle_spawn = random.uniform(1.5, 3.5) / max(1.0, speed_multiplier * 0.8)
                lane = random.randint(0, 2)
                obs_y = ROAD_HORIZON_Y + 15
                obstacle_type = "solid" if random.random() < 0.35 else "jumpable"
                obstacles.append({"lane": lane, "y": obs_y, "x": lane_center_x_at(obs_y, lane), "type": obstacle_type})

            # Duman Partikülleri
            if speed_multiplier > 1.0 or random.random() < 0.3:
                particles.append([car_x + random.randint(-20, 20), CAR_Y + int(CAR_BASE_H * 0.4),
                                  random.uniform(5, 12), 200, (200, 200, 200)])

        car_rect = pygame.Rect(
            car_x - CAR_BASE_W // 2,
            (CAR_Y - jump_forward_offset) - CAR_BASE_H // 2,
            CAR_BASE_W,
            CAR_BASE_H
        )

        # Coins
        new_coins = []
        for c in coins:
            c["y"] += game_flow_speed
            c["x"] = lane_center_x_at(c["y"], c["lane"])
            coin_rect = pygame.Rect(int(c["x"] - GOLD_SIZE // 2), int(c["y"] - GOLD_SIZE // 2), GOLD_SIZE, GOLD_SIZE)

            if car_rect.colliderect(coin_rect):
                score += 1
                continue
            if c["y"] < HEIGHT + 40:
                new_coins.append(c)
        coins = new_coins

        # Engeller
        new_obstacles = []
        for o in obstacles:
            o["y"] += game_flow_speed
            o["x"] = lane_center_x_at(o["y"], o["lane"])

            # Daha büyük engel boyutu
            obs_size = int(44 * (0.36 + (o["y"] / HEIGHT) * 0.8))
            obs_rect = pygame.Rect(
                int(o["x"] - obs_size * 0.78),
                int(o["y"] - obs_size * 1.45),
                int(obs_size * 1.56),
                int(obs_size * 1.75)
            )

            if car_rect.colliderect(obs_rect):
                obstacle_type = o.get("type", "jumpable")
                # jumpable: zıplayınca geçilir | solid: zıplansa da çarpar
                collision_hits = (obstacle_type == "solid") or (not is_jumping)
                if collision_hits and immune_timer <= 0:
                    score = max(0, score - 3)
                    immune_timer = JUMP_IMMUNE_DURATION * 1.5
                    hit_flash_timer = 0.3
                    continue  # Engeli yokediyoruz

            if o["y"] < HEIGHT + 60:
                new_obstacles.append(o)
        obstacles = new_obstacles

        # Particles Update
        new_particles = []
        for p in particles:
            p[1] += dt * 80  # Aşağı doğru (arkaya) kayma
            p[2] += dt * 15  # Büyüme
            p[3] -= dt * 250  # Solma
            if p[3] > 0:
                new_particles.append(p)
        particles = new_particles

        # ---------------- Draw ----------------
        draw_vertical_gradient(screen, BG_TOP, BG_BOTTOM)

        # Ufuk ışık bandı
        pygame.draw.ellipse(screen, SKY_ACCENT, (WIDTH // 2 - 330, ROAD_HORIZON_Y - 26, 660, 52), 2)

        # Yol perspektifi
        road_poly = [
            (WIDTH // 2 - ROAD_TOP_W // 2, ROAD_HORIZON_Y),
            (WIDTH // 2 + ROAD_TOP_W // 2, ROAD_HORIZON_Y),
            (WIDTH // 2 + ROAD_BOTTOM_W // 2, ROAD_BOTTOM_Y),
            (WIDTH // 2 - ROAD_BOTTOM_W // 2, ROAD_BOTTOM_Y),
        ]

        left_side_poly = [
            (0, ROAD_HORIZON_Y + 20),
            (WIDTH // 2 - ROAD_TOP_W // 2, ROAD_HORIZON_Y),
            (WIDTH // 2 - ROAD_BOTTOM_W // 2, ROAD_BOTTOM_Y),
            (0, HEIGHT),
        ]
        right_side_poly = [
            (WIDTH, ROAD_HORIZON_Y + 20),
            (WIDTH // 2 + ROAD_TOP_W // 2, ROAD_HORIZON_Y),
            (WIDTH // 2 + ROAD_BOTTOM_W // 2, ROAD_BOTTOM_Y),
            (WIDTH, HEIGHT),
        ]

        pygame.draw.polygon(screen, SIDE_WALL, left_side_poly)
        pygame.draw.polygon(screen, SIDE_WALL, right_side_poly)
        pygame.draw.polygon(screen, ROAD_DARK, road_poly)
        pygame.draw.polygon(screen, ROAD_EDGE, road_poly, 4)

        # Subway-surfers benzeri yan panel blokları ve ray çizgileri
        panel_step = 85
        panel_h = 42
        start_y = ROAD_HORIZON_Y + int(scroll_offset % panel_step)
        y = start_y
        while y < HEIGHT + panel_h:
            hw = road_half_width_at(y)
            left_road_x = int(WIDTH // 2 - hw)
            right_road_x = int(WIDTH // 2 + hw)
            panel_w = int(50 + (y / HEIGHT) * 130)

            left_rect = pygame.Rect(left_road_x - panel_w, int(y), panel_w - 8, int(panel_h + (y / HEIGHT) * 22))
            right_rect = pygame.Rect(right_road_x + 8, int(y), panel_w - 8, int(panel_h + (y / HEIGHT) * 22))
            pygame.draw.rect(screen, SIDE_WALL_LIGHT, left_rect, border_radius=6)
            pygame.draw.rect(screen, SIDE_WALL_LIGHT, right_rect, border_radius=6)

            rail_w = max(2, int(2 + (y / HEIGHT) * 4))
            pygame.draw.line(screen, RAIL_COLOR, (left_road_x - 10, int(y)), (left_road_x - panel_w + 5, int(y + panel_h * 0.6)), rail_w)
            pygame.draw.line(screen, RAIL_COLOR, (right_road_x + 10, int(y)), (right_road_x + panel_w - 5, int(y + panel_h * 0.6)), rail_w)

            y += panel_step

        # Şerit çizgileri
        for lane_div in [1, 2]:
            top_x = WIDTH // 2 - ROAD_TOP_W // 2 + lane_div * (ROAD_TOP_W / 3)
            bottom_x = WIDTH // 2 - ROAD_BOTTOM_W // 2 + lane_div * (ROAD_BOTTOM_W / 3)
            pygame.draw.line(screen, (220, 220, 220), (int(top_x), ROAD_HORIZON_Y), (int(bottom_x), ROAD_BOTTOM_Y), 2)

        # Orta kesik çizgiler (hareket hissi)
        dash_len = 34
        gap = 26
        y = ROAD_HORIZON_Y + (lane_dash_phase % (dash_len + gap))
        while y < HEIGHT + 40:
            x1 = WIDTH // 2
            x2 = WIDTH // 2
            pygame.draw.line(screen, LANE_COLOR, (x1, int(y)), (x2, int(y + dash_len)), 4)
            y += dash_len + gap

        # Coinler
        for c in coins:
            cx, cy = int(c["x"]), int(c["y"])
            r = max(8, int(GOLD_SIZE * 0.5 * (0.55 + (cy / HEIGHT) * 0.7)))

            # 3D Dönme efekti (Genişlik değişimi)
            spin_w = max(4, int(r * 2 * abs(math.sin(pygame.time.get_ticks() * 0.003 + cy * 0.01))))

            glow = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*COIN_COLOR, 55), (r * 2, r * 2), int(r * 1.8))
            screen.blit(glow, (cx - r * 2, cy - r * 2))

            pygame.draw.ellipse(screen, COIN_COLOR, (cx - spin_w // 2, cy - r, spin_w, r * 2))
            pygame.draw.ellipse(screen, COIN_HIGHLIGHT, (cx - spin_w // 4, cy - r * 0.7, max(1, spin_w // 2), r))

        # Engeller
        for o in obstacles:
            cx, cy = int(o["x"]), int(o["y"])
            size = max(14, int(44 * (0.36 + (cy / HEIGHT) * 0.8)))
            draw_obstacle(screen, cx, cy, size, o.get("type", "jumpable"))

        # Particles (Duman)
        for p in particles:
            px, py, pr, palpha, pcolor = p
            pr_int = int(pr)
            if pr_int > 0:
                p_surf = pygame.Surface((pr_int * 2, pr_int * 2), pygame.SRCALPHA)
                pygame.draw.circle(p_surf, (*pcolor, int(palpha)), (pr_int, pr_int), pr_int)
                screen.blit(p_surf, (int(px - pr_int), int(py - pr_int)))

        # Jump animasyon parametresi
        jump_lift = 0
        car_scale = 1.0
        if is_jumping:
            jump_lift = int(72 * jump_arc)
            car_scale = 1.0 + 0.22 * jump_arc

        draw_car(screen, car_x, CAR_Y - jump_lift, scale=car_scale, jumping=is_jumping, tilt_angle=car_tilt)

        # Zıplama kalkan göstergesi
        if immune_timer > 0:
            pygame.draw.circle(screen, (120, 255, 255), (car_x, CAR_Y - jump_lift),
                               int(62 + 12 * math.sin(pygame.time.get_ticks() * 0.01)), 3)

        # Hasar Flaş Efekti
        if hit_flash_timer > 0:
            flash_alpha = int(255 * (hit_flash_timer / 0.3))
            flash_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            flash_surf.fill((255, 0, 0, min(120, flash_alpha)))
            screen.blit(flash_surf, (0, 0))

        # PiP kamera (sol üst)
        pip_w, pip_h = 250, 170
        pip_frame = cv2.resize(frame, (pip_w, pip_h))
        pip_frame = cv2.cvtColor(pip_frame, cv2.COLOR_BGR2RGB)
        pip_surf = pygame.image.frombuffer(pip_frame.tobytes(), pip_frame.shape[1::-1], "RGB")
        screen.blit(pip_surf, (16, 16))
        pygame.draw.rect(screen, WHITE, (16, 16, pip_w, pip_h), 2, border_radius=6)

        # Skor ekran ortasında
        score_text = font_score.render(str(score), True, WHITE)
        score_shadow = font_score.render(str(score), True, BLACK)
        sx = WIDTH // 2 - score_text.get_width() // 2
        sy = 18
        screen.blit(score_shadow, (sx + 3, sy + 3))
        screen.blit(score_text, (sx, sy))

        # Durum metni
        if paused_by_open_hand:
            st = font_ui.render("OPEN HAND: DURDU", True, GREEN)
            screen.blit(st, (WIDTH - st.get_width() - 20, 20))
        elif hand_seen and fist:
            st = font_ui.render("FIST: 2X HIZ", True, RED)
            screen.blit(st, (WIDTH - st.get_width() - 20, 20))
        else:
            st = font_ui.render("INDEX X: SAG/SOL KONTROL", True, WHITE)
            screen.blit(st, (WIDTH - st.get_width() - 20, 20))

        help_txt = font_ui.render("Pinch: Zıpla  |  Open Hand: Durdur  |  Yumruk: Hızlan", True, WHITE)
        screen.blit(help_txt, (WIDTH // 2 - help_txt.get_width() // 2, HEIGHT - 42))

        obs_hint = font_ui.render("Turuncu engel: ziplanir  |  Kirmizi bantli blok: ziplanamaz (sag/sol kac)", True, WHITE)
        screen.blit(obs_hint, (WIDTH // 2 - obs_hint.get_width() // 2, HEIGHT - 74))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                    running = False

        pygame.display.flip()

    cap.release()
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
