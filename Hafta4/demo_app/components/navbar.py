import reflex as rx
from demo_app.style import PIXEL_PANEL, PIXEL_LINE, PIXEL_ACCENT, pixel_button_style

def nav_link(text: str, url: str, active_url: str) -> rx.Component:
    """
    Menüdeki (Navbar) tek bir linki/butonu oluşturan yardımcı fonksiyon.
    Eğer kullanıcının bulunduğu sayfa ile bu butonun linki eşleşiyorsa (aktifse),
    butonun rengini kırmızı (vurgulu) yapar ve altını çizer.
    """
    is_active = (url == active_url)
    
    # Buton stilinin bir kopyasını alıyoruz (Orijinal stili bozmamak için)
    active_style = pixel_button_style.copy()
    
    # Sayfa aktifse uygulanacak özel stil kuralları
    if is_active:
        active_style["color"] = PIXEL_ACCENT
        active_style["text_decoration"] = "underline"
        active_style["text_decoration_thickness"] = "2px"
        active_style["text_underline_offset"] = "4px"
        
    return rx.link(
        rx.button(text, **active_style), 
        href=url, 
        text_decoration="none"
    )

def navbar(active_url: str = "/") -> rx.Component:
    """
    Sitenin en üstünde duran yatay gezinme menüsünü (Navbar) oluşturur.
    Tüm sayfalara kolayca geçiş yapılmasını sağlar.
    """
    return rx.hstack(
        nav_link("Ana Sayfa", "/", active_url),
        nav_link("Hafta 1", "/hafta1", active_url),
        nav_link("Hafta 2", "/hafta2", active_url),
        nav_link("Hafta 3", "/hafta3", active_url),
        nav_link("Sena'nın Minik Projeleri", "/ar-games", active_url),
        nav_link("Sunum", "/sunum", active_url),
        
        # Navbar'ın ekrandaki konumu ve görsel ayarları
        key=active_url,
        width="100%",
        padding="24px 32px",
        background_color=PIXEL_PANEL,
        border_bottom=f"2px solid {PIXEL_LINE}",
        position="sticky", # Sayfa aşağı kaysa bile menü en üstte asılı kalır
        top="0",
        z_index="100", # Diğer tüm elementlerin üstünde görünmesi için
        justify_content="center",
        align_items="center",
        spacing="8",
        box_shadow="0 4px 12px rgba(21, 21, 21, 0.06)",
    )
