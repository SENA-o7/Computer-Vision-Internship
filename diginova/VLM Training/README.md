# VLM Training

Görüntü ve dili birlikte işleyen modeller (Vision-Language Models) üzerine çalıştığım notebook'lar. Hepsini Google Colab'da T4 GPU üzerinde çalıştırdım. Kodları çalıştırmanın yanında kendi resimlerim ve sorularımla denemeler yapıp sonuçları not ettim.

## Notebook'lar

| Notebook | Model | Konu |
|---|---|---|
| `CLIP_Embeddings_notlarim.ipynb` | CLIP | Metni token'lara çevirme, metin ve resim embedding'leri, kosinüs benzerliği, resim-metin eşleştirme |
| `CLIP_ZeroShot_notlarim.ipynb` | CLIP | Hiç eğitim yapmadan (zero-shot) görüntü sınıflandırma; kendi sınıf etiketlerimle denemeler |
| `Qwen_Captioning_notlarim.ipynb` | Qwen2.5-VL | Sohbet tarzı prompt ile resme altyazı (caption) üretme |
| `Qwen_ObjectDetection_notlarim.ipynb` | Qwen2.5-VL | Nesne tespiti, çıktıyı JSON olarak ayrıştırma, nesnelerin konumu hakkında sorular (uzamsal akıl yürütme) |

## Çalıştırma

Colab'da çalışma zamanını **GPU (T4)** olarak seçip notebook'u açmak yeterli. Yerelde çalıştırmak için:

```bash
pip install -r requirements.txt
```
