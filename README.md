# DigiNova Staj Hazırlık Eğitimleri

DigiNova stajı başlamadan önce tamamladığım eğitim görevlerinin notebook'ları ve kodları. Her dersi izlerken kodu kendim çalıştırdım ve hücrelerin yanına ne yaptığımı ve nedenini Türkçe not olarak ekledim.

## Eğitimler

| Görev | Klasör | Neler var |
|---|---|---|
| GNL-05 OpenCV Training | [opencv training](./diginova/opencv%20training) | OpenCV Bootcamp'in 14 dersi: görüntü temelleri, kamera, video, hizalama, panorama, HDR, nesne takibi, yüz ve nesne tespiti, poz tahmini |
| GNL-06 Python Training | [Python Training](./diginova/Python%20Training) | Python temelleri, veri yapıları, fonksiyonlar, sınıflar, NumPy ve Matplotlib |
| GNL-07 PyTorch Training | [pytorch](./diginova/pytorch) | 11 notebook: tensörler, autograd, MLP, CNN, transfer learning, fine-tuning, Faster/Mask R-CNN, semantik bölütleme, YOLO11 |
| GNL-08 VLM Training | [VLM Training](./diginova/VLM%20Training) | CLIP ile embedding ve zero-shot sınıflandırma; Qwen2.5-VL ile görüntü betimleme ve nesne tespiti |

Demo Package görevi (GNL-03) ayrı bir repoda: [pre-image-toolkit](https://github.com/SENA-o7/pre-image-toolkit)

## Çalıştırma

Her eğitim klasöründe bir `requirements.txt` var:

```bash
cd "diginova/opencv training"
pip install -r requirements.txt
jupyter notebook
```

PyTorch ve VLM notebook'larının bir kısmı GPU istiyor; bunları Google Colab'da (T4 GPU) çalıştırdım.
