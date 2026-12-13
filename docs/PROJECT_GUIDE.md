# Heavy Makeup Detection — Proje Dosyası

*Sude Turan · Bilgisayar Mühendisliği, Çanakkale Onsekiz Mart Üniversitesi · Staj I, Bluesense / Inventra Yapay Zekâ A.Ş., 06.07–03.08.2026*

Bu dosya projeyi aylar sonra açtığımda ne yaptığımı, neden öyle yaptığımı ve nasıl yeniden çalıştıracağımı tek yerden anlamam için yazıldı. Kısa özet ilk sayfada; ayrıntılar bölüm bölüm aşağıda.

## 1. Bir bakışta

| | |
|---|---|
| **Ne** | Yüz fotoğrafında **ağır makyaj** olup olmadığını söyleyen ikili sınıflandırıcı |
| **Neden** | Cilt (akne) analizinden önce girdi kapısı: fondöten lezyonu örterse analiz yanlış çıkar, fotoğraf reddedilir |
| **Sınıflar** | **Makeup** (ağır makyaj) · **NoMakeup** (makyajsız ya da hafif makyaj) |
| **Veri** | MT + Makeup in the Wild, kendi aracımla elle etiketlendi: 4.434 incelendi, 4.298 kullanıldı |
| **Bölme** | train 3.008 · val 645 · test 645 (%70/15/15, seed 42) — **bütün deneylerde aynı** |
| **v1** | Tam yüz, transfer learning. En iyi: ResNet18 fine-tune — %81,09 doğruluk, F1 0,791, AUC 0,895 |
| **v2** | Yüz bölgeleri (tam yüz, göz, dudak, cilt) + öznitelik füzyonu. Final (doğrulamayla seçildi): ResNet18, 4 bölge, B1 — %82,48, F1 0,810, AUC 0,920, Makeup recall 0,801 |
| **Kod** | GitHub: github.com/sudeturan · Colab defterleri `notebooks/` altında |

**En önemli üç not**

1. Bütün deneyler **aynı bölmeyi** kullanır; v1 ve v2 farkı yalnızca yöntemden gelir.
2. Özgün v2 kodu stajdan sonra kayboldu. `notebooks/v2_face_regions_fusion.ipynb` yöntemi yeniden kurar; v2 sayılarının tek kaynağı bu defterdir. Staj raporundaki v2 sayıları (%91,3 vb.) staj sırasındaki notlardan gelir ve bu kodla doğrulanmamıştır.
3. Drive'daki bölmede sınıf klasörleri eski adlarıyla durur (`HeavyMakeup`, `NotHeavyMakeup`); grafiklerde bu adlar görünür. Anlamları *Makeup* / *NoMakeup* ile aynıdır.

## 2. Problem

Bluesense kullanıcıların yüklediği cilt fotoğraflarında akne gibi lezyonları tespit ediyor. Fondöten, kapatıcı ve kontür lezyonun rengini ve dokusunu örttüğü için böyle bir fotoğrafta segmentasyon modeli lezyonu kaçırır ya da yanlış sınıflar. Çözüm, analizden önce bir kapı (*input gating*): fotoğraf önce bu modelden geçer; ağır makyaj varsa analiz yapılmaz ve kullanıcıdan yeni fotoğraf istenir.

Hafif makyaj (rimel, hafif ruj) analizi bozmadığı için sınıf sınırı *makyajlı / makyajsız* değil, *ağır makyaj / değil* olarak çizildi. Bir girdi kapısında asıl risk ağır makyajlı bir fotoğrafın kaçmasıdır; bu yüzden doğruluğun yanında **Makeup recall** ve **macro F1** takip edildi.

## 3. Klasör düzeni

```
Projects/
├── data/                 görseller (git'te yok) + etiket kayıtları (git'te)
│   ├── raw/              indirilen setler: MT, MakeupWild, LADN, Kaggle (with_makeup / no_makeup)
│   ├── v1/labeled/       Makeup 1.472 · NoMakeup 2.826 · labels/ (CSV kayıtları)
│   ├── v1/split/         train / val / test
│   └── v2/labeled/       ikinci kontrolden sonraki set (ileriki eğitimler için)
├── docs/                 görseller, ekip raporu, bu dosya
├── experiments/v1/       3 deneyin metrikleri ve grafikleri
├── experiments/v2/       v2 defterinin bütün çıktıları
├── notebooks/            v1 × 3, v2 × 1 (Colab)
├── tools/                datasort, duplicate_cleaner, create_split, count_dataset, legacy/
└── requirements.txt
```

Google Drive'da: `MyDrive/HeavyMakeupCNN/dataset/split` (bölme) ve `MyDrive/HeavyMakeupCNN/experiments/` (defterlerin çıktıları). Model ağırlıkları (`best_model.pth`) yalnızca Drive'da.

## 4. Veri

### 4.1 Kaynaklar

| Kaynak | İçerik | Etiketlenen | Kullanım |
|---|---|---:|---|
| MT — Li vd., BeautyGAN, ACM MM 2018 | Hizalı makyajlı / makyajsız yüzler | 2.715 | eğitim |
| Makeup in the Wild — Chen, Dantcheva, Ross, ICB 2013 | Kontrolsüz koşullarda makyajlı yüzler | 376 | eğitim |
| LADN — Gu vd., ICCV 2019 | Makyaj öncesi / sonrası | 247 | saklandı |
| Kaggle makyaj seti | 26 çift, yaş/ülke bilgisi | — | referans |

Hazır setlerin etiketi (*makyajlı / makyajsız*) göreve uymadığı için her görsel yeniden etiketlendi.

### 4.2 Sınıf tanımları

- **Makeup:** fondöten, kapatıcı veya kontür cildi örtecek yoğunlukta. Cilt dokusu ve gözenekler seçilmiyor.
- **NoMakeup:** makyajsız ya da hafif / doğal makyaj; cilt dokusu görünüyor.
- **Skipped:** bulanık, yüz kapalı, karar verilemiyor. Eğitime girmez.

### 4.3 Süreç

| Tarih | Adım | Sonuç |
|---|---|---|
| 25–26 Tem | İlk etiketleme (MT, MIW) | MT 1.235 H / 1.347 NH / 133 S · MIW 243 H / 128 NH / 5 S |
| — | Kopya temizliği (pHash, Hamming ≤ 3) ve bölme | Makeup 1.472 · NoMakeup 2.826 → 3.008 / 645 / 645 |
| 27 Tem | İkinci kontrol: bütün NoMakeup | 812 onay · 940 → Makeup · 1.074 ayrıldı |
| 28 Tem | İkinci kontrol: atlanan / ayrılanlar (1.214) | 560 Makeup · 446 NoMakeup · 204 silindi · 4 atlandı |
| 28 Tem | LADN *makyaj öncesi* | 133 NH · 114 S |

v1 ve v2 eğitimleri ilk turun bölmesini kullanır. İkinci kontrol (`data/v2/labeled`) sınıf sınırının ilk turda kaydığını gösterdi (940 görsel Makeup'a taşındı); bu set ileriki bir eğitim için saklandı.

Kayıtlar `data/v1/labeled/labels/` altında: `mt_labels.csv`, `makeupwild_labels.csv`, `ladn_labels.csv`, `notheavy_review.csv`, `skipped_review.csv`.

### 4.4 Bölme

| Bölüm | Makeup | NoMakeup | Toplam |
|---|---:|---:|---:|
| train | 1.030 | 1.978 | 3.008 |
| val | 221 | 424 | 645 |
| test | 221 | 424 | 645 |
| toplam | 1.472 | 2.826 | 4.298 |

![Bölme](images/split.png)

Sınıf oranı 1 : 1,9. Her sınıf kendi içinde bölündü (stratified); `tools/create_split.py` aynı sonucu birebir verir (sklearn `train_test_split` iki adımda, `random_state=42`, dosya listesi sıralı).

## 5. Araçlar

```bash
pip install -r requirements.txt
cd tools
python -m datasort --config configs/heavy_makeup.yaml       # etiketleme (tarayıcıda açılır)
python duplicate_cleaner.py --input ../data/v1/labeled --output ../data/v1/cleaned
python create_split.py --input ../data/v1/labeled --output ../data/v1/split
python count_dataset.py ../data/v1/split
```

![datasort](images/datasort_ui.png)

**datasort:** görseli gösterir, tek tuşla sınıf klasörüne kopyalar/taşır. Tuşlar ayar dosyasından gelir (`h` Makeup, `l` NoMakeup), `S` atla, `Z` / Backspace geri al. Her karar `sort_log.csv` dosyasına yazılır; yeniden açınca kaldığı yerden devam eder. Yalnızca `127.0.0.1` üzerinde çalışır. Yeni bir iş için: `python -m datasort --source klasor --output cikti --classes "A:a,B:b"`.

`tools/legacy/` staj sırasında yazılan özgün betikler; değiştirilmedi, çalıştırılmaları için yolların düzenlenmesi gerekir.

## 6. v1 — tam yüz

**Ortak ayarlar:** 224 × 224, ImageNet normalizasyonu, hafif veri çoğaltma (yatay çevirme, ±10° döndürme, renk oynaması, ±%5 kaydırma ve ölçek), AdamW (lr 3e-4, weight decay 1e-4), ReduceLROnPlateau, CrossEntropy, batch 32, en fazla 30 epoch, erken durdurma (sabır 7), seed 42.

| Deney | Eğitilen | Parametre | Test doğr. | Macro F1 | ROC-AUC | Makeup recall | En iyi epoch |
|---|---|---:|---:|---:|---:|---:|---:|
| MobileNetV3-Large baz | sınıflandırıcı | 2.562 | %78,76 | 0,759 | 0,847 | 0,647 | 21 |
| ResNet18 baz | yeni fc | 1.026 | %76,43 | 0,721 | 0,836 | 0,538 | 15 |
| **ResNet18 fine-tune** | layer4 + fc | 8.394.754 | **%81,09** | **0,791** | **0,895** | **0,733** | 12 |

Fine-tune'da layer4 için lr 1e-5, fc için 1e-4, dropout 0,4. Eğitim 19. epoch'ta durdu, GPU'da 3,7 dakika, çıkarım 2,04 ms/görsel. Hata matrisi (test): Makeup 162 doğru / 59 kaçtı; NoMakeup 361 doğru / 63 yanlış alarm.

![v1 sonuçları](images/v1_bars.png)

**Yorum:** Omurganın tamamı dondurulunca çok az parametre eğitiliyor ve ImageNet öznitelikleri makyaj yoğunluğunu ayırmaya yetmiyor. Son bloğu küçük öğrenme oranıyla açmak doğruluğu 4,7 puan, Makeup recall değerini 0,54'ten 0,73'e çıkardı. Kalan hata: 221 ağır makyajlı test görselinin 59'u kaçıyor.

## 7. v2 — yüz bölgeleri + öznitelik füzyonu

### 7.1 Fikir

Tam yüz 224 piksele küçültülünce göz farı, eyeliner ve ruj küçük ayrıntılar olarak kalıyor. v2 yüzü dört girdiye ayırır ve her girdiye aynı CNN'i uygular.

### 7.2 Bölgeler (`face_regions.py`)

MediaPipe Face Landmarker yüzde 478 nokta bulur; nokta grupları MediaPipe'ın bağlantı listelerinden alınır.

| Bölge | Nasıl | Yakalaması beklenen |
|---|---|---|
| full | yüz çevresi kutusu, %12 pay | genel cilt tonu |
| eyes | iki göz + kaşlar, %15 pay | far, eyeliner, maskara |
| lips | dudak noktaları, %25 pay | ruj |
| skin | yüz çevresinin içi; göz-kaş ve dudak gri ile kapatılır | fondöten, kapatıcı, kontür |

![Dört girdi (tam yüz ve cilt pikselli)](images/regions_pix.png)

Her bölge 224 × 224'e getirilir ve bir kez diske yazılır (`/content/v2_regions`). Yüz bulunamazsa dört girdi de tüm görselden üretilir: 4.298 görselin yalnızca 2'sinde yüz bulunamadı.

### 7.3 Model ve eğitim

`RegionFusionNet`: ImageNet ağırlıklı ortak omurga (sınıflandırıcısı çıkarılmış) → her bölgeden *d* boyutlu vektör → birleştirme (*R × d*) → Dropout → Linear(256) → ReLU → Dropout → Linear(2).

AdamW (omurga 1e-4, baş 1e-3, weight decay 1e-4), cosine annealing, karışık duyarlık (AMP), label smoothing 0, hafif veri çoğaltma, en fazla 20 epoch, erken durdurma (sabır 6, doğrulama kaybı). Model seçimi doğrulama setiyle; test yalnızca raporlama için.

- **Aşama A:** {MobileNetV3-Large, ResNet18, EfficientNet-B0} × {yalnız tam yüz, dört bölge} = 6 deney.
- **Aşama B:** Aşama A'nın doğrulama macro F1'i en yüksek 3 deneyi × 2 ayar:
  - **B1 düzenlileştirme:** omurga lr 5e-5, weight decay 1e-3
  - **B2 güçlü veri çoğaltma:** daha geniş döndürme/kaydırma, hafif bulanıklık, label smoothing 0,1, 25 epoch

Bu iki ayar Aşama A'da görülen aşırı öğrenmeye (eğitim doğruluğu %96'ya çıkarken doğrulama %84 civarında kalması) karşı seçildi. Bu, el ile seçilmiş iki ayardır; sistematik bir arama (grid, Optuna) değildir.

### 7.4 Sonuçlar

**Aşama A**

| Deney | Omurga | Girdi | Val F1 | Test doğr. | Test F1 | ROC-AUC | Makeup recall | En iyi epoch | ms / görsel |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `A_mobilenet_v3_large_full` | MobileNetV3-Large | tam yüz | 0,816 | %83,10 | 0,804 | 0,902 | 0,674 | 4 | 2,9 |
| `A_mobilenet_v3_large_multi` | MobileNetV3-Large | 4 bölge | 0,830 | %81,86 | 0,787 | 0,907 | 0,633 | 3 | 11,5 |
| `A_resnet18_full` | ResNet18 | tam yüz | 0,829 | %84,96 | 0,833 | 0,911 | 0,783 | 2 | 3,0 |
| `A_resnet18_multi` | ResNet18 | 4 bölge | 0,845 | %84,96 | 0,834 | 0,915 | 0,796 | 5 | 17,6 |
| `A_efficientnet_b0_full` | EfficientNet-B0 | tam yüz | 0,844 | %82,95 | 0,811 | 0,905 | 0,751 | 3 | 5,0 |
| `A_efficientnet_b0_multi` | EfficientNet-B0 | 4 bölge | 0,831 | %80,00 | 0,774 | 0,894 | 0,670 | 2 | 15,4 |

![Aşama A](images/v2_stageA.png)

- Altı deneyin beşi v1'in en iyisini (%81,09) geçti. Kazancın bir kısmı boru hattının kendisinden gelir: noktalarla yüz kırpımı, omurganın tamamının küçük öğrenme oranıyla eğitilmesi, cosine annealing.
- Dört bölge tek başına pek katkı vermedi: ResNet18'de aynı doğrulukta recall ve AUC biraz arttı; MobileNetV3 ve EfficientNet-B0'da tam yüzden kötü kaldı.
- Bütün deneyler 2.–5. epoch'ta en iyi noktaya geldi, sonra ezberlemeye başladı.

**Aşama B** (doğrulama F1'ine göre en iyi 3: `A_resnet18_multi`, `A_efficientnet_b0_full`, `A_efficientnet_b0_multi`)

| Deney | Omurga | Girdi | Val F1 | Test doğr. | Test F1 | ROC-AUC | Makeup recall | En iyi epoch | ms / görsel |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `B1_reg_resnet18_multi` | ResNet18 | 4 bölge | 0,845 | %82,48 | 0,810 | 0,920 | 0,801 | 5 | 17,7 |
| `B2_aug_resnet18_multi` | ResNet18 | 4 bölge | 0,829 | %82,33 | 0,813 | 0,915 | 0,860 | 3 | 14,7 |
| `B1_reg_efficientnet_b0_full` | EfficientNet-B0 | tam yüz | 0,832 | %83,57 | 0,817 | 0,901 | 0,756 | 3 | 3,4 |
| `B2_aug_efficientnet_b0_full` | EfficientNet-B0 | tam yüz | 0,823 | %84,65 | 0,829 | 0,910 | 0,774 | 3 | 3,1 |
| `B1_reg_efficientnet_b0_multi` | EfficientNet-B0 | 4 bölge | 0,829 | %81,24 | 0,797 | 0,891 | 0,787 | 4 | 17,9 |
| `B2_aug_efficientnet_b0_multi` | EfficientNet-B0 | 4 bölge | 0,833 | %81,09 | 0,795 | 0,899 | 0,774 | 2 | 15,5 |

![Aşama B](images/v2_stageB.png)

- Doğruluk her zaman artmadı; Makeup recall her deneyde arttı. En yüksek recall B2 + ResNet18 (0,860; 221'den 31'i kaçtı).

**Final model:** `B1_reg_resnet18_multi` (doğrulama macro F1 0,845) — test doğruluğu %82,48, macro F1 0,810, ROC-AUC 0,920, Makeup recall 0,801; hata matrisi: Makeup 177 doğru / 44 kaçtı, NoMakeup 355 doğru / 69 yanlış alarm. T4'te 17,7 ms / görsel.

| | v1 en iyi | v2 final | Fark |
|---|---:|---:|---:|
| Test doğruluğu | %81,09 | %82,48 | +1,4 puan |
| Macro F1 | 0,791 | 0,810 | +0,019 |
| ROC-AUC | 0,895 | 0,920 | +0,025 |
| Makeup recall | 0,733 | 0,801 | +0,068 |
| Kaçan ağır makyaj (221'de) | 59 | 44 | −15 |

![v1 ve v2](images/v1_v2_compare.png)

![Final eğitim eğrileri](images/v2_final_curves.png)

**Yorum:** v2 ağır makyajı yakalamada ve ayırma gücünde (AUC) v1'den açıkça iyi. Testte en yüksek doğruluk Aşama A ResNet18'de (%84,96); seçim doğrulama setiyle yapıldığı için final o değil. Doğrulama ve test sıralamasındaki küçük fark 645 görsellik doğrulama setinin sınırını gösterir.

### 7.5 Çıktı dosyaları (`experiments/v2/`)

Her deney klasöründe `result.json` (ayarlar + metrikler), `history.csv`, `curves.png`, `confusion_matrix.png`, `roc_curve.png`, `classification_report.txt`. Kök klasörde `results_stage_a.csv`, `results_stage_b.csv`, `results_all.csv`, `final_model.json`, `stage_a_comparison.png`, `region_examples.png`, `dataset_counts.csv`, `region_cache_info.json`.

## 8. Ekip arkadaşının deneyleri

Bir ekip arkadaşım aynı veri setiyle başka modeller eğitti; sonuçlar onun çalışmasıdır (`docs/reports/model_comparison_report.pdf`): YOLOv8x-cls %83,72 · RetinaNet %83,10 · Faster R-CNN %82,79 · YOLO26x-cls %79,53 · YOLO11x-cls %76,74 · RT-DETR %71,78 (iyileştirilmiş %73,49). Ortak gözlem: bütün modellerde ağır makyaj sınıfı daha zor öğrenildi.

## 9. Yeniden çalıştırma

1. Bölmeyi Drive'da `MyDrive/HeavyMakeupCNN/dataset/split/{train,val,test}/{sınıf}/` olarak tut (yerelde `data/v1/split`).
2. Defteri Colab'da aç, *Çalışma zamanı → Çalışma zamanı türünü değiştir → GPU (T4)*.
3. Hücreleri sırayla çalıştır. Drive bağlama izni ilk hücrelerde istenir.
4. v1 defterleri 5–30 dakika sürer. v2 ücretsiz T4'te toplam 3–4 saat sürer (dört bölgeli deneyler yavaştır: her görsel dört kez okunur).
5. v2 kesilirse defteri yeniden çalıştır: `result.json` dosyası olan deneyler atlanır.
6. Çıktıları Drive'dan indirip `experiments/` altına koy; `.pth` dosyaları git'e girmez.

## 10. Bilinen durumlar

- **Kayıp v2 kodu:** Yöntem staj raporundan yeniden kuruldu. Rapordaki sayılarla buradaki sayılar farklıdır; sunumda ve README'de yalnızca bu defterin sayıları kullanılır.
- **Eski sınıf adları:** Drive'daki bölme ve v1 grafikleri `HeavyMakeup` / `NotHeavyMakeup` kullanır.
- **Colab uyarısı:** v2 eğitiminde sık görülen `AssertionError: can only test a child process` satırları Python 3.13 + DataLoader kapanışından gelir; eğitimi etkilemez.
- **Colab bağlantısı:** sekme kapanırsa ya da bilgisayar uykuya geçerse oturum düşebilir; biten deneyler kayıtlıdır.

## 11. Sonraki adımlar

- İkinci kontrolden geçmiş setle (`data/v2/labeled`) yeniden eğitim ve karşılaştırma.
- Girdi kapısı için karar eşiğini doğrulama setinde Makeup recall'a göre ayarlamak.
- LADN ve farklı ten renkleriyle test setini genişletmek; hata analizini görsel örneklerle yapmak.
- En iyi modeli ONNX'e çevirip çıkarım süresini mobilde ölçmek.

## 12. Sözlük

| Terim | Anlamı |
|---|---|
| Transfer learning | ImageNet'te eğitilmiş ağın ağırlıklarını başlangıç olarak kullanmak |
| Fine-tune | Önceden eğitilmiş katmanların bir kısmını küçük öğrenme oranıyla yeniden eğitmek |
| Face parsing / landmark | Yüzü anatomik bölgelere ayırmak; burada MediaPipe'ın 478 noktası kullanıldı |
| Feature fusion | Farklı girdilerden çıkan öznitelik vektörlerini birleştirip tek karar vermek |
| Macro F1 | İki sınıfın F1 değerlerinin ortalaması; dengesiz veride doğruluktan daha adil |
| Recall | Gerçek Makeup görsellerinden kaçının yakalandığı |
| ROC-AUC | Eşik seçiminden bağımsız ayırma gücü (1 = mükemmel) |
| pHash | Görselin 64 bitlik algısal özeti; neredeyse aynı görselleri bulmak için |
| AdamW | Ağırlık sönümünü gradyandan ayrı uygulayan Adam |
| Cosine annealing | Öğrenme oranını kosinüs eğrisiyle azaltmak |
| Label smoothing | Hedef etiketleri 1/0 yerine biraz yumuşatarak aşırı özgüveni azaltmak |
| Early stopping | Doğrulama kaybı düzelmeyince eğitimi durdurmak |

## 13. Kaynaklar

- C. Chen, A. Dantcheva, A. Ross. Automatic Facial Makeup Detection with Application in Face Recognition. ICB 2013.
- T. Li vd. BeautyGAN: Instance-level Facial Makeup Transfer with Deep Generative Adversarial Network. ACM MM 2018.
- Q. Gu vd. LADN: Local Adversarial Disentangling Network for Facial Makeup and De-Makeup. ICCV 2019.
- K. He vd. Deep Residual Learning for Image Recognition. CVPR 2016.
- A. Howard vd. Searching for MobileNetV3. ICCV 2019.
- M. Tan, Q. Le. EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks. ICML 2019.
- I. Loshchilov, F. Hutter. Decoupled Weight Decay Regularization. ICLR 2019.
- C. Lugaresi vd. MediaPipe: A Framework for Building Perception Pipelines. 2019.
