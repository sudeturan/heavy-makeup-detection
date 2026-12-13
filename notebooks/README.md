# notebooks/

**[English](#english) · [Türkçe](#türkçe)**

## English

Google Colab notebooks. Each one reads the split from Google Drive (`/content/drive/MyDrive/HeavyMakeupCNN/dataset/split`) and writes its outputs to `HeavyMakeupCNN/experiments/` in Drive. The copies under [`../experiments/`](../experiments/) were downloaded from there.

| Notebook | Experiment | Result (test) |
|---|---|---|
| `v1_01_MobileNetV3_Baseline.ipynb` | MobileNetV3-Large, ImageNet weights frozen, only the classifier trained | 78.76 %, F1 0.759 |
| `v1_02_ResNet18_Baseline.ipynb` | ResNet18, frozen, new `fc` layer trained | 76.43 %, F1 0.721 |
| `v1_03_ResNet18_V2_Finetune.ipynb` | ResNet18, `layer4` + `fc` fine-tuned with layer-wise learning rates | **81.09 %, F1 0.791** |
| `v2_face_regions_fusion.ipynb` | Face regions + feature fusion: Stage A (3 backbones × 2 inputs) and Stage B (tuning of the best 3) | see [`../experiments/v2/`](../experiments/v2/) |

**v1 notebooks** follow the internship code: same data loading, model, training loop and plots. Alternative versions that were commented out in the original were split into separate notebooks (one per model) instead of being deleted.

**v2 notebook** sections: environment → settings → copy data to the Colab disk → face regions (MediaPipe Face Landmarker, written to `face_regions.py` with `%%writefile`) → Dataset / DataLoader → model (`RegionFusionNet`) → training and evaluation → Stage A → Stage B → final summary. Every run gets its own folder; runs that already have `result.json` are skipped, so the notebook can be restarted after a disconnect.

Runtime: GPU (T4 is enough). v2 takes roughly 3–4 hours in total on a free T4; four-region runs are the slow ones because every image is read four times.

---

## Türkçe

Google Colab defterleri. Hepsi bölmeyi Google Drive'dan okur (`/content/drive/MyDrive/HeavyMakeupCNN/dataset/split`) ve çıktılarını Drive'da `HeavyMakeupCNN/experiments/` altına yazar. [`../experiments/`](../experiments/) altındaki kopyalar oradan indirildi.

| Defter | Deney | Sonuç (test) |
|---|---|---|
| `v1_01_MobileNetV3_Baseline.ipynb` | MobileNetV3-Large, ImageNet ağırlıkları dondurulmuş, yalnızca sınıflandırıcı eğitildi | %78,76, F1 0,759 |
| `v1_02_ResNet18_Baseline.ipynb` | ResNet18, dondurulmuş, yeni `fc` katmanı eğitildi | %76,43, F1 0,721 |
| `v1_03_ResNet18_V2_Finetune.ipynb` | ResNet18, `layer4` + `fc` katmana göre öğrenme oranıyla ince ayarlandı | **%81,09, F1 0,791** |
| `v2_face_regions_fusion.ipynb` | Yüz bölgeleri + öznitelik füzyonu: Aşama A (3 omurga × 2 girdi) ve Aşama B (en iyi 3'ün ayarı) | bkz. [`../experiments/v2/`](../experiments/v2/) |

**v1 defterleri** staj kodunu izler: aynı veri yükleme, model, eğitim döngüsü ve grafikler. Özgün kodda yoruma alınmış alternatif sürümler silinmedi; her model kendi defterine ayrıldı.

**v2 defterinin** bölümleri: ortam → ayarlar → veriyi Colab diskine kopyalama → yüz bölgeleri (MediaPipe Face Landmarker, `%%writefile` ile `face_regions.py` dosyasına yazılır) → Dataset / DataLoader → model (`RegionFusionNet`) → eğitim ve değerlendirme → Aşama A → Aşama B → final özeti. Her deney kendi klasörüne yazılır; `result.json` dosyası olan deneyler atlanır, bağlantı koparsa defter kaldığı yerden devam eder.

Çalışma zamanı: GPU (T4 yeterli). v2 ücretsiz T4'te toplam 3–4 saat kadar sürer; dört bölgeli deneyler her görseli dört kez okuduğu için yavaştır.
