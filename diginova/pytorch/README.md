# PyTorch Training

PyTorch eğitimindeki notebook'ları Türkçeye çevirdim ve her adımın neden yapıldığını **"Notum"** başlığıyla kendimce açıkladım. Kodları olduğu gibi çalıştırmakla yetinmeyip eşik değeri, öğrenme oranı gibi parametreleri değiştirip sonuçları karşılaştırdım.

## Notebook'lar (önerilen sıra)

| # | Notebook | Konu |
|---|---|---|
| 1 | `PyTorch_for_Beginners_notlarim.ipynb` | Tensörler, tensör işlemleri, NumPy dönüşümü, broadcasting, CPU/GPU |
| 2 | `Autograd_ve_Backpropagation_notlarim.ipynb` | `torch.autograd`, hesaplama grafiği, `detach`, sinir ağlarında geri yayılım |
| 3 | `MLP_Fashion_MNIST_notlarim.ipynb` | DataLoader, çok katmanlı algılayıcı (MLP) ile Fashion-MNIST sınıflandırma |
| 4 | `CNN_Monkey_notlarim.ipynb` | Sıfırdan CNN yazma, eğitim, en iyi ağırlıkları kaydetme ve yükleme |
| 5 | `Pretrained_Modeller_notlarim.ipynb` | ImageNet, torchvision'daki hazır modellerle tahmin |
| 6 | `Transfer_Learning_notlarim.ipynb` | ResNet50 ile Caltech256 alt kümesinde transfer learning |
| 7 | `FineTuning_notlarim.ipynb` | Hazır modele ince ayar (fine-tuning) |
| 8 | `Semantic_Segmentation_notlarim.ipynb` | torchvision modelleriyle anlamsal bölütleme |
| 9 | `Faster_RCNN_notlarim.ipynb` | Faster R-CNN ile nesne tespiti; insan, araç, trafik, düşük ışık, kalabalık; CPU/GPU süre karşılaştırması |
| 10 | `Mask_RCNN_notlarim.ipynb` | Mask R-CNN ile örnek bölütleme, arka plan bulanıklaştırma uygulaması |
| 11 | `YOLO11_notlarim.ipynb` | YOLO11 ile tespit, poz tahmini, bölütleme, sınıflandırma ve OBB |

## Çalıştırma

```bash
pip install -r requirements.txt
```

Faster R-CNN, Mask R-CNN, semantik bölütleme ve YOLO11 notebook'ları GPU istiyor; bunları Google Colab'da T4 GPU ile çalıştırdım.
