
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

def kenar_bulma_11x2(arkadas, kus):
    if arkadas is None or kus is None:
        print('Her iki görüntü de yüklenmemiş. 11x2 panel oluşturulamıyor.')
        return None

    def compute_edges(goruntu):
        gray = cv2.cvtColor(goruntu, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        sobelx = cv2.Sobel(blurred, cv2.CV_64F, 1, 0, ksize=3)
        sobelx_norm = cv2.normalize(sobelx, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        sobely = cv2.Sobel(blurred, cv2.CV_64F, 0, 1, ksize=3)
        sobely_norm = cv2.normalize(sobely, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        scharr = cv2.Scharr(blurred, cv2.CV_64F, 1, 0)
        scharr_norm = cv2.normalize(scharr, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        laplacian = cv2.Laplacian(blurred, cv2.CV_64F)
        laplacian_norm = cv2.normalize(laplacian, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        canny_std = cv2.Canny(blurred, 100, 200)
        canny_30_90 = cv2.Canny(blurred, 30, 90)
        canny_50_150 = cv2.Canny(blurred, 50, 150)
        canny_70_210 = cv2.Canny(blurred, 70, 210)
        canny_150_250 = cv2.Canny(blurred, 150, 250)
        return [
            ('Orijinal Gri Ton', gray),
            ('Gaussian Blurred', blurred),
            ('Sobel X', sobelx_norm),
            ('Sobel Y', sobely_norm),
            ('Scharr', scharr_norm),
            ('Laplacian', laplacian_norm),
            ('Canny Standart (100-200)', canny_std),
            ('Canny Esik 30-90', canny_30_90),
            ('Canny Esik 50-150', canny_50_150),
            ('Canny Esik 70-210', canny_70_210),
            ('Canny Esik 150-250', canny_150_250),
        ]

    categories = [
        ('ARKADASLAR', arkadas),
        ('KUS', kus),
    ]

    fig, axes = plt.subplots(2, 11, figsize=(28, 10))
    fig.suptitle('kenar bulma analizi', fontsize=18, fontweight='bold', y=0.98)
    fig.subplots_adjust(top=0.88, hspace=0.45, wspace=0.25)

    for row, (isim, goruntu) in enumerate(categories):
        results = compute_edges(goruntu)
        for col, (title, image) in enumerate(results):
            ax = axes[row, col]
            ax.imshow(image, cmap='gray')
            ax.set_title(f'{isim} - {title}', fontsize=6, pad=6)
            ax.axis('off')

    plt.tight_layout(rect=[0, 0, 1, 0.92])
    plt.show()


# Tek figürde Arkadaşlar ve Kuş görüntülerini 11x2 olarak göster
if arkadaslar is not None and kus is not None:
    kenar_bulma_11x2(arkadaslar, kus)
