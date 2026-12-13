# experiments/v2

**[English](#english) · [Türkçe](#türkçe)**

## English

Everything written by [`notebooks/v2_face_regions_fusion.ipynb`](../../notebooks/v2_face_regions_fusion.ipynb) on a Colab T4, downloaded from `HeavyMakeupCNN/experiments/v2/` in Google Drive. Same split as v1: train 3,008 · val 645 · test 645. Faces were found in 4,296 of 4,298 images (`region_cache_info.json`).

| File | Content |
|---|---|
| `results_stage_a.csv`, `results_stage_b.csv`, `results_all.csv` | One row per run: settings, validation and test metrics, time, parameters |
| `final_model.json` | The run chosen on validation macro F1 |
| `stage_a_comparison.png` | Stage A test accuracy, full face vs four regions |
| `dataset_counts.csv`, `region_cache_info.json` | Images per class and split; face detection count |
| `<run>/` | `result.json`, `history.csv`, `curves.png`, `confusion_matrix.png`, `roc_curve.png`, `classification_report.txt` |

Not in git: `best_model.pth` (13–47 MB, stays in Drive) and `region_examples.png` (dataset faces; a pixelated copy is `docs/images/regions_pix.png`). Plots use the class names of the Drive split, *HeavyMakeup* / *NotHeavyMakeup* (= *Makeup* / *NoMakeup*).

Run names: `A_` Stage A, `B1_reg_` stronger regularisation, `B2_aug_` stronger augmentation; `_full` full face only, `_multi` full face + eyes + lips + skin.

### Stage A

| Run | Backbone | Input | Val F1 | Test acc. | Test F1 | ROC-AUC | Makeup recall | Best epoch | ms / image |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `A_mobilenet_v3_large_full` | MobileNetV3-Large | full face | 0.816 | 83.10 % | 0.804 | 0.902 | 0.674 | 4 | 2.9 |
| `A_mobilenet_v3_large_multi` | MobileNetV3-Large | 4 regions | 0.830 | 81.86 % | 0.787 | 0.907 | 0.633 | 3 | 11.5 |
| `A_resnet18_full` | ResNet18 | full face | 0.829 | 84.96 % | 0.833 | 0.911 | 0.783 | 2 | 3.0 |
| `A_resnet18_multi` | ResNet18 | 4 regions | 0.845 | 84.96 % | 0.834 | 0.915 | 0.796 | 5 | 17.6 |
| `A_efficientnet_b0_full` | EfficientNet-B0 | full face | 0.844 | 82.95 % | 0.811 | 0.905 | 0.751 | 3 | 5.0 |
| `A_efficientnet_b0_multi` | EfficientNet-B0 | 4 regions | 0.831 | 80.00 % | 0.774 | 0.894 | 0.670 | 2 | 15.4 |

### Stage B

| Run | Backbone | Input | Val F1 | Test acc. | Test F1 | ROC-AUC | Makeup recall | Best epoch | ms / image |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `B1_reg_resnet18_multi` | ResNet18 | 4 regions | 0.845 | 82.48 % | 0.810 | 0.920 | 0.801 | 5 | 17.7 |
| `B2_aug_resnet18_multi` | ResNet18 | 4 regions | 0.829 | 82.33 % | 0.813 | 0.915 | 0.860 | 3 | 14.7 |
| `B1_reg_efficientnet_b0_full` | EfficientNet-B0 | full face | 0.832 | 83.57 % | 0.817 | 0.901 | 0.756 | 3 | 3.4 |
| `B2_aug_efficientnet_b0_full` | EfficientNet-B0 | full face | 0.823 | 84.65 % | 0.829 | 0.910 | 0.774 | 3 | 3.1 |
| `B1_reg_efficientnet_b0_multi` | EfficientNet-B0 | 4 regions | 0.829 | 81.24 % | 0.797 | 0.891 | 0.787 | 4 | 17.9 |
| `B2_aug_efficientnet_b0_multi` | EfficientNet-B0 | 4 regions | 0.833 | 81.09 % | 0.795 | 0.899 | 0.774 | 2 | 15.5 |

**Final:** `B1_reg_resnet18_multi` — test accuracy 82.48 %, macro F1 0.810, ROC-AUC 0.920, Makeup recall 0.801 (177 / 221 caught; 69 of 424 NoMakeup images flagged). Best epoch 5 of 11.

---

## Türkçe

[`notebooks/v2_face_regions_fusion.ipynb`](../../notebooks/v2_face_regions_fusion.ipynb) defterinin Colab T4'te yazdığı her şey; Google Drive'daki `HeavyMakeupCNN/experiments/v2/` klasöründen indirildi. v1 ile aynı bölme: train 3.008 · val 645 · test 645. 4.298 görselin 4.296'sında yüz bulundu (`region_cache_info.json`).

| Dosya | İçerik |
|---|---|
| `results_stage_a.csv`, `results_stage_b.csv`, `results_all.csv` | Her deney bir satır: ayarlar, doğrulama ve test metrikleri, süre, parametre |
| `final_model.json` | Doğrulama macro F1'ine göre seçilen deney |
| `stage_a_comparison.png` | Aşama A test doğruluğu, tam yüz / dört bölge |
| `dataset_counts.csv`, `region_cache_info.json` | Sınıf ve bölüm başına görsel; yüz bulma sayısı |
| `<deney>/` | `result.json`, `history.csv`, `curves.png`, `confusion_matrix.png`, `roc_curve.png`, `classification_report.txt` |

Git'te yok: `best_model.pth` (13–47 MB, Drive'da) ve `region_examples.png` (veri setindeki yüzler; pikselli kopyası `docs/images/regions_pix.png`). Grafiklerde Drive bölmesinin sınıf adları geçer: *HeavyMakeup* / *NotHeavyMakeup* (= *Makeup* / *NoMakeup*).

Deney adları: `A_` Aşama A, `B1_reg_` güçlü düzenlileştirme, `B2_aug_` güçlü veri çoğaltma; `_full` yalnız tam yüz, `_multi` tam yüz + göz + dudak + cilt.

### Aşama A

| Deney | Omurga | Girdi | Val F1 | Test doğr. | Test F1 | ROC-AUC | Makeup recall | En iyi epoch | ms / görsel |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `A_mobilenet_v3_large_full` | MobileNetV3-Large | tam yüz | 0,816 | %83,10 | 0,804 | 0,902 | 0,674 | 4 | 2,9 |
| `A_mobilenet_v3_large_multi` | MobileNetV3-Large | 4 bölge | 0,830 | %81,86 | 0,787 | 0,907 | 0,633 | 3 | 11,5 |
| `A_resnet18_full` | ResNet18 | tam yüz | 0,829 | %84,96 | 0,833 | 0,911 | 0,783 | 2 | 3,0 |
| `A_resnet18_multi` | ResNet18 | 4 bölge | 0,845 | %84,96 | 0,834 | 0,915 | 0,796 | 5 | 17,6 |
| `A_efficientnet_b0_full` | EfficientNet-B0 | tam yüz | 0,844 | %82,95 | 0,811 | 0,905 | 0,751 | 3 | 5,0 |
| `A_efficientnet_b0_multi` | EfficientNet-B0 | 4 bölge | 0,831 | %80,00 | 0,774 | 0,894 | 0,670 | 2 | 15,4 |

### Aşama B

| Deney | Omurga | Girdi | Val F1 | Test doğr. | Test F1 | ROC-AUC | Makeup recall | En iyi epoch | ms / görsel |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `B1_reg_resnet18_multi` | ResNet18 | 4 bölge | 0,845 | %82,48 | 0,810 | 0,920 | 0,801 | 5 | 17,7 |
| `B2_aug_resnet18_multi` | ResNet18 | 4 bölge | 0,829 | %82,33 | 0,813 | 0,915 | 0,860 | 3 | 14,7 |
| `B1_reg_efficientnet_b0_full` | EfficientNet-B0 | tam yüz | 0,832 | %83,57 | 0,817 | 0,901 | 0,756 | 3 | 3,4 |
| `B2_aug_efficientnet_b0_full` | EfficientNet-B0 | tam yüz | 0,823 | %84,65 | 0,829 | 0,910 | 0,774 | 3 | 3,1 |
| `B1_reg_efficientnet_b0_multi` | EfficientNet-B0 | 4 bölge | 0,829 | %81,24 | 0,797 | 0,891 | 0,787 | 4 | 17,9 |
| `B2_aug_efficientnet_b0_multi` | EfficientNet-B0 | 4 bölge | 0,833 | %81,09 | 0,795 | 0,899 | 0,774 | 2 | 15,5 |

**Final:** `B1_reg_resnet18_multi` — test doğruluğu %82,48, macro F1 0,810, ROC-AUC 0,920, Makeup recall 0,801 (221'in 177'si yakalandı; 424 NoMakeup görselinin 69'u işaretlendi). En iyi epoch 11'in 5'i.
