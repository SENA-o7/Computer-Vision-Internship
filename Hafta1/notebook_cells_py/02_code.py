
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

def histogram_goster(goruntu, isim):
    """
    Görüntünün renk histogramlarını gösterir.
    """
    if goruntu is None:
        return
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle(f'{isim}: Renk Histogramları ve Dağılım', fontsize=18, fontweight='bold')
    
    # Renkli histogram
    renkler = ('b', 'g', 'r')
    for i, renk in enumerate(renkler):
        hist = cv2.calcHist([goruntu], [i], None, [256], [0, 256])
        axes[0, 0].plot(hist, color=renk, label=f'{renk.upper()} kanalı', linewidth=2)
    
    axes[0, 0].set_title('Renkli Histogram (BGR)', fontsize=12)
    axes[0, 0].set_xlabel('Piksel Değeri')
    axes[0, 0].set_ylabel('Frekans')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # Gri tonlama histogramı
    gray = cv2.cvtColor(goruntu, cv2.COLOR_BGR2GRAY)
    hist_gray = cv2.calcHist([gray], [0], None, [256], [0, 256])
    axes[0, 1].plot(hist_gray, color='black', linewidth=2)
    axes[0, 1].fill_between(range(256), 0, hist_gray.flatten(), alpha=0.3)
    axes[0, 1].set_title('Gri Tonlama Histogramı', fontsize=12)
    axes[0, 1].set_xlabel('Piksel Değeri')
    axes[0, 1].set_ylabel('Frekans')
    axes[0, 1].grid(True, alpha=0.3)
    
    # Kümülatif histogram
    for i, renk in enumerate(renkler):
        hist = cv2.calcHist([goruntu], [i], None, [256], [0, 256])
        kumulatif = np.cumsum(hist)
        kumulatif = kumulatif / kumulatif[-1] * 100
        axes[1, 0].plot(kumulatif, color=renk, label=f'{renk.upper()} kanalı', linewidth=2)
    
    axes[1, 0].set_title('Kümülatif Histogram (%)', fontsize=12)
    axes[1, 0].set_xlabel('Piksel Değeri')
    axes[1, 0].set_ylabel('Kümülatif Yüzde (%)')
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)
    
    # Renk dağılımı (3D scatter plot - 2D projeksiyon)
    # Rastgele 1000 piksel seçelim
    h, w = goruntu.shape[:2]
    indices = np.random.choice(h*w, min(1000, h*w), replace=False)
    pixels = goruntu.reshape(-1, 3)[indices] #bütün pikseller tek satıra indirgenmiş olur.
    
    axes[1, 1].scatter(pixels[:, 0], pixels[:, 1], c=pixels/255.0, alpha=0.5, s=10) #Nokta grafiği oluşturur.
    axes[1, 1].set_title('Mavi vs Yeşil Dağılımı (Örnek)', fontsize=12)
    axes[1, 1].set_xlabel('Mavi (B)')
    axes[1, 1].set_ylabel('Yeşil (G)')
    axes[1, 1].grid(True, alpha=0.3)
    
    fig.suptitle(f'{isim} - Renk Analizi: Histogram ve Dağılım', fontsize=16, fontweight='bold')
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.show()


def renk_analizi_4x4(arkadas, kus):
    if arkadas is None or kus is None:
        print('Her iki görüntü de yüklenmemiş. 4x4 panel oluşturulamıyor.')
        return

    def bgr_to_rgb(img):
        return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    def equalize_color(img):
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        hsv[:, :, 2] = cv2.equalizeHist(hsv[:, :, 2])
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)

    def image_histograms(img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        hist_color = [cv2.calcHist([img], [i], None, [256], [0, 256]).flatten() for i in range(3)]
        hist_gray = cv2.calcHist([gray], [0], None, [256], [0, 256]).flatten()
        kumulatif_color = [np.cumsum(h) / np.sum(h) * 100 for h in hist_color]
        return gray, hist_color, hist_gray, kumulatif_color

    titles = ['Orijinal', 'Gri', 'Eşitleme (Renkli)', 'Eşitleme (Gri)']
    categories = [('ARKADAŞLAR', arkadas), ('KUŞ', kus)]

    fig, axes = plt.subplots(
        4,
        4,
        figsize=(20, 16),
        gridspec_kw={
            'height_ratios': [1.0, 0.75, 1.0, 0.65],
            'hspace': 0.40,
            'wspace': 0.35,
        },
    )
    fig.suptitle('Renk Analizi: Orijinal, Gri, Eşitleme ve Histogram Dağılımları', fontsize=18, fontweight='bold', y=0.98)
    fig.subplots_adjust(top=0.92)

    for block_index, (isim, goruntu) in enumerate(categories):
        original = bgr_to_rgb(goruntu)
        gray, hist_color, hist_gray, kumulatif_color = image_histograms(goruntu)
        equalized = equalize_color(goruntu)
        gray_eq = cv2.equalizeHist(gray)

        base_row = block_index * 2

        axes[base_row, 0].imshow(original)
        axes[base_row, 0].set_title(f'{isim} - {titles[0]}', fontsize=10, pad=12)
        axes[base_row, 0].axis('off')

        axes[base_row, 1].imshow(gray, cmap='gray')
        axes[base_row, 1].set_title(f'{isim} - {titles[1]}', fontsize=10, pad=12)
        axes[base_row, 1].axis('off')

        axes[base_row, 2].imshow(equalized)
        axes[base_row, 2].set_title(f'{isim} - {titles[2]}', fontsize=10, pad=12)
        axes[base_row, 2].axis('off')

        axes[base_row, 3].imshow(gray_eq, cmap='gray')
        axes[base_row, 3].set_title(f'{isim} - {titles[3]}', fontsize=10, pad=12)
        axes[base_row, 3].axis('off')

        axes[base_row + 1, 0].set_title(f'{isim} - Renkli Histogram (BGR)', fontsize=10, pad=12)
        for channel, color in enumerate(('b', 'g', 'r')):
            axes[base_row + 1, 0].plot(hist_color[channel], color=color, label=f'{color.upper()} kanalı', linewidth=1.2)
        axes[base_row + 1, 0].set_xlabel('Piksel Değeri', fontsize=9)
        axes[base_row + 1, 0].set_ylabel('Frekans', fontsize=9)
        axes[base_row + 1, 0].legend(fontsize=7)
        axes[base_row + 1, 0].tick_params(axis='both', labelsize=8)
        axes[base_row + 1, 0].grid(True, alpha=0.3)

        axes[base_row + 1, 1].plot(hist_gray, color='black', linewidth=1.2)
        axes[base_row + 1, 1].fill_between(range(256), 0, hist_gray, color='gray', alpha=0.3)
        axes[base_row + 1, 1].set_title(f'{isim} - Gri Tonlama Histogramı', fontsize=10, pad=12)
        axes[base_row + 1, 1].set_xlabel('Piksel Değeri', fontsize=9)
        axes[base_row + 1, 1].set_ylabel('Frekans', fontsize=9)
        axes[base_row + 1, 1].tick_params(axis='both', labelsize=8)
        axes[base_row + 1, 1].grid(True, alpha=0.3)

        axes[base_row + 1, 2].set_title(f'{isim} - Kümülatif Histogram (%)', fontsize=10, pad=12)
        for channel, color in enumerate(('b', 'g', 'r')):
            axes[base_row + 1, 2].plot(kumulatif_color[channel], color=color, label=f'{color.upper()} kanalı', linewidth=1.2)
        axes[base_row + 1, 2].set_xlabel('Piksel Değeri', fontsize=9)
        axes[base_row + 1, 2].set_ylabel('Kümülatif Yüzde (%)', fontsize=9)
        axes[base_row + 1, 2].legend(fontsize=7)
        axes[base_row + 1, 2].tick_params(axis='both', labelsize=8)
        axes[base_row + 1, 2].grid(True, alpha=0.3)

        h, w = goruntu.shape[:2]
        indices = np.random.choice(h * w, min(1000, h * w), replace=False)
        pixels = goruntu.reshape(-1, 3)[indices]
        axes[base_row + 1, 3].scatter(pixels[:, 0], pixels[:, 1], c=pixels / 255.0, alpha=0.5, s=10)
        axes[base_row + 1, 3].set_title(f'{isim} - Mavi vs Yeşil Dağılımı', fontsize=10, pad=12)
        axes[base_row + 1, 3].set_xlabel('Mavi (B)', fontsize=9)
        axes[base_row + 1, 3].set_ylabel('Yeşil (G)', fontsize=9)
        axes[base_row + 1, 3].tick_params(axis='both', labelsize=8)
        axes[base_row + 1, 3].grid(True, alpha=0.3)

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.show()


# 4x4 panel olarak her iki görüntünün analizini gösterelim
if arkadaslar is not None and kus is not None:
    renk_analizi_4x4(arkadaslar, kus)
