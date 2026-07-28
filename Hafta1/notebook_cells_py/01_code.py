
from pathlib import Path
import os
import cv2
import numpy as np
import matplotlib.pyplot as plt
ROOT_DIR = Path(__file__).resolve().parent.parent

def resolve_path(relative_path):
    path = Path(relative_path)
    if not path.is_absolute():
        path = ROOT_DIR / relative_path
    return path

def goruntu_oku(dosya_adi):
    dosya_path = resolve_path(dosya_adi)
    if not dosya_path.exists():
        print(f"'{dosya_adi}' dosyasi bulunamadi: {dosya_path}")
        return None
    goruntu = cv2.imread(str(dosya_path))
    if goruntu is None:
        print(f"Hata: Goruntu okunamadi veya bozuk: {dosya_path}")
        return None
    return goruntu

def goruntu_goster(goruntu, baslik=''):
    if goruntu is None:
        return
    rgb_goruntu = cv2.cvtColor(goruntu, cv2.COLOR_BGR2RGB)
    plt.figure(figsize=(6, 6))
    plt.imshow(rgb_goruntu)
    plt.title(baslik)
    plt.axis('off')
    plt.show()


def goruntu_uzaylari_8x2(arkadas, kus):
    if arkadas is None or kus is None:
        print('Her iki goruntu de yuklenmedigi icin 8x2 panel olusturulamadi.')
        return

    def mk_rgb(img):
        return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    def mk_hsv(img):
        return cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    def mk_lab(img):
        return cv2.cvtColor(img, cv2.COLOR_BGR2LAB)

    def mk_yuv(img):
        return cv2.cvtColor(img, cv2.COLOR_BGR2YUV)

    def hsv_to_rgb(hsv_img):
        return cv2.cvtColor(hsv_img, cv2.COLOR_HSV2RGB)

    def lab_to_rgb(lab_img):
        return cv2.cvtColor(lab_img, cv2.COLOR_LAB2RGB)

    def yuv_to_rgb(yuv_img):
        return cv2.cvtColor(yuv_img, cv2.COLOR_YUV2RGB)

    def panel_images(goruntu):
        rgb = mk_rgb(goruntu)
        gray = cv2.cvtColor(goruntu, cv2.COLOR_BGR2GRAY)
        hsv = mk_hsv(goruntu)
        lab = mk_lab(goruntu)
        yuv = mk_yuv(goruntu)
        return [
            rgb,
            gray,
            hsv_to_rgb(hsv),
            hsv[:, :, 0],
            hsv[:, :, 1],
            hsv[:, :, 2],
            lab_to_rgb(lab),
            yuv_to_rgb(yuv),
        ]

    titles = [
        'RGB',
        'Gri',
        'HSV (RGB Görünüm)',
        'HSV - Hue',
        'HSV - Saturation',
        'HSV - Value',
        'LAB (RGB Görünüm)',
        'YUV (RGB Görünüm)',
    ]

    rows = [
        (arkadas, 'Arkadaslar'),
        (kus, 'Kus'),
    ]

    fig, axes = plt.subplots(2, 8, figsize=(32, 10))
    fig.suptitle('Goruntuyu Farkli Renk Uzaylarina Donusturme', fontsize=18, fontweight='bold')

    for row_index, (goruntu, isim) in enumerate(rows):
        imgs = panel_images(goruntu)
        for col_index, (img, title) in enumerate(zip(imgs, titles)):
            ax = axes[row_index, col_index]
            if img.ndim == 2:
                ax.imshow(img, cmap='gray')
            else:
                ax.imshow(img)
            ax.set_title(f'{isim} - {title}', fontsize=10)
            ax.axis('off')

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.show()


arkadaslar = goruntu_oku('medya/arkadaslar.jpg')
kus = goruntu_oku('medya/kus.jpg')

def renk_uzayi_ayri_goster(goruntu, isim):
    """
    Hafta 1 calismam kapsaminda, goruntuyu farkli renk uzaylarina donusturuyorum
    ve her birini matplotlib pencerelerini birlestirmeden, ayri sayfalar/satirlar
    halinde detayli aciklamalariyla ekrana basiyorum.Daha iyi anlayabilmek için her birini ayrı ayrı ekrana bastırdım.
    """
    if goruntu is None:
        print(f"Hata: {isim} goruntusu bos oldugu icin donusturulemedi.")
        return None, None, None

    print(f" {isim} ICIN RENK UZAYI DONUSUMLERI ")
   

    # 1. ORİJİNAL RGB DÖNÜŞÜMÜ
    # OpenCV varsayilan olarak BGR okudugu icin resmi ilk olarak standart RGB'ye ceviriyorum.
    rgb = cv2.cvtColor(goruntu, cv2.COLOR_BGR2RGB)
    print("\n[1] RGB (Kirmizi, Yesil, Mavi) Renk Uzayi")
    print("-> Aciklama: Standart ana renk kanalinin birlesimidir. Insan gozunun algisina en yakin formattir.")
    plt.figure(figsize=(7, 7))
    plt.imshow(rgb)
    plt.title(f"{isim} - RGB")
    plt.axis('off')
    plt.show()

    # 2. GRİ TONLAMA (GRAYSCALE) DÖNÜŞÜMÜ
    # Renk bilgisini tamamen atip sadece yogunluk/parlaklik verisini tutuyorum.
    gray = cv2.cvtColor(goruntu, cv2.COLOR_BGR2GRAY)
    print("\n[2] Gri Tonlama (Grayscale) Uzayi")
    print("-> Aciklama: Islem yukunu azaltmak, kenar ve kontur bulma adimlarini hizlandirmak icin renkleri eliyorum.")
    plt.figure(figsize=(7, 7))
    plt.imshow(gray, cmap='gray')
    plt.title(f"{isim} - Gri Tonlama")
    plt.axis('off')
    plt.show()

    # 3. HSV DÖNÜŞÜMÜ
    # Renk tonu, doygunluk ve parlaklik degerlerini ayiriyorum.
    hsv = cv2.cvtColor(goruntu, cv2.COLOR_BGR2HSV)
    print("\n[3] HSV (Hue, Saturation, Value) Renk Uzayi")
    print("-> Aciklama: Isik degisimlerinden etkilenmeden renk maskelemesi (nesne tespiti) yapabilmek icin bu uzayi kullaniyorum.")
    plt.figure(figsize=(7, 7))
    plt.imshow(hsv)
    plt.title(f"{isim} - HSV Genel Gorunum")
    plt.axis('off')
    plt.show()

    # HSV BILESENLERINI AYRI AYRI INCELIYORUM 
    print(f"\n {isim} - HSV Bileşenlerinin Ayri Analizi ")

    # Hue (Renk Tonu) Kanali
    print("\n-> HSV - Hue (Renk Tonu) Kanali [Matplotlib 'hsv' haritasiyla]")
    print("   Not: Renk pigmentinin ozunu temsil eder. OpenCV'de 0-180 arasinda deger alir.")
    plt.figure(figsize=(7, 7))
    plt.imshow(hsv[:, :, 0], cmap='hsv')
    plt.title(f"{isim} - HSV: Hue (Renk Tonu)")
    plt.axis('off')
    plt.show()

    # Saturation (Doygunluk) Kanali
    print("\n-> HSV - Saturation (Doygunluk) Kanali")
    print("   Not: Rengin ne kadar canli veya soluk (griye yakin) oldugunu gosterir. 0-255 arasindadir.")
    plt.figure(figsize=(7, 7))
    plt.imshow(hsv[:, :, 1], cmap='gray')
    plt.title(f"{isim} - HSV: Saturation (Doygunluk)")
    plt.axis('off')
    plt.show()

    # Value (Parlaklik) Kanali
    print("\n-> HSV - Value (Parlaklik) Kanali")
    print("   Not: Pikselin isik yogunlugunu belirtir. Golge ve parlama analizlerinde cok isime yarar. 0-255 arasindadir.")
    plt.figure(figsize=(7, 7))
    plt.imshow(hsv[:, :, 2], cmap='gray')
    plt.title(f"{isim} - HSV: Value (Parlaklik)")
    plt.axis('off')
    plt.show()

    # 4. LAB DÖNÜŞÜMÜ
    # Isik ve renk kanallarini tamamen birbirinden ayiran uzay.
    lab = cv2.cvtColor(goruntu, cv2.COLOR_BGR2LAB)
    print("\n[4] LAB (Lightness, A, B) Renk Uzayi")
    print("-> Aciklama: L parlakligi, A yesil-kirmizi dengesini, B ise mavi-sari dengesini tutar. Cihazlardan bagimsiz renk analizi saglar.")
    plt.figure(figsize=(7, 7))
    plt.imshow(lab)
    plt.title(f"{isim} - LAB")
    plt.axis('off')
    plt.show()

    # 5. YUV DÖNÜŞÜMÜ
    # Parlaklik (Y) ve Renklilik (UV) bilesenleri.
    yuv = cv2.cvtColor(goruntu, cv2.COLOR_BGR2YUV)
    print("\n[5] YUV (Luminance, Chrominance) Renk Uzayi")
    print("-> Aciklama: Video sikistirma ve sinyal iletim standartlarinda (PAL/NTSC) kullanilan, parlaklik ve renk farki tabanli uzaydir.")
    plt.figure(figsize=(7, 7))
    plt.imshow(yuv)
    plt.title(f"{isim} - YUV")
    plt.axis('off')
    plt.show()

    return rgb, gray, hsv ,lab ,yuv


# 8x2 panel olarak iki goruntunun renk uzaylarini goster
if arkadaslar is not None and kus is not None:
    goruntu_uzaylari_8x2(arkadaslar, kus)
