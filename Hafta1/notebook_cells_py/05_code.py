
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

def kontur_detayli_7x2(arkadas, kus):
    if arkadas is None or kus is None:
        print('Her iki görüntü de yüklenmemiş. 7x2 panel oluşturulamıyor.')
        return

    def compute_contour_outputs(goruntu):
        gray = cv2.cvtColor(goruntu, cv2.COLOR_BGR2GRAY)
        _, binary_127 = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        adaptive = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)

        def draw_contours(mask, color):
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            result = goruntu.copy()
            cv2.drawContours(result, contours, -1, color, 2)
            return result

        return [
            ('Orijinal Gri Ton', gray),
            ('Binary (127) Maskesi', binary_127),
            ('Otsu Maskesi', otsu),
            ('Adaptive Gaussian Maskesi', adaptive),
            ('Binary (127) Konturları', draw_contours(binary_127, (0, 255, 0))),
            ('Otsu Konturları', draw_contours(otsu, (255, 0, 0))),
            ('Adaptive Konturları', draw_contours(adaptive, (0, 0, 255))),
        ]

    categories = [
        ('ARKADASLAR', arkadas),
        ('KUS', kus),
    ]

    fig, axes = plt.subplots(2, 7, figsize=(24, 10))
    fig.suptitle('Kontur analizi', fontsize=18, fontweight='bold', y=0.98)
    fig.subplots_adjust(top=0.90, hspace=0.35, wspace=0.20)

    for row, (isim, goruntu) in enumerate(categories):
        outputs = compute_contour_outputs(goruntu)
        for col, (title, image) in enumerate(outputs):
            ax = axes[row, col]
            ax.imshow(image if image.ndim == 2 else cv2.cvtColor(image, cv2.COLOR_BGR2RGB), cmap='gray' if image.ndim == 2 else None)
            ax.set_title(f'{isim} - {title}', fontsize=7, pad=6)
            ax.axis('off')

    plt.tight_layout(rect=[0, 0, 1, 0.92])
    plt.show()


# Tek figürde Arkadaşlar ve Kuş görüntülerini 7x2 olarak göster
if arkadaslar is not None and kus is not None:
    kontur_detayli_7x2(arkadaslar, kus)
