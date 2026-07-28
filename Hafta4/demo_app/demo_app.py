"""
================================================================================
BU DOSYA NE İÇİN YAZILDI? (demo_app.py)
================================================================================
Bu dosya Reflex uygulamamızın ana giriş kapısıdır (Entry Point).
Web sitemizdeki tüm farklı sayfaları (Hafta 1, Hafta 2 vb.) burada birleştirir 
ve her bir sayfanın hangi adreste (URL) çalışacağını belirler (Routing). 
Eğer bu dosya olmasaydı, sayfalarımız birbirinden kopuk olurdu ve uygulama ayağa kalkamazdı.
================================================================================
"""
import reflex as rx
from .style import style

# --- SAYFA İÇE AKTARIMLARI (IMPORTS) ---
# Diğer klasörlerde tasarladığımız sayfaları (Hafta 1, Ana Sayfa vb.) burada projeye dahil ediyoruz.
from .pages.index import index
from .pages.hafta1 import hafta1
from .pages.hafta2 import hafta2
from .pages.hafta3 import hafta3
from .pages.ar_games import ar_games
from .pages.sunum import sunum

# --- UYGULAMA OLUŞTURMA VE STİL ATAMASI ---
# Reflex uygulamamızı başlatıyoruz. Tüm projenin genel stilini (style.py) ve 
# retro yazı tiplerimizi barındıran (fonts.css) dosyasını tüm projeye entegre ediyoruz.
app = rx.App(style=style, stylesheets=["/fonts.css"])

# --- SAYFA YÖNLENDİRMELERİ (ROUTING) ---
# Hangi sayfanın hangi uzantıyla açılacağını burada tanımlıyoruz (Örn: localhost:3000/hafta1)
# 'title' parametresi ile web tarayıcısının sekmesinde görünecek olan profesyonel isimleri ayarlıyoruz.
app.add_page(index, route="/", title="Staj Demosu") # Kök dizin (route="/") Ana Sayfayı temsil eder.
app.add_page(hafta1, route="/hafta1", title="Hafta 1 - Temel CV")
app.add_page(hafta2, route="/hafta2", title="Hafta 2 - Video Sayma")
app.add_page(hafta3, route="/hafta3", title="Hafta 3 - YOLO")
app.add_page(ar_games, route="/ar-games", title="Sena'nın Minik Projeleri")
app.add_page(sunum, route="/sunum", title="Sunum")
