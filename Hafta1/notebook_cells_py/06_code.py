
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



def morfolojik_islemler_outputs(goruntu, isim):
    """
    Görüntüyü gri tonlamaya çevirir, sabit eşikleme ile ikili maske üretir ve
    temel / gelişmiş morfolojik işlemleri uygular.
    """
    # Renkli görüntüyü gri tonlamaya çeviriyorum, çünkü morfolojik işlemler ikili
    # (binary) maske üzerinde daha anlamlı sonuç verir.
    gray = cv2.cvtColor(goruntu, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

    # 5x5 boyutlu temel yapısal eleman (kernel) ile farklı morfolojik operatörleri uyguluyorum.
    kernel_sablon = np.ones((5, 5), np.uint8)

    erosion = cv2.erode(binary, kernel_sablon, iterations=1)
    dilation = cv2.dilate(binary, kernel_sablon, iterations=1)
    opening = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel_sablon)
    closing = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel_sablon)
    gradient = cv2.morphologyEx(binary, cv2.MORPH_GRADIENT, kernel_sablon)
    tophat = cv2.morphologyEx(binary, cv2.MORPH_TOPHAT, kernel_sablon)
    blackhat = cv2.morphologyEx(binary, cv2.MORPH_BLACKHAT, kernel_sablon)

    # Kernel boyutlarının etkisini göstermek için farklı boyutlarda erozyon ve genisleme uyguluyorum.
    kernel_boyutlari = [3, 5, 7, 9]
    erosion_kernels = [
        (f'Erozyon (Kernel: {k}x{k})', cv2.erode(binary, np.ones((k, k), np.uint8), iterations=1))
        for k in kernel_boyutlari
    ]
    dilation_kernels = [
        (f'Genisleme (Kernel: {k}x{k})', cv2.dilate(binary, np.ones((k, k), np.uint8), iterations=1))
        for k in kernel_boyutlari
    ]

    # Görselleştirmek için bu sonuçları başlıklarıyla birlikte liste olarak döndürüyorum.
    return [
        (f'{isim} - Orijinal Binary', binary),
        (f'{isim} - Erozyon', erosion),
        (f'{isim} - Genisleme', dilation),
        (f'{isim} - Acma', opening),
        (f'{isim} - Kapama', closing),
        (f'{isim} - Gradyan', gradient),
        (f'{isim} - Top Hat', tophat),
        (f'{isim} - Black Hat', blackhat),
        *[(f'{isim} - {title}', image) for title, image in erosion_kernels],
        *[(f'{isim} - {title}', image) for title, image in dilation_kernels],
    ]


def morfolojik_islemler_8x4(arkadas, kus):
    if arkadas is None or kus is None:
        print('Her iki görüntü de yok. 8x4 panel gösterilemiyor.')
        return

    arkadas_outputs = morfolojik_islemler_outputs(arkadas, 'Ark.')
    kus_outputs = morfolojik_islemler_outputs(kus, 'Kus')
    outputs = arkadas_outputs + kus_outputs

    fig, axes = plt.subplots(4, 8, figsize=(28, 16))
    fig.suptitle('Morfolojik işlem analizi', fontsize=20, fontweight='bold', y=0.99)
    fig.subplots_adjust(top=0.92, hspace=0.30, wspace=0.18)

    for idx, (title, image) in enumerate(outputs):
        row = idx // 8
        col = idx % 8
        ax = axes[row, col]
        if image.ndim == 2:
            ax.imshow(image, cmap='gray')
        else:
            ax.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        ax.set_title(title, fontsize=8, pad=5)
        ax.axis('off')

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.show()


# Yazdigim morfolojik analiz fonksiyonunu test ediyorum
if arkadaslar is not None and kus is not None:
    morfolojik_islemler_8x4(arkadaslar, kus)
