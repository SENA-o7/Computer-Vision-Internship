import cv2
import mediapipe as mp
import pygame
import random
import math
import sys

"""
AR Yapboz Oyunu (Jigsaw Puzzle AR)
----------------------------------
Bu oyunda kamera görüntüsünden 2 elinizle çerçeve (makas) yapıp kameradaki
bir alanı kesersiniz. Daha sonra bu kesilen resim parçalara (yapboz) bölünür.
Ekrana dağılan parçaları parmaklarınızla çimdik (pinch) yaparak sürükleyip 
doğru yerlerine oturtmaya (snap) çalışırsınız.
"""

# ============================================================================
# AYARLAR
# ============================================================================
WIDTH, HEIGHT = 1024, 768
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 140, 255)
RED = (255, 0, 0)
YELLOW = (255, 220, 0)

# Oyunun Aşamaları (Durum Makinesi / State Machine)
STATE_FRAMING = 0 # 1. Aşama: Kamera açık, ellerle çerçeve yapıp fotoğraf çekme modu
STATE_PLAYING = 1 # 2. Aşama: Parçalar dağıldı, kullanıcı yapbozu çözmeye çalışıyor
STATE_WON = 2     # 3. Aşama: Tüm parçalar doğru yerine oturdu, oyun bitti

PUZZLE_SIZE = 450
GRID_SIZE = 3
PIECE_SIZE = PUZZLE_SIZE // GRID_SIZE
SNAP_DIST = 40
PINCH_THRESHOLD = 0.05
PINCH_CLOSE_FRAMES_REQUIRED = 4
MIN_CROP_SIZE = 90
FRAME_EMA_ALPHA = 0.35
MIN_FRAME_ANCHOR_DIST = 40


class Piece:
    def __init__(self, image, target_x, target_y):
        self.image = image
        self.target_pos = (target_x, target_y)
        self.rect = self.image.get_rect()
        self.is_locked = False


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def norm_to_px(lm):
    return int(lm.x * WIDTH), int(lm.y * HEIGHT)


def rect_from_corners(x1, y1, x2, y2):
    min_x = min(x1, x2)
    min_y = min(y1, y2)
    max_x = max(x1, x2)
    max_y = max(y1, y2)

    min_x = clamp(min_x, 0, WIDTH - 1)
    min_y = clamp(min_y, 0, HEIGHT - 1)
    max_x = clamp(max_x, 1, WIDTH)
    max_y = clamp(max_y, 1, HEIGHT)

    w = max_x - min_x
    h = max_y - min_y
    return pygame.Rect(min_x, min_y, w, h)


def smooth_point(prev_pt, new_pt, alpha=FRAME_EMA_ALPHA):
    if prev_pt is None:
        return float(new_pt[0]), float(new_pt[1])
    px, py = prev_pt
    nx, ny = new_pt
    sx = alpha * nx + (1.0 - alpha) * px
    sy = alpha * ny + (1.0 - alpha) * py
    return sx, sy


def is_pinch_closed(hand_landmarks):
    thumb = hand_landmarks.landmark[4]
    index = hand_landmarks.landmark[8]
    dist = math.hypot(thumb.x - index.x, thumb.y - index.y)
    return dist < PINCH_THRESHOLD, thumb, index


def create_puzzle_pieces(camera_surf, crop_rect):
    """
    Kullanıcının iki eliyle belirlediği dikdörtgen alanı (crop_rect) kameradan keser
    ve bunu GRID_SIZE (örn: 3x3 = 9) kadar ufak parçalara bölerek yapboz parçası (Piece) nesneleri oluşturur.
    """
    cx, cy, cw, ch = crop_rect

    x1 = max(0, cx)
    y1 = max(0, cy)
    x2 = min(WIDTH, cx + cw)
    y2 = min(HEIGHT, cy + ch)

    valid_w = x2 - x1
    valid_h = y2 - y1

    if valid_w < MIN_CROP_SIZE or valid_h < MIN_CROP_SIZE:
        print(f"[HATA] Cok kucuk bir alan secildi: {valid_w}x{valid_h}")
        return None

    # O anki kameradan "Subsurface" (alt-yüzey) alarak fotoğrafı kesiyoruz.
    crop_surf = camera_surf.subsurface((x1, y1, valid_w, valid_h)).copy()
    
    # Kesilen fotoğrafı yapboz tahtasının boyutuna (450x450) sündürüyoruz (scale)
    crop_surf = pygame.transform.scale(crop_surf, (PUZZLE_SIZE, PUZZLE_SIZE))

    pieces = []

    board_start_x = (WIDTH - PUZZLE_SIZE) // 2
    board_start_y = (HEIGHT - PUZZLE_SIZE) // 2

    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            px = col * PIECE_SIZE
            py = row * PIECE_SIZE

            piece_img = crop_surf.subsurface((px, py, PIECE_SIZE, PIECE_SIZE)).copy()

            target_x = board_start_x + px
            target_y = board_start_y + py
            piece = Piece(piece_img, target_x, target_y)

            if random.choice([True, False]):
                left_max = max(12, board_start_x - PIECE_SIZE - 12)
                piece.rect.x = random.randint(10, left_max)
            else:
                right_min = min(WIDTH - PIECE_SIZE - 12, board_start_x + PUZZLE_SIZE + 10)
                piece.rect.x = random.randint(right_min, WIDTH - PIECE_SIZE - 10)

            piece.rect.y = random.randint(10, HEIGHT - PIECE_SIZE - 10)
            pieces.append(piece)

    return pieces


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("AR Yapboz - Makas ile Kes, Pinch ile Oyna")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("comicsansms", 24, bold=True)
    big_font = pygame.font.SysFont("comicsansms", 56, bold=True)

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7,
    )

    cap = cv2.VideoCapture(0)

    state = STATE_FRAMING
    pieces = []
    dragging_piece = None

    board_start_x = (WIDTH - PUZZLE_SIZE) // 2
    board_start_y = (HEIGHT - PUZZLE_SIZE) // 2
    board_rect = pygame.Rect(board_start_x, board_start_y, PUZZLE_SIZE, PUZZLE_SIZE)

    dual_pinch_closed_frames = 0

    # Framing anchor smoothing
    smooth_left_anchor = None
    smooth_right_anchor = None

    running = True
    while running:
        clock.tick(FPS)

        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)

        cam_surf = pygame.image.frombuffer(rgb_frame.tobytes(), rgb_frame.shape[1::-1], "RGB")
        cam_surf = pygame.transform.scale(cam_surf, (WIDTH, HEIGHT))
        screen.blit(cam_surf, (0, 0))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                    running = False
                elif event.key == pygame.K_r:
                    state = STATE_FRAMING
                    pieces = []
                    dragging_piece = None
                    dual_pinch_closed_frames = 0

        if state == STATE_FRAMING:
            left_hand = None
            right_hand = None
            detected_hands = []

            if results.multi_hand_landmarks:
                detected_hands = list(results.multi_hand_landmarks)

                # 1. YÖNTEM: MediaPipe'ın kendi Sol/Sağ el tahmini (Handedness) ile eşle
                if results.multi_handedness:
                    for h_landmarks, h_handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                        label = h_handedness.classification[0].label
                        if label == "Left" and left_hand is None:
                            left_hand = h_landmarks
                        elif label == "Right" and right_hand is None:
                            right_hand = h_landmarks

                # 2. YÖNTEM (Fallback): Eğer MediaPipe ellerin sağ mı sol mu olduğunu karıştırırsa (bazen olur),
                # Ellerin ekrandaki X koordinatlarına bak. Solda duran el Left, sağda duran el Right olsun.
                if len(detected_hands) >= 2 and (left_hand is None or right_hand is None):
                    hand_with_anchor = []
                    for h in detected_hands[:2]:
                        ix, iy = norm_to_px(h.landmark[8])
                        ax = ix
                        ay = iy
                        hand_with_anchor.append((ax, ay, h))

                    hand_with_anchor.sort(key=lambda t: t[0])
                    left_hand = hand_with_anchor[0][2]
                    right_hand = hand_with_anchor[1][2]

            if left_hand is not None and right_hand is not None:
                l_index = left_hand.landmark[8]
                l_middle = left_hand.landmark[12]
                r_index = right_hand.landmark[8]
                r_middle = right_hand.landmark[12]

                raw_left_anchor = (
                    l_index.x * WIDTH,
                    l_index.y * HEIGHT,
                )
                raw_right_anchor = (
                    r_index.x * WIDTH,
                    r_index.y * HEIGHT,
                )

                smooth_left_anchor = smooth_point(smooth_left_anchor, raw_left_anchor)
                smooth_right_anchor = smooth_point(smooth_right_anchor, raw_right_anchor)

                left_anchor_x, left_anchor_y = int(smooth_left_anchor[0]), int(smooth_left_anchor[1])
                right_anchor_x, right_anchor_y = int(smooth_right_anchor[0]), int(smooth_right_anchor[1])

                anchor_dist = math.hypot(right_anchor_x - left_anchor_x, right_anchor_y - left_anchor_y)
                crop_rect = rect_from_corners(left_anchor_x, left_anchor_y, right_anchor_x, right_anchor_y)

                if anchor_dist >= MIN_FRAME_ANCHOR_DIST:
                    if crop_rect.width >= MIN_CROP_SIZE and crop_rect.height >= MIN_CROP_SIZE:
                        pygame.draw.rect(screen, WHITE, crop_rect, 3)
                    else:
                        pygame.draw.rect(screen, YELLOW, crop_rect, 3)
                else:
                    pygame.draw.rect(screen, YELLOW, crop_rect, 2)

                left_closed, left_thumb, left_idx = is_pinch_closed(left_hand)
                right_closed, right_thumb, right_idx = is_pinch_closed(right_hand)

                lt = norm_to_px(left_thumb)
                li = norm_to_px(left_idx)
                rt = norm_to_px(right_thumb)
                ri = norm_to_px(right_idx)

                line_color_left = GREEN if left_closed else RED
                line_color_right = GREEN if right_closed else RED

                pygame.draw.line(screen, line_color_left, lt, li, 4 if left_closed else 3)
                pygame.draw.line(screen, line_color_right, rt, ri, 4 if right_closed else 3)

                pygame.draw.circle(screen, BLUE, (left_anchor_x, left_anchor_y), 8)
                pygame.draw.circle(screen, BLUE, (right_anchor_x, right_anchor_y), 8)



                if anchor_dist < MIN_FRAME_ANCHOR_DIST:
                    d_txt = font.render("Eller cok yakin, kareyi buyutmek icin ac.", True, YELLOW)
                    screen.blit(d_txt, (WIDTH // 2 - d_txt.get_width() // 2, 58))
                elif crop_rect.width < MIN_CROP_SIZE or crop_rect.height < MIN_CROP_SIZE:
                    size_warn = font.render("Kare cok kucuk, biraz daha buyut.", True, YELLOW)
                    screen.blit(size_warn, (WIDTH // 2 - size_warn.get_width() // 2, 58))

                if left_closed and right_closed and anchor_dist >= MIN_FRAME_ANCHOR_DIST:
                    dual_pinch_closed_frames += 1
                else:
                    dual_pinch_closed_frames = 0

                if dual_pinch_closed_frames >= PINCH_CLOSE_FRAMES_REQUIRED:
                    if crop_rect.width >= MIN_CROP_SIZE and crop_rect.height >= MIN_CROP_SIZE:
                        new_pieces = create_puzzle_pieces(cam_surf, crop_rect)
                        if new_pieces:
                            pieces = new_pieces
                            state = STATE_PLAYING
                            dragging_piece = None
                    dual_pinch_closed_frames = 0
            else:
                dual_pinch_closed_frames = 0
                smooth_left_anchor = None
                smooth_right_anchor = None
                txt = font.render("Lutfen iki elini de goster (handedness fallback aktif).", True, RED)
                screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, 35))

        elif state == STATE_PLAYING or state == STATE_WON:
            is_pinching = False
            pinch_x, pinch_y = 0, 0

            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    thumb = hand_landmarks.landmark[4]
                    index = hand_landmarks.landmark[8]

                    dist = math.hypot(thumb.x - index.x, thumb.y - index.y)
                    if dist < PINCH_THRESHOLD:
                        is_pinching = True
                        pinch_x = int(((thumb.x + index.x) / 2) * WIDTH)
                        pinch_y = int(((thumb.y + index.y) / 2) * HEIGHT)
                        break

            # OYUN MODU (Yapboz parçalarını sürükleme)
            if state == STATE_PLAYING:
                if is_pinching:
                    # Eğer kullanıcı çimdik yapıyorsa ve elinde henüz bir parça yoksa:
                    if dragging_piece is None:
                        # Çimdik yapılan koordinatta (pinch_x, pinch_y) bir yapboz parçası var mı diye kontrol et
                        for piece in reversed(pieces):
                            # Eğer parça yerine henüz kilitlenmemişse ve parmağımız o parçanın üzerindeyse onu tut.
                            if not piece.is_locked and piece.rect.collidepoint((pinch_x, pinch_y)):
                                dragging_piece = piece
                                break

                    # Elimde bir parça varsa, parçanın merkezini parmağımla aynı yere eşitle (sürükle/drag).
                    if dragging_piece:
                        dragging_piece.rect.center = (pinch_x, pinch_y)
                else:
                    # Kullanıcı çimdiği bıraktıysa (parça düştü)
                    if dragging_piece:
                        tx, ty = dragging_piece.target_pos
                        
                        # Parçanın düştüğü yer, asıl olması gereken (hedef) yere yeterince yakın mı?
                        dist_to_target = math.hypot(dragging_piece.rect.x - tx, dragging_piece.rect.y - ty)

                        # SNAP MEKANİZMASI: Belli bir mesafeden (SNAP_DIST = 40px) daha yakınsa parçayı hedef yuvaya "mıknatıs" gibi oturt.
                        if dist_to_target < SNAP_DIST:
                            dragging_piece.rect.topleft = (tx, ty)
                            dragging_piece.is_locked = True # Parça kilitlendi, artık hareket ettirilemez!

                        dragging_piece = None

            if is_pinching:
                pygame.draw.circle(screen, GREEN, (pinch_x, pinch_y), 15)
            elif results.multi_hand_landmarks:
                hand_landmarks = results.multi_hand_landmarks[0]
                px = int(hand_landmarks.landmark[8].x * WIDTH)
                py = int(hand_landmarks.landmark[8].y * HEIGHT)
                pygame.draw.circle(screen, RED, (px, py), 10)

        if state == STATE_PLAYING or state == STATE_WON:
            s = pygame.Surface((PUZZLE_SIZE, PUZZLE_SIZE), pygame.SRCALPHA)
            s.fill((0, 0, 0, 100))
            screen.blit(s, board_rect.topleft)
            pygame.draw.rect(screen, WHITE, board_rect, 2)

            for i in range(1, GRID_SIZE):
                x = board_start_x + i * PIECE_SIZE
                y = board_start_y + i * PIECE_SIZE
                pygame.draw.line(screen, WHITE, (x, board_start_y), (x, board_start_y + PUZZLE_SIZE), 1)
                pygame.draw.line(screen, WHITE, (board_start_x, y), (board_start_x + PUZZLE_SIZE, y), 1)

            for piece in pieces:
                screen.blit(piece.image, piece.rect.topleft)
                if piece.is_locked:
                    pygame.draw.rect(screen, GREEN, piece.rect, 2)
                else:
                    pygame.draw.rect(screen, RED, piece.rect, 1)

            if state == STATE_PLAYING and all(piece.is_locked for piece in pieces):
                state = STATE_WON

            if state == STATE_WON:
                txt = big_font.render("TEBRIKLER! YAPBOZ TAMAMLANDI!", True, GREEN)
                shadow = big_font.render("TEBRIKLER! YAPBOZ TAMAMLANDI!", True, BLACK)
                screen.blit(shadow, (WIDTH // 2 - txt.get_width() // 2 + 3, HEIGHT // 2 - 50 + 3))
                screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, HEIGHT // 2 - 50))

                info = font.render("Yeniden baslamak icin 'R' tusuna basin", True, WHITE)
                screen.blit(info, (WIDTH // 2 - info.get_width() // 2, HEIGHT // 2 + 30))


        pygame.display.flip()

    cap.release()
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
