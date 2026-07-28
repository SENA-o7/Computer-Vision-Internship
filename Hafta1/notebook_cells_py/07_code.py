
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

arkadaslar = goruntu_oku('medya/arkadaslar.jpg')
kus = goruntu_oku('medya/kus.jpg')

def temel_donusum_islemleri(goruntu, isim):
    """
    Hafta 1 calismam kapsaminda; goruntu uzerinde yeniden boyutlandirma (resize),
    aynalama (flip) ve dondurme (rotate) gibi temel donusum islemlerini
    ayni figurde 6x2 duzenli panelde gösteriyorum.
    """
    if goruntu is None:
        print(f"Hata: {isim} goruntusu bos oldugu icin donusum islemleri uygulanamadi.")
        return None

    # Orijinal boyutu kucultme islemi
    yukseklik, genislik = goruntu.shape[:2]
    hedef_genislik = 600
    olcek = hedef_genislik / genislik
    hedef_yukseklik = int(yukseklik * olcek)
    kucultulmus = cv2.resize(goruntu, (hedef_genislik, hedef_yukseklik), interpolation=cv2.INTER_AREA)

    # Ayna islemleri
    yatay_flip = cv2.flip(kucultulmus, 1)
    dikey_flip = cv2.flip(kucultulmus, 0)

    # Dondurme islemleri
    dondurulmus_90 = cv2.rotate(kucultulmus, cv2.ROTATE_90_CLOCKWISE)
    dondurulmus_180 = cv2.rotate(kucultulmus, cv2.ROTATE_180)
    dondurulmus_270 = cv2.rotate(kucultulmus, cv2.ROTATE_90_COUNTERCLOCKWISE)

    return {
        "kucultulmus": kucultulmus,
        "yatay_flip": yatay_flip,
        "dikey_flip": dikey_flip,
        "dondurulmus_90": dondurulmus_90,
        "dondurulmus_180": dondurulmus_180,
        "dondurulmus_270": dondurulmus_270,
    }


def temel_donusum_6x2(arkadas, kus):
    if arkadas is None or kus is None:
        print('Her iki görüntü de yüklü değil. 6x2 panel oluşturulamıyor.')
        return

    ark = temel_donusum_islemleri(arkadas, 'Ark.')
    kus_veri = temel_donusum_islemleri(kus, 'Kus')

    titles = [
        'Kucultulmus',
        'Yatay Aynalama',
        'Dikey Aynalama',
        '90 Derece',
        '180 Derece',
        '270 Derece',
    ]

    ark_images = [
        ark['kucultulmus'],
        ark['yatay_flip'],
        ark['dikey_flip'],
        ark['dondurulmus_90'],
        ark['dondurulmus_180'],
        ark['dondurulmus_270'],
    ]

    kus_images = [
        kus_veri['kucultulmus'],
        kus_veri['yatay_flip'],
        kus_veri['dikey_flip'],
        kus_veri['dondurulmus_90'],
        kus_veri['dondurulmus_180'],
        kus_veri['dondurulmus_270'],
    ]

    fig, axes = plt.subplots(2, 6, figsize=(24, 10))
    fig.suptitle('Temel dönüşüm işlemleri - 6x2', fontsize=18, fontweight='bold', y=0.99)
    fig.subplots_adjust(top=0.92, hspace=0.25, wspace=0.25)

    for col, title in enumerate(titles):
        ax = axes[0, col]
        ax.imshow(cv2.cvtColor(ark_images[col], cv2.COLOR_BGR2RGB))
        ax.set_title(f'Ark. - {title}', fontsize=9)
        ax.axis('off')

        ax = axes[1, col]
        ax.imshow(cv2.cvtColor(kus_images[col], cv2.COLOR_BGR2RGB))
        ax.set_title(f'Kus - {title}', fontsize=9)
        ax.axis('off')

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.show()


# Yazdigim temel donusum fonksiyonunu tek bir 6x2 panelde gösteriyorum
if arkadaslar is not None and kus is not None:
    temel_donusum_6x2(arkadaslar, kus)
