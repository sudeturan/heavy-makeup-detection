# experiments/v1

**[English](#english) · [Türkçe](#türkçe)**

## English

Outputs of the three v1 experiments (whole face, 224 × 224), downloaded from `HeavyMakeupCNN/experiments/` in Google Drive. Same split for all: train 3,008 · val 645 · test 645.

| Folder | Model | Trained part | Test acc. | Macro F1 | ROC-AUC | Best epoch | Train time |
|---|---|---|---:|---:|---:|---:|---:|
| `MobileNetV3_Baseline/` | MobileNetV3-Large | classifier (2,562 params) | 78.76 % | 0.759 | 0.847 | 21 | 29.0 min (CPU) |
| `ResNet18_Baseline/` | ResNet18 | new `fc` (1,026 params) | 76.43 % | 0.721 | 0.836 | 15 | 13.3 min |
| `ResNet18_V2_Finetune/` | ResNet18 | `layer4` + `fc` (8.39 M params) | **81.09 %** | **0.791** | **0.895** | 12 | 3.7 min |

Each folder: `config.json` (settings), `metrics.csv` (all metrics), `model_summary.txt`, `confusion_matrix.png`, `roc_curve.png`, and for the ResNet runs `loss_curve.png` and `accuracy_curve.png`; MobileNet also has `classification_report.txt` and `notes.txt`.

`best_model.pth` (16–43 MB) stays in Drive and is ignored by git.

Plots show the old class names *HeavyMakeup* / *NotHeavyMakeup*; they are the same classes as *Makeup* / *NoMakeup*.

**Reading the results.** Freezing the whole backbone (baselines) leaves too few trainable parameters for a task ImageNet features were not built for. Unfreezing only the last residual block with a smaller learning rate (fine-tune) raised accuracy by 4.7 points and, more importantly for an input gate, Makeup recall from 0.54 to 0.73.

---

## Türkçe

Üç v1 deneyinin (tam yüz, 224 × 224) çıktıları, Google Drive'daki `HeavyMakeupCNN/experiments/` klasöründen indirildi. Hepsinde aynı bölme: train 3.008 · val 645 · test 645.

| Klasör | Model | Eğitilen kısım | Test doğr. | Macro F1 | ROC-AUC | En iyi epoch | Eğitim süresi |
|---|---|---|---:|---:|---:|---:|---:|
| `MobileNetV3_Baseline/` | MobileNetV3-Large | sınıflandırıcı (2.562 parametre) | %78,76 | 0,759 | 0,847 | 21 | 29,0 dk (CPU) |
| `ResNet18_Baseline/` | ResNet18 | yeni `fc` (1.026 parametre) | %76,43 | 0,721 | 0,836 | 15 | 13,3 dk |
| `ResNet18_V2_Finetune/` | ResNet18 | `layer4` + `fc` (8,39 M parametre) | **%81,09** | **0,791** | **0,895** | 12 | 3,7 dk |

Her klasörde: `config.json` (ayarlar), `metrics.csv` (bütün metrikler), `model_summary.txt`, `confusion_matrix.png`, `roc_curve.png`; ResNet deneylerinde ayrıca `loss_curve.png` ve `accuracy_curve.png`; MobileNet'te `classification_report.txt` ve `notes.txt`.

`best_model.pth` (16–43 MB) Drive'da kalır, git'e girmez.

Grafiklerde eski sınıf adları *HeavyMakeup* / *NotHeavyMakeup* geçer; *Makeup* / *NoMakeup* ile aynı sınıflardır.

**Sonuçları okumak.** Bütün omurgayı dondurmak (baz deneyler), ImageNet özniteliklerinin yapılmadığı bir görev için çok az eğitilebilir parametre bırakıyor. Yalnızca son residual bloğu daha küçük öğrenme oranıyla açmak (fine-tune) doğruluğu 4,7 puan, girdi kapısı için daha önemlisi Makeup recall değerini 0,54'ten 0,73'e çıkardı.
