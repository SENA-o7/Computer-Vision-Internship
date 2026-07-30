import reflex as rx

# --- RENK PALETİ (Tasarım Sistemi) ---
BG_COLOR = "#f7f4ed"           # Arka plan ana rengi (krem/bej)
TEXT_COLOR = "#2c1a0e"         # Metin rengi (koyu kahverengi)
MUTED_COLOR = "rgba(44, 26, 14, 0.55)"  # Soluk metin rengi

# Pixel Art Teması İçin Özel Renkler
PIXEL_BG = "#f8f3e7"           # Piksel panellerin içi
PIXEL_PANEL = "#efe7d6"        # Gölgeli kutuların zemin rengi
PIXEL_LINE = "#3b2111"         # Kenarlık ve çizgi rengi (koyu piksel sınırı)
PIXEL_ACCENT = "#b1464a"       # Vurgu rengi (kırmızımsı buton hover vb.)
PIXEL_SHADOW = "#cbbda1"       # Piksel sanatına uygun keskin gölge rengi

# --- GENEL UYGULAMA STİLİ ---
# Bu sözlük (dictionary) tüm web sitesinin varsayılan CSS kurallarını barındırır.
style = {
    "background_color": BG_COLOR,
    "color": TEXT_COLOR,
    "font_family": '"Iowan Old Style", "Palatino Linotype", serif',
    "::selection": {  # Kullanıcı bir metni fareyle seçtiğinde uygulanacak renk
        "background_color": PIXEL_ACCENT,
        "color": "white",
    },
}

# --- PİKSEL KUTU STİLİ ---
# İçerikleri (örneğin buton listelerini) sardığımız dış çerçevelerin tasarımı
pixel_box_style = {
    "background_color": PIXEL_PANEL,
    "border": f"2px solid {PIXEL_LINE}",  # Kalın piksel kenarlıkları
    "box_shadow": f"4px 4px 0 {PIXEL_SHADOW}", # Bulanık olmayan keskin gölge efekti
    "padding": "20px",
    "margin_bottom": "20px",
    "position": "relative",
}

# --- BUTON STİLİ ---
# Düz metin tabanlı butonlar için varsayılan tasarım
pixel_button_style = {
    "background": "transparent",
    "border": "none",
    "color": PIXEL_LINE,
    "cursor": "pointer",
    "padding": "10px 16px",
    "font_family": '"Dogica", "Courier New", monospace', # 8-bit yazı tipi
    "font_size": "0.85rem",
    "font_weight": "bold",
    "letter_spacing": "0.1em",
    "text_transform": "uppercase",
    "transition": "color 0.2s, transform 0.2s", # Animasyon geçiş süresi
    "_hover": { # Fare üzerine geldiğindeki tepki (Hover efekti)
        "color": PIXEL_ACCENT,
        "transform": "translateY(-2px)", # Yukarı doğru hafif zıplama
        "text_decoration": "underline",
        "text_decoration_thickness": "2px",
        "text_underline_offset": "4px",
    }
}

# --- ÖZEL İKONLU BUTON BİLEŞENİ ---
def icon_button(text: str, icon_src: str, on_click, width="100%"):
    """
    Yanında 8-bit piksel art bir görsel (ikon) bulunan, 
    özel tasarımlı tıklanabilir butonlar oluşturur.
    
    Parametreler:
    - text: Butonun üzerinde yazacak yazı
    - icon_src: Butonun yanındaki resmin dosya yolu (/assets klasörü içinden)
    - on_click: Butona tıklandığında hangi Python kodunun çalışacağı
    """
    return rx.button(
        rx.hstack(
            rx.image(src=icon_src, width="36px", height="36px", image_rendering="pixelated"),
            rx.text(text, font_weight="bold"),
            align_items="center",
            spacing="3",
            width="100%"
        ),
        on_click=on_click,
        width=width,
        background_color="rgba(255, 255, 255, 0.7)",
        color=TEXT_COLOR,
        border=f"2px solid {PIXEL_LINE}",
        border_radius="4px",
        padding="12px 16px",
        transition="transform 0.1s, background-color 0.1s",
        _hover={
            "transform": "translateY(-2px)",
            "background_color": "white",
            "box_shadow": f"2px 2px 0 {PIXEL_SHADOW}"
        }
    )
