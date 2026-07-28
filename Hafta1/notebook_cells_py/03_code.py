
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

def threshold_detayli_6x5(arkadas, kus):
    if arkadas is None or kus is None:
        print('Her iki görüntü de yüklenmemiş. 6x5 panel oluşturulamıyor.')
        return

    def threshold_variants(gray):
        _, t_binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        _, t_binary_inv = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)
        _, t_trunc = cv2.threshold(gray, 127, 255, cv2.THRESH_TRUNC)
        _, t_tozero = cv2.threshold(gray, 127, 255, cv2.THRESH_TOZERO)
        _, t_tozero_inv = cv2.threshold(gray, 127, 255, cv2.THRESH_TOZERO_INV)
        otsu_thresh, t_otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        t_adapt_mean = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 11, 2)
        t_adapt_gauss = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
        return {
            'Orijinal (Gri Ton)': gray,
            'THRESH_BINARY': t_binary,
            'THRESH_BINARY_INV': t_binary_inv,
            'THRESH_TRUNC': t_trunc,
            'THRESH_TOZERO': t_tozero,
            'THRESH_TOZERO_INV': t_tozero_inv,
            'OTSU': t_otsu,
            'ADAPTIVE_MEAN': t_adapt_mean,
            'ADAPTIVE_GAUSSIAN': t_adapt_gauss,
        }, otsu_thresh

    def fixed_thresholds(gray):
        thresholds = [50, 100, 150, 200]
        return [(f'Sabit Esik: {th}', cv2.threshold(gray, th, 255, cv2.THRESH_BINARY)[1]) for th in thresholds]

    def histogram_images(gray):
        hist_gray = cv2.calcHist([gray], [0], None, [256], [0, 256]).flatten()
        kumulatif = np.cumsum(hist_gray)
        kumulatif = kumulatif / kumulatif[-1] * 100
        return hist_gray, kumulatif

    categories = [
        ('ARKADAŞLAR FOTOGRAFI', arkadas),
        ('KUS FOTOGRAFI', kus),
    ]

    fig, axes = plt.subplots(6, 5, figsize=(22, 24))
    fig.suptitle('Threshold Analizi: Farklı Eşik Yöntemleri ve Histogramlar', fontsize=20, fontweight='bold', y=0.98)
    fig.subplots_adjust(top=0.92, hspace=0.55, wspace=0.35)

    for img_index, (isim, goruntu) in enumerate(categories):
        gray = cv2.cvtColor(goruntu, cv2.COLOR_BGR2GRAY)
        variants, otsu_thresh = threshold_variants(gray)
        fixed = fixed_thresholds(gray)
        hist_gray, kumulatif = histogram_images(gray)

        plots = [
            ('Orijinal (Gri Ton)', variants['Orijinal (Gri Ton)']),
            ('THRESH_BINARY', variants['THRESH_BINARY']),
            ('THRESH_BINARY_INV', variants['THRESH_BINARY_INV']),
            ('THRESH_TRUNC', variants['THRESH_TRUNC']),
            ('THRESH_TOZERO', variants['THRESH_TOZERO']),
            ('THRESH_TOZERO_INV', variants['THRESH_TOZERO_INV']),
            (f'OTSU (Eşik: {otsu_thresh:.0f})', variants['OTSU']),
            ('ADAPTIVE_MEAN', variants['ADAPTIVE_MEAN']),
            ('ADAPTIVE_GAUSSIAN', variants['ADAPTIVE_GAUSSIAN']),
        ]
        plots.extend(fixed)
        plots.append(('Gri Histogram', hist_gray))
        plots.append(('Kümülatif Histogram', kumulatif))

        for plot_index, (title, image) in enumerate(plots):
            row = img_index * 3 + plot_index // 5
            col = plot_index % 5
            ax = axes[row, col]

            if 'Histogram' in title:
                ax.plot(image, color='black' if 'Gri' in title else 'blue', linewidth=1.0)
                ax.set_title(f'{isim} - {title}', fontsize=8, pad=8)
                ax.set_xlabel('Piksel Değeri', fontsize=7)
                ax.set_ylabel('Frekans' if 'Gri' in title else 'Kümülatif (%)', fontsize=7)
                ax.tick_params(axis='both', labelsize=6)
                ax.grid(True, alpha=0.3)
            else:
                ax.imshow(image, cmap='gray')
                ax.set_title(f'{isim} - {title}', fontsize=8, pad=8)
                ax.axis('off')

    for empty_row in range(4, 6):
        for empty_col in range(5):
            if empty_row >= len(axes):
                break
            if axes[empty_row, empty_col].has_data() is False:
                axes[empty_row, empty_col].axis('off')

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.show()


# 6x5 formatta tüm threshold seçeneklerini tek seferde gösterelim
if arkadaslar is not None and kus is not None:
    threshold_detayli_6x5(arkadaslar, kus)
