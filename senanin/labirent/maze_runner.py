import cv2
import mediapipe as mp
import pygame
import math
import os
import sys

# ============================================================================
# AYARLAR
# ============================================================================
WIDTH, HEIGHT = 1280, 720
FPS = 60
MOVE_SPEED = 3

# Renkler
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# ============================================================================
# DOSYA YOLLARI VE KARAKTER YÜKLEME
# ============================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def load_character(filename, size=(35, 35)):
    filepath = os.path.join(BASE_DIR, filename)
    if os.path.exists(filepath):
        surf = pygame.image.load(filepath).convert_alpha()
        # Önce boyutu küçültelim ki işlem hızlı olsun (scale kullanıyoruz, smoothscale değil ki kenarlar grileşmesin)
        surf = pygame.transform.scale(surf, size)
        
        # Etraftaki beyazlıkları (veya beyaza yakın pikselleri) temizle
        for x in range(surf.get_width()):
            for y in range(surf.get_height()):
                r, g, b, a = surf.get_at((x, y))
                if r > 200 and g > 200 and b > 200:
                    surf.set_at((x, y), (255, 255, 255, 0))
                    
        return surf
    else:
        print(f"[UYARI] Karakter resmi bulunamadı: {filename}")
        surf = pygame.Surface(size)
        surf.fill(RED)
        return surf

# ============================================================================
# BASİT LABİRENT ÜRETİCİ (Eğer resim yoksa test için)
# ============================================================================
def create_test_maze(filename):
    surf = pygame.Surface((WIDTH, HEIGHT))
    surf.fill(BLACK) # Duvarlar siyah
    
    # Yollar beyaz
    pygame.draw.rect(surf, WHITE, (50, 50, 700, 50))    # Üst yol
    pygame.draw.rect(surf, WHITE, (50, 50, 50, 500))    # Sol yol
    pygame.draw.rect(surf, WHITE, (50, 500, 700, 50))   # Alt yol
    pygame.draw.rect(surf, WHITE, (700, 50, 50, 500))   # Sağ yol
    
    # İç yollar
    pygame.draw.rect(surf, WHITE, (200, 200, 400, 50))
    pygame.draw.rect(surf, WHITE, (200, 200, 50, 200))
    pygame.draw.rect(surf, WHITE, (400, 350, 200, 50))
    pygame.draw.rect(surf, WHITE, (550, 200, 50, 200))
    
    pygame.image.save(surf, filename)
    print(f"[BİLGİ] Test labirenti oluşturuldu: {filename}")

# ============================================================================
# EL TAKİBİ (MEDIA PIPE)
# ============================================================================
def get_hand_direction(hand_landmarks):
    # Bilek ve Orta parmak başlangıcı (Avuç içinin yönü)
    wrist = hand_landmarks.landmark[0]
    mcp = hand_landmarks.landmark[9]
    
    # İşaret, Orta, Yüzük parmaklarının açıklığı (Yumruk mu diye anlamak için)
    idx_tip = hand_landmarks.landmark[8]
    idx_pip = hand_landmarks.landmark[6]
    mid_tip = hand_landmarks.landmark[12]
    mid_pip = hand_landmarks.landmark[10]
    
    idx_diff = math.hypot(idx_tip.x - wrist.x, idx_tip.y - wrist.y) - math.hypot(idx_pip.x - wrist.x, idx_pip.y - wrist.y)
    mid_diff = math.hypot(mid_tip.x - wrist.x, mid_tip.y - wrist.y) - math.hypot(mid_pip.x - wrist.x, mid_pip.y - wrist.y)
    
    is_fist = (idx_diff < 0 and mid_diff < 0)
    
    if is_fist:
        return "DUR"
        
    dx = mcp.x - wrist.x
    dy = mcp.y - wrist.y
    
    # Açı hesapla
    if abs(dx) > abs(dy):
        if dx < 0: return "SOL"
        else: return "SAG"
    else:
        if dy < 0: return "YUKARI"
        else: return "ASAGI"

# ============================================================================
# ANA OYUN DÖNGÜSÜ
# ============================================================================
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("El Yönlendirmeli Piksel Labirent")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("comicsansms", 20, bold=True)
    big_font = pygame.font.SysFont("comicsansms", 50, bold=True)

    # Karakter oluştur
    char_surf = load_character("character.png", (35, 35))
    char_rect = char_surf.get_rect()
    char_placed = False
    char_x, char_y = WIDTH // 2, HEIGHT // 2
    game_over = False
    
    # Klasördeki tüm maze*.jpg veya maze*.png dosyalarını bul
    maze_files = [f for f in os.listdir(BASE_DIR) if f.lower().startswith("maze") and f.lower().endswith((".jpg", ".png")) and f != "maze_test.png"]
    maze_files.sort() # İsme göre sırala (maze1, maze2, maze3...)
    
    if not maze_files:
        print("[UYARI] Hic labirent resmi bulunamadi, test labirenti aciliyor.")
        test_maze_path = os.path.join(BASE_DIR, "maze_test.png")
        if not os.path.exists(test_maze_path):
            create_test_maze(test_maze_path)
        maze_files = ["maze_test.png"]

    current_maze_idx = 0

    def load_current_maze():
        nonlocal char_x, char_y, char_placed
        filepath = os.path.join(BASE_DIR, maze_files[current_maze_idx])
        img = pygame.image.load(filepath).convert()
        scaled = pygame.transform.scale(img, (WIDTH, HEIGHT))
        
        # Otomatik başlangıç noktası (Yeşil kare RGB: 34, 177, 76)
        char_placed = False
        for y in range(0, HEIGHT, 10):
            for x in range(0, WIDTH, 10):
                c = scaled.get_at((x, y))
                if abs(c[0] - 34) < 45 and abs(c[1] - 177) < 45 and abs(c[2] - 76) < 45:
                    char_x, char_y = x, y
                    char_placed = True
                    break
            if char_placed:
                break
                
        return scaled

    maze_image = load_current_maze()

    # MediaPipe
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    )
    
    cap = cv2.VideoCapture(0)

    running = True
    while running:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: # Sol tık ile yerleştir
                    char_x, char_y = event.pos
                    char_placed = True
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_RIGHT:
                    # Sonraki labirente geç, en sondayken başa sar
                    current_maze_idx = (current_maze_idx + 1) % len(maze_files)
                    maze_image = load_current_maze()
                    game_over = False
                elif event.key == pygame.K_LEFT:
                    # Önceki labirente geç
                    current_maze_idx = (current_maze_idx - 1) % len(maze_files)
                    maze_image = load_current_maze()
                    game_over = False
        ret, frame = cap.read()
        if not ret:
            break
            
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)
        
        direction = "DUR"
        
        if results.multi_hand_landmarks and results.multi_handedness:
            for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                # SADECE SOL ELİ KONTROL ET
                # Not: Kamera aynalandığı (flip) için MediaPipe'ın "Right" dediği fiziksel olarak "Left" olabilir.
                # Genellikle flip(1) sonrası 'Left' etiketi fiziksel sol eldir, ancak bazen ters çalışabilir.
                label = handedness.classification[0].label
                
                # Hem 'Left' etiketini alalım, test edelim (Bazen kameraya göre değişir)
                if label == "Left": 
                    direction = get_hand_direction(hand_landmarks)
                    break
                    
        # Karakteri hareket ettir
        if char_placed and not game_over and direction != "DUR":
            new_x, new_y = char_x, char_y
            if direction == "SOL": new_x -= MOVE_SPEED
            elif direction == "SAG": new_x += MOVE_SPEED
            elif direction == "YUKARI": new_y -= MOVE_SPEED
            elif direction == "ASAGI": new_y += MOVE_SPEED
            
            # Çarpışma kontrolü (Sınırlar)
            if new_x < 0: new_x = 0
            if new_y < 0: new_y = 0
            if new_x > WIDTH - char_rect.width: new_x = WIDTH - char_rect.width
            if new_y > HEIGHT - char_rect.height: new_y = HEIGHT - char_rect.height
            
            # Çarpışma kontrolü (Renk)
            center_x = int(new_x + char_rect.width / 2)
            center_y = int(new_y + char_rect.height / 2)
            
            if 0 <= center_x < WIDTH and 0 <= center_y < HEIGHT:
                pixel_color = maze_image.get_at((center_x, center_y))
                
                # Duvar kontrolü: Siyah veya çok koyu renkler duvardır
                if pixel_color[0] < 80 and pixel_color[1] < 80 and pixel_color[2] < 80:
                    pass # Duvara çarptı, hareket etme
                else:
                    # Koyu değilse yoldur (beyaz, pembe vs.), hareket et!
                    char_x, char_y = new_x, new_y

        # Hedefe (Pembeye) ulaşma kontrolünü HER KAREDE yap (hareket etmese bile)
        if char_placed and not game_over:
            center_x = int(char_x + char_rect.width / 2)
            center_y = int(char_y + char_rect.height / 2)
            if 0 <= center_x < WIDTH and 0 <= center_y < HEIGHT:
                current_color = maze_image.get_at((center_x, center_y))
                
                # Hedef renk tam olarak: #ff7ede -> (255, 126, 222)
                # JPEG sıkıştırmasından dolayı hafif tölerans (40 birim) bırakıyoruz.
                if abs(current_color[0] - 255) < 40 and abs(current_color[1] - 126) < 40 and abs(current_color[2] - 222) < 40:
                    game_over = True

        # Çizim
        screen.blit(maze_image, (0, 0))
        
        if char_placed:
            screen.blit(char_surf, (char_x, char_y))
            
        # Bilgi Ekranı
        if not char_placed:
            msg = font.render(f"Yesil Baslangic Noktasi Bulunamadi! (Sag/Sol ok ile labirent: {maze_files[current_maze_idx]})", True, RED)
            screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2))
        else:
            if not game_over:
                msg1 = font.render("Elinizi hareket ettirerek minik ayicigi pembe yere goturun!", True, BLACK)
                msg2 = font.render("Labirent Oyununu Degistirmek Icin Yon Tuslarini Kullanin", True, BLACK)
                
                # Yazilarin okunabilmesi icin yari saydam beyaz arka plan
                bg_rect = pygame.Surface((WIDTH, 75), pygame.SRCALPHA)
                bg_rect.fill((255, 255, 255, 200))
                screen.blit(bg_rect, (0, 0))
                
                screen.blit(msg1, (WIDTH//2 - msg1.get_width()//2, 10))
                screen.blit(msg2, (WIDTH//2 - msg2.get_width()//2, 40))
            
        if game_over:
            # Popup Kutusu Boyutları
            popup_w, popup_h = 680, 200
            popup_x, popup_y = (WIDTH - popup_w) // 2, (HEIGHT - popup_h) // 2
            
            # Yarı saydam siyah arka plan
            popup_surf = pygame.Surface((popup_w, popup_h), pygame.SRCALPHA)
            popup_surf.fill((0, 0, 0, 220)) # Koyu gri/siyah şeffaf dolgu
            screen.blit(popup_surf, (popup_x, popup_y))
            
            # Pembe çerçeve (köşeleri yuvarlatılmış)
            pygame.draw.rect(screen, (255, 126, 122), (popup_x, popup_y, popup_w, popup_h), 6, border_radius=20)
            
            # Metin
            win_msg = big_font.render("TEBRIKLER TAMAMLADINIZ!", True, (255, 126, 122))
            shadow = big_font.render("TEBRIKLER TAMAMLADINIZ!", True, WHITE) # Gölgeyi beyaz yapalım biraz parlasın
            
            text_x = popup_x + (popup_w - win_msg.get_width()) // 2
            text_y = popup_y + (popup_h - win_msg.get_height()) // 2
            
            screen.blit(shadow, (text_x + 2, text_y + 2))
            screen.blit(win_msg, (text_x, text_y))
            
        # Küçük Ekran (PiP) Kamera
        # Kamerayı sol alt köşeye yerleştirelim
        cam_surf = pygame.image.frombuffer(rgb_frame.tobytes(), rgb_frame.shape[1::-1], "RGB")
        cam_surf = pygame.transform.scale(cam_surf, (160, 120))
        # Çerçeve çiz
        pygame.draw.rect(screen, WHITE, (8, HEIGHT - 132, 164, 124), 2)
        screen.blit(cam_surf, (10, HEIGHT - 130))
            
        pygame.display.flip()

    cap.release()
    pygame.quit()
    sys.exit(0)

if __name__ == "__main__":
    main()
