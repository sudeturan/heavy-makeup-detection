# Heavy Makeup Detection

**[English](#english) · [Türkçe](#türkçe)**

<p align="center"><img src="docs/images/datasort_ui.png" width="760" alt="datasort labelling tool"></p>
<p align="center"><sub>datasort, the browser-based labelling tool built for this project (faces pixelated) · bu proje için yazılan tarayıcı tabanlı etiketleme aracı (yüzler pikselli)</sub></p>

---

## English

A binary image classifier that decides whether a face photo carries **heavy makeup** before the photo reaches a skin-analysis model. Foundation, concealer and contour hide lesions, so an acne model fed a heavily made-up photo gives wrong results. This model is an **input gate**: heavy makeup → the photo is rejected and the user is asked for a new one.

Built during my AI internship at **Bluesense / Inventra Yapay Zekâ A.Ş.** (İTÜ ARI Teknokent, July 2026), Acne team.

| | |
|---|---|
| Task | **Makeup** (heavy makeup) vs **NoMakeup** — binary classification |
| Data | 2 public face datasets (MT, Makeup in the Wild), relabelled by hand with my own tool: 4,434 images reviewed, 4,298 used |
| v1 | Whole face, transfer learning → fine-tuning. Best: ResNet18 fine-tune, **81.09 % test accuracy** |
| v2 | Face regions (full face, eyes, lips, skin) + feature fusion, 3 backbones, then tuning of the best 3. Final (chosen on validation): ResNet18, 4 regions — **82.48 %, ROC-AUC 0.920, Makeup recall 0.801** |
| Stack | Python · PyTorch · torchvision · MediaPipe · OpenCV · scikit-learn · Google Colab |

### Pipeline

```
raw datasets ─► datasort (manual labelling) ─► duplicate_cleaner (pHash) ─► create_split (70/15/15, seed 42)
                                                                                   │
        v1: whole face — transfer learning, fine-tuning        ◄───────────────────┤
        v2: face regions + feature fusion — Stage A, Stage B   ◄───────────────────┘
```

### 1. Data

Public datasets did not fit the task: they label faces only as *makeup / no makeup*, while light makeup does not hurt skin analysis. Every image was therefore relabelled by hand.

| Source | Content | Used |
|---|---|---|
| **MT (Makeup Transfer)** — Li et al., *BeautyGAN*, ACM MM 2018 | Aligned faces with and without makeup | ✔ training |
| **Makeup in the Wild (MIW)** — Chen, Dantcheva & Ross, ICB 2013 | Made-up faces in unconstrained conditions | ✔ training |
| **LADN** — Gu et al., ICCV 2019 | Before / after makeup pairs | labelled, kept for future work |
| **Kaggle makeup set** | 26 with / without makeup pairs | reference only |

**Classes** — **Makeup**: heavy makeup (foundation, concealer, contour) dense enough to affect skin analysis · **NoMakeup**: no makeup or light / natural makeup · **Skipped**: undecidable (blurred, face hidden, ambiguous), never used.

**Dataset used by every experiment (v1 and v2)**

| Split | Makeup | NoMakeup | Total |
|---|---:|---:|---:|
| train | 1,030 | 1,978 | 3,008 |
| val | 221 | 424 | 645 |
| test | 221 | 424 | 645 |
| **total** | **1,472** | **2,826** | **4,298** |

4,434 images reviewed, 136 skipped. Split per class 70 / 15 / 15 with `random_state=42` ([`tools/create_split.py`](tools/create_split.py) reproduces it exactly). v1 and v2 use the **same split**, so the difference between them comes only from the method.

A second label review was done on 27–28 July 2026 (all 2,826 NoMakeup images and 1,214 skipped / set-aside images re-checked). Its logs are in [`data/`](data/README.md); the reviewed set is kept for future training.

Raw images are not in the repository (dataset licences). Folder layout: [`data/README.md`](data/README.md).

### 2. Tools

| Tool | What it does |
|---|---|
| [`datasort`](tools/datasort/) | Browser-based labelling tool, standard library only. Classes, keys and colours come from a config file; copy or move; undo; resumes; every decision logged to CSV. Works for **any** image-labelling task |
| [`duplicate_cleaner.py`](tools/duplicate_cleaner.py) | Near-duplicate finder with a 64-bit perceptual hash (Hamming distance ≤ 3) |
| [`create_split.py`](tools/create_split.py) | Stratified, seeded train / val / test split |
| [`count_dataset.py`](tools/count_dataset.py) | Image counts per class and split |
| [`legacy/`](tools/legacy/) | The original scripts written during the internship, unchanged |

Usage: [`tools/README.md`](tools/README.md).

### 3. v1 — whole-face classification

224 × 224 input, light augmentation, AdamW, ReduceLROnPlateau, early stopping (patience 7), seed 42.

| Experiment | Trained layers | Trainable params | Test acc. | Macro F1 | ROC-AUC | Makeup recall | ms / image |
|---|---|---:|---:|---:|---:|---:|---:|
| [MobileNetV3-Large baseline](notebooks/v1_01_MobileNetV3_Baseline.ipynb) | classifier | 2,562 | 78.76 % | 0.759 | 0.847 | 0.647 | 350.6 (CPU) |
| [ResNet18 baseline](notebooks/v1_02_ResNet18_Baseline.ipynb) | new `fc` | 1,026 | 76.43 % | 0.721 | 0.836 | 0.538 | 2.12 |
| [**ResNet18 fine-tune**](notebooks/v1_03_ResNet18_V2_Finetune.ipynb) | `layer4` + `fc` | 8,394,754 | **81.09 %** | **0.791** | **0.895** | **0.733** | 2.04 |

Baseline → fine-tune: last residual block unfrozen, dropout 0.3 → 0.4, layer-wise learning rates (layer4 1e-5, fc 1e-4). Best epoch 12, stopped at 19, 3.7 min on GPU. Files: [`experiments/v1/`](experiments/v1/).

> A teammate also trained other models (YOLOv8x-cls 83.72 %, RetinaNet, Faster R-CNN, RT-DETR …) **on this dataset**. Those runs are theirs; see `docs/reports/model_comparison_report.pdf`.

### 4. v2 — face regions + feature fusion

v1 captured overall skin tone but missed fine eye and lip makeup. v2 cuts the face into four inputs with **MediaPipe Face Landmarker** (478 points) and lets one shared CNN look at each; the four feature vectors are concatenated and classified by a small MLP.

```
photo ─► face landmarks ─┬─► full face ─┐
                         ├─► eyes ──────┤   shared CNN    concatenate     MLP
                         ├─► lips ──────┼──► backbone ──►  4 × d  ──►  head ──► Makeup / NoMakeup
                         └─► skin ──────┘
```

Notebook: [`notebooks/v2_face_regions_fusion.ipynb`](notebooks/v2_face_regions_fusion.ipynb) — AdamW (backbone 1e-4, head 1e-3), cosine annealing, AMP, early stopping (patience 6), model selection on validation, test set used only for reporting.

- **Stage A:** MobileNetV3-Large, ResNet18, EfficientNet-B0 × {full face only, four regions} = 6 runs, same settings.
- **Stage B:** the 3 best Stage A runs (validation macro F1) × 2 tuning settings — **B1** regularisation (backbone LR 5e-5, weight decay 1e-3) and **B2** strong augmentation (rotation / shift / blur, label smoothing 0.1, 25 epochs).

<p align="center"><img src="docs/images/regions_pix.png" width="620" alt="four inputs of two example faces"></p>
<p align="center"><sub>Full face · eyes · lips · skin (full face and skin pixelated). Faces were found in 4,296 of 4,298 images.</sub></p>

**Stage A** — same data, same settings ([`experiments/v2/results_stage_a.csv`](experiments/v2/results_stage_a.csv))

| Run | Backbone | Input | Val F1 | Test acc. | Test F1 | ROC-AUC | Makeup recall | Best epoch | ms / image |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `A_mobilenet_v3_large_full` | MobileNetV3-Large | full face | 0.816 | 83.10 % | 0.804 | 0.902 | 0.674 | 4 | 2.9 |
| `A_mobilenet_v3_large_multi` | MobileNetV3-Large | 4 regions | 0.830 | 81.86 % | 0.787 | 0.907 | 0.633 | 3 | 11.5 |
| `A_resnet18_full` | ResNet18 | full face | 0.829 | 84.96 % | 0.833 | 0.911 | 0.783 | 2 | 3.0 |
| `A_resnet18_multi` | ResNet18 | 4 regions | 0.845 | 84.96 % | 0.834 | 0.915 | 0.796 | 5 | 17.6 |
| `A_efficientnet_b0_full` | EfficientNet-B0 | full face | 0.844 | 82.95 % | 0.811 | 0.905 | 0.751 | 3 | 5.0 |
| `A_efficientnet_b0_multi` | EfficientNet-B0 | 4 regions | 0.831 | 80.00 % | 0.774 | 0.894 | 0.670 | 2 | 15.4 |

<p align="center"><img src="docs/images/v2_stageA.png" width="640" alt="Stage A test accuracy"></p>

- Five of six v2 runs beat the best v1 model (81.09 %). Part of the gain comes from the v2 pipeline itself: landmark-based face crop, the whole backbone trained with a small learning rate, cosine annealing.
- **Four regions alone did not add much.** With ResNet18 they raised Makeup recall (0.783 → 0.796) and ROC-AUC (0.911 → 0.915) at the same accuracy; with MobileNetV3 and EfficientNet-B0 they were worse than the full face.
- Every run peaked at epoch 2–5 and then started to memorise the training set (train accuracy ≈ 96 %, validation ≈ 84 %).

**Stage B** — the 3 best Stage A runs by validation macro F1, tuned against overfitting ([`results_stage_b.csv`](experiments/v2/results_stage_b.csv))

| Run | Backbone | Input | Val F1 | Test acc. | Test F1 | ROC-AUC | Makeup recall | Best epoch | ms / image |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `B1_reg_resnet18_multi` | ResNet18 | 4 regions | 0.845 | 82.48 % | 0.810 | 0.920 | 0.801 | 5 | 17.7 |
| `B2_aug_resnet18_multi` | ResNet18 | 4 regions | 0.829 | 82.33 % | 0.813 | 0.915 | 0.860 | 3 | 14.7 |
| `B1_reg_efficientnet_b0_full` | EfficientNet-B0 | full face | 0.832 | 83.57 % | 0.817 | 0.901 | 0.756 | 3 | 3.4 |
| `B2_aug_efficientnet_b0_full` | EfficientNet-B0 | full face | 0.823 | 84.65 % | 0.829 | 0.910 | 0.774 | 3 | 3.1 |
| `B1_reg_efficientnet_b0_multi` | EfficientNet-B0 | 4 regions | 0.829 | 81.24 % | 0.797 | 0.891 | 0.787 | 4 | 17.9 |
| `B2_aug_efficientnet_b0_multi` | EfficientNet-B0 | 4 regions | 0.833 | 81.09 % | 0.795 | 0.899 | 0.774 | 2 | 15.5 |

<p align="center"><img src="docs/images/v2_stageB.png" width="760" alt="Stage B accuracy and Makeup recall"></p>

- The settings did not always raise accuracy (up for EfficientNet-B0 full face, down for ResNet18), but **Makeup recall went up in every case**; the highest is B2 + ResNet18, 0.860 (31 of 221 heavy-makeup test images missed, v1: 59).
- Two hand-picked settings, not a systematic search (grid / Optuna).

**Final model** — chosen by validation macro F1, test set looked at last ([`final_model.json`](experiments/v2/final_model.json)): **B1 · ResNet18 · four regions** — test accuracy 82.48 %, macro F1 0.810, **ROC-AUC 0.920**, **Makeup recall 0.801**, 17.7 ms / image on a T4.

<p align="center"><img src="docs/images/v1_v2_compare.png" width="640" alt="v1 vs v2"></p>

| | v1 best (ResNet18 fine-tune) | v2 final (B1 ResNet18, 4 regions) | Change |
|---|---:|---:|---:|
| Test accuracy | 81.09 % | 82.48 % | +1.4 pt |
| Macro F1 | 0.791 | 0.810 | +0.019 |
| ROC-AUC | 0.895 | 0.920 | +0.025 |
| Makeup recall | 0.733 | 0.801 | +0.068 |
| Heavy makeup missed (of 221) | 59 | 44 | −15 |

The highest test accuracy of all runs is Stage A ResNet18 (84.96 %); the small gap between validation and test ranking shows the limit of a 645-image validation set. Next: tune the decision threshold for Makeup recall on the validation set, and retrain on the second-review labels (`data/v2/labeled`).

> The original v2 code was lost after the internship. This notebook re-implements the method described in my internship report and is the only source of the v2 numbers in this repository.

### Repository layout

```
├── data/          images not in git — layout and label logs (data/README.md)
├── docs/          images, reports
├── experiments/   v1 and v2 outputs: metrics, curves, confusion matrices, ROC
├── notebooks/     Colab notebooks: v1 × 3, v2
├── tools/         datasort + data scripts
└── requirements.txt
```

### Reproduce

1. Put the split under `HeavyMakeupCNN/dataset/split/` in Google Drive (or change `DRIVE_SPLIT` / `DATA_DIR` in the notebook).
2. Open a notebook in Colab with a GPU runtime and run all cells. v2 skips runs that already have `result.json`, so it can be resumed after a disconnect.

---

## Türkçe

Bir yüz fotoğrafında **ağır makyaj** olup olmadığına, fotoğraf cilt analizi modeline gitmeden önce karar veren ikili görüntü sınıflandırıcısı. Fondöten, kapatıcı ve kontür lezyonları örttüğü için ağır makyajlı fotoğrafı analiz eden akne modeli yanlış sonuç verir. Bu model bir **girdi kapısıdır**: ağır makyaj → fotoğraf reddedilir, kullanıcıdan yeni fotoğraf istenir.

**Bluesense / Inventra Yapay Zekâ A.Ş.** (İTÜ ARI Teknokent, Temmuz 2026) Acne ekibindeki yapay zekâ stajımda geliştirildi.

| | |
|---|---|
| Görev | **Makeup** (ağır makyaj) / **NoMakeup** — ikili sınıflandırma |
| Veri | 2 açık yüz veri seti (MT, Makeup in the Wild), kendi aracımla elle yeniden etiketlendi: 4.434 görsel incelendi, 4.298'i kullanıldı |
| v1 | Tam yüz, transfer learning → fine-tuning. En iyi: ResNet18 fine-tune, **%81,09 test doğruluğu** |
| v2 | Yüz bölgeleri (tam yüz, göz, dudak, cilt) + öznitelik füzyonu, 3 omurga, ardından en iyi 3'ünün ayarı. Final (doğrulamayla seçildi): ResNet18, 4 bölge — **%82,48, ROC-AUC 0,920, Makeup recall 0,801** |
| Araçlar | Python · PyTorch · torchvision · MediaPipe · OpenCV · scikit-learn · Google Colab |

### Akış

```
ham veri setleri ─► datasort (elle etiketleme) ─► duplicate_cleaner (pHash) ─► create_split (70/15/15, seed 42)
                                                                                     │
        v1: tam yüz — transfer learning, fine-tuning             ◄───────────────────┤
        v2: yüz bölgeleri + öznitelik füzyonu — Aşama A, Aşama B ◄───────────────────┘
```

### 1. Veri

Açık veri setleri göreve uymadı: yüzleri yalnızca *makyajlı / makyajsız* diye etiketliyorlar, oysa hafif makyaj cilt analizini bozmaz. Bu yüzden her görsel elle yeniden etiketlendi.

| Kaynak | İçerik | Kullanım |
|---|---|---|
| **MT (Makeup Transfer)** — Li vd., *BeautyGAN*, ACM MM 2018 | Hizalanmış makyajlı ve makyajsız yüzler | ✔ eğitim |
| **Makeup in the Wild (MIW)** — Chen, Dantcheva & Ross, ICB 2013 | Kontrolsüz koşullarda makyajlı yüzler | ✔ eğitim |
| **LADN** — Gu vd., ICCV 2019 | Makyaj öncesi / sonrası çiftleri | etiketlendi, ileriki çalışma için |
| **Kaggle makyaj seti** | 26 makyajlı / makyajsız çift | yalnızca referans |

**Sınıflar** — **Makeup**: cilt analizini bozacak yoğunlukta (ağır) makyaj · **NoMakeup**: makyajsız ya da hafif / doğal makyaj · **Skipped**: karar verilemeyen (bulanık, yüz kapalı, belirsiz), eğitimde kullanılmaz.

**Bütün deneylerin (v1 ve v2) kullandığı veri**

| Bölüm | Makeup | NoMakeup | Toplam |
|---|---:|---:|---:|
| train | 1.030 | 1.978 | 3.008 |
| val | 221 | 424 | 645 |
| test | 221 | 424 | 645 |
| **toplam** | **1.472** | **2.826** | **4.298** |

4.434 görsel incelendi, 136'sı atlandı. Her sınıf ayrı ayrı %70 / %15 / %15 bölündü, `random_state=42` ([`tools/create_split.py`](tools/create_split.py) aynı bölmeyi birebir üretir). v1 ve v2 **aynı bölmeyi** kullanır; aradaki fark yalnızca yöntemden gelir.

27–28 Temmuz 2026'da etiketler ikinci kez kontrol edildi (2.826 NoMakeup ve 1.214 atlanan / ayrılan görselin hepsi). Kayıtları [`data/`](data/README.md) klasöründe; kontrol edilmiş set ileriki eğitimler için saklanıyor.

Ham görseller repoda yok (veri seti lisansları). Klasör düzeni: [`data/README.md`](data/README.md).

### 2. Araçlar

| Araç | Ne yapar |
|---|---|
| [`datasort`](tools/datasort/) | Tarayıcıda çalışan etiketleme aracı, yalnızca standart kütüphane. Sınıflar, tuşlar ve renkler ayar dosyasından gelir; kopyala ya da taşı; geri al; kaldığı yerden devam; her karar CSV'ye yazılır. **Her** görsel etiketleme işinde kullanılabilir |
| [`duplicate_cleaner.py`](tools/duplicate_cleaner.py) | 64 bit algısal özetle (pHash, Hamming ≤ 3) birbirine çok benzeyen görselleri bulur |
| [`create_split.py`](tools/create_split.py) | Sınıf oranını koruyan, tekrar üretilebilir train / val / test bölmesi |
| [`count_dataset.py`](tools/count_dataset.py) | Sınıf ve bölüm başına görsel sayısı |
| [`legacy/`](tools/legacy/) | Staj sırasında yazılan özgün betikler, değiştirilmeden |

Kullanım: [`tools/README.md`](tools/README.md).

### 3. v1 — tam yüzle sınıflandırma

224 × 224 girdi, hafif veri çoğaltma, AdamW, ReduceLROnPlateau, erken durdurma (patience 7), seed 42.

| Deney | Eğitilen katmanlar | Eğitilen parametre | Test doğr. | Macro F1 | ROC-AUC | Makeup recall | ms / görsel |
|---|---|---:|---:|---:|---:|---:|---:|
| [MobileNetV3-Large baz](notebooks/v1_01_MobileNetV3_Baseline.ipynb) | sınıflandırıcı | 2.562 | %78,76 | 0,759 | 0,847 | 0,647 | 350,6 (CPU) |
| [ResNet18 baz](notebooks/v1_02_ResNet18_Baseline.ipynb) | yeni `fc` | 1.026 | %76,43 | 0,721 | 0,836 | 0,538 | 2,12 |
| [**ResNet18 fine-tune**](notebooks/v1_03_ResNet18_V2_Finetune.ipynb) | `layer4` + `fc` | 8.394.754 | **%81,09** | **0,791** | **0,895** | **0,733** | 2,04 |

Baz → fine-tune: son residual blok açıldı, dropout 0,3 → 0,4, katmana göre öğrenme oranı (layer4 1e-5, fc 1e-4). En iyi epoch 12, 19'da durdu, GPU'da 3,7 dk. Dosyalar: [`experiments/v1/`](experiments/v1/).

> Bir ekip arkadaşım **bu veri setiyle** başka modeller de eğitti (YOLOv8x-cls %83,72, RetinaNet, Faster R-CNN, RT-DETR …). O deneyler onun; özet `docs/reports/model_comparison_report.pdf` içinde.

### 4. v2 — yüz bölgeleri + öznitelik füzyonu

v1 genel cilt tonunu yakaladı ama göz ve dudaktaki ince makyajı kaçırdı. v2 yüzü **MediaPipe Face Landmarker** (478 nokta) ile dört girdiye ayırır, her girdiye aynı CNN bakar; dört öznitelik vektörü birleştirilip küçük bir MLP ile sınıflandırılır.

```
fotoğraf ─► yüz noktaları ─┬─► tam yüz ─┐
                           ├─► göz ─────┤   ortak CNN     birleştir      MLP
                           ├─► dudak ───┼──► omurga ──►  4 × d  ──►  baş ──► Makeup / NoMakeup
                           └─► cilt ────┘
```

Defter: [`notebooks/v2_face_regions_fusion.ipynb`](notebooks/v2_face_regions_fusion.ipynb) — AdamW (omurga 1e-4, baş 1e-3), cosine annealing, AMP, erken durdurma (patience 6), model seçimi doğrulama setiyle; test seti yalnızca raporlama için.

- **Aşama A:** MobileNetV3-Large, ResNet18, EfficientNet-B0 × {yalnız tam yüz, dört bölge} = 6 deney, aynı ayarlar.
- **Aşama B:** Aşama A'nın en iyi 3 deneyi (doğrulama macro F1) × 2 ayar — **B1** düzenlileştirme (omurga LR 5e-5, weight decay 1e-3) ve **B2** güçlü veri çoğaltma (döndürme / kaydırma / bulanıklık, label smoothing 0,1, 25 epoch).

<p align="center"><img src="docs/images/regions_pix.png" width="620" alt="iki örnek yüzün dört girdisi"></p>
<p align="center"><sub>Tam yüz · göz · dudak · cilt (tam yüz ve cilt pikselli). 4.298 görselin 4.296'sında yüz bulundu.</sub></p>

**Aşama A** — aynı veri, aynı ayarlar ([`experiments/v2/results_stage_a.csv`](experiments/v2/results_stage_a.csv))

| Deney | Omurga | Girdi | Val F1 | Test doğr. | Test F1 | ROC-AUC | Makeup recall | En iyi epoch | ms / görsel |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `A_mobilenet_v3_large_full` | MobileNetV3-Large | tam yüz | 0,816 | %83,10 | 0,804 | 0,902 | 0,674 | 4 | 2,9 |
| `A_mobilenet_v3_large_multi` | MobileNetV3-Large | 4 bölge | 0,830 | %81,86 | 0,787 | 0,907 | 0,633 | 3 | 11,5 |
| `A_resnet18_full` | ResNet18 | tam yüz | 0,829 | %84,96 | 0,833 | 0,911 | 0,783 | 2 | 3,0 |
| `A_resnet18_multi` | ResNet18 | 4 bölge | 0,845 | %84,96 | 0,834 | 0,915 | 0,796 | 5 | 17,6 |
| `A_efficientnet_b0_full` | EfficientNet-B0 | tam yüz | 0,844 | %82,95 | 0,811 | 0,905 | 0,751 | 3 | 5,0 |
| `A_efficientnet_b0_multi` | EfficientNet-B0 | 4 bölge | 0,831 | %80,00 | 0,774 | 0,894 | 0,670 | 2 | 15,4 |

- v2'nin altı deneyinden beşi v1'in en iyisini (%81,09) geçti. Kazancın bir kısmı v2 boru hattının kendisinden: noktalarla yüz kırpımı, omurganın tamamının küçük öğrenme oranıyla eğitilmesi, cosine annealing.
- **Dört bölge tek başına pek bir şey katmadı.** ResNet18'de aynı doğrulukta Makeup recall (0,783 → 0,796) ve ROC-AUC (0,911 → 0,915) arttı; MobileNetV3 ve EfficientNet-B0'da tam yüzden kötü kaldı.
- Bütün deneyler 2.–5. epoch'ta en iyi noktaya geldi, sonra eğitim setini ezberlemeye başladı (eğitim doğruluğu ≈ %96, doğrulama ≈ %84).

**Aşama B** — Aşama A'nın doğrulama macro F1'i en yüksek 3 deneyi, aşırı öğrenmeye karşı ayar ([`results_stage_b.csv`](experiments/v2/results_stage_b.csv))

| Deney | Omurga | Girdi | Val F1 | Test doğr. | Test F1 | ROC-AUC | Makeup recall | En iyi epoch | ms / görsel |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `B1_reg_resnet18_multi` | ResNet18 | 4 bölge | 0,845 | %82,48 | 0,810 | 0,920 | 0,801 | 5 | 17,7 |
| `B2_aug_resnet18_multi` | ResNet18 | 4 bölge | 0,829 | %82,33 | 0,813 | 0,915 | 0,860 | 3 | 14,7 |
| `B1_reg_efficientnet_b0_full` | EfficientNet-B0 | tam yüz | 0,832 | %83,57 | 0,817 | 0,901 | 0,756 | 3 | 3,4 |
| `B2_aug_efficientnet_b0_full` | EfficientNet-B0 | tam yüz | 0,823 | %84,65 | 0,829 | 0,910 | 0,774 | 3 | 3,1 |
| `B1_reg_efficientnet_b0_multi` | EfficientNet-B0 | 4 bölge | 0,829 | %81,24 | 0,797 | 0,891 | 0,787 | 4 | 17,9 |
| `B2_aug_efficientnet_b0_multi` | EfficientNet-B0 | 4 bölge | 0,833 | %81,09 | 0,795 | 0,899 | 0,774 | 2 | 15,5 |

- Ayarlar doğruluğu her zaman artırmadı (EfficientNet-B0 tam yüzde arttı, ResNet18'de düştü) ama **Makeup recall her deneyde arttı**; en yüksek B2 + ResNet18, 0,860 (221 ağır makyajlı test görselinden 31'i kaçtı, v1: 59).
- El ile seçilmiş iki ayar; sistematik bir arama (grid / Optuna) değil.

**Final model** — doğrulama macro F1'ine göre seçildi, teste en sonda bakıldı ([`final_model.json`](experiments/v2/final_model.json)): **B1 · ResNet18 · dört bölge** — test doğruluğu %82,48, macro F1 0,810, **ROC-AUC 0,920**, **Makeup recall 0,801**, T4'te 17,7 ms / görsel.

| | v1 en iyi (ResNet18 fine-tune) | v2 final (B1 ResNet18, 4 bölge) | Fark |
|---|---:|---:|---:|
| Test doğruluğu | %81,09 | %82,48 | +1,4 puan |
| Macro F1 | 0,791 | 0,810 | +0,019 |
| ROC-AUC | 0,895 | 0,920 | +0,025 |
| Makeup recall | 0,733 | 0,801 | +0,068 |
| Kaçan ağır makyaj (221'de) | 59 | 44 | −15 |

Bütün deneylerde en yüksek test doğruluğu Aşama A ResNet18'de (%84,96); doğrulama ve test sıralaması arasındaki küçük fark 645 görsellik doğrulama setinin sınırını gösteriyor. Sonraki adım: karar eşiğini doğrulama setinde Makeup recall'a göre ayarlamak ve ikinci kontrolden geçmiş etiketlerle (`data/v2/labeled`) yeniden eğitmek.

> Özgün v2 kodu stajdan sonra kayboldu. Bu defter staj raporumda anlatılan yöntemi yeniden kurar; repodaki bütün v2 sayıları bu defterin çıktısıdır.

### Klasör düzeni

```
├── data/          görseller git'te yok — düzen ve etiket kayıtları (data/README.md)
├── docs/          görseller, raporlar
├── experiments/   v1 ve v2 çıktıları: metrikler, eğriler, hata matrisleri, ROC
├── notebooks/     Colab defterleri: v1 × 3, v2
├── tools/         datasort + veri betikleri
└── requirements.txt
```

### Yeniden çalıştırma

1. Bölmeyi Google Drive'da `HeavyMakeupCNN/dataset/split/` altına koy (ya da defterdeki `DRIVE_SPLIT` / `DATA_DIR` yolunu değiştir).
2. Defteri Colab'da GPU ile aç, bütün hücreleri çalıştır. v2, `result.json` dosyası olan deneyleri atlar; bağlantı koparsa kaldığı yerden devam eder.

---

## References · Kaynaklar

- C. Chen, A. Dantcheva, A. Ross. *Automatic Facial Makeup Detection with Application in Face Recognition.* ICB 2013.
- T. Li et al. *BeautyGAN: Instance-level Facial Makeup Transfer with Deep Generative Adversarial Network.* ACM MM 2018.
- Q. Gu et al. *LADN: Local Adversarial Disentangling Network for Facial Makeup and De-Makeup.* ICCV 2019.
- K. He et al. *Deep Residual Learning for Image Recognition.* CVPR 2016.
- A. Howard et al. *Searching for MobileNetV3.* ICCV 2019.
- M. Tan, Q. Le. *EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks.* ICML 2019.
- I. Loshchilov, F. Hutter. *Decoupled Weight Decay Regularization (AdamW).* ICLR 2019.
- C. Lugaresi et al. *MediaPipe: A Framework for Building Perception Pipelines.* 2019 · Face Landmarker model, Google.

## Author · Yazar

**Sude Turan** — Computer Engineering, Çanakkale Onsekiz Mart University · Bilgisayar Mühendisliği, Çanakkale Onsekiz Mart Üniversitesi · [GitHub](https://github.com/sudeturan)
