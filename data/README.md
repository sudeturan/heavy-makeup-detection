# data/

**[English](#english) · [Türkçe](#türkçe)**

## English

All images used in the project live here. Images are **not** pushed to GitHub (dataset licences); on GitHub this folder only holds this file and the label logs.

```
data/
├── raw/                    downloaded datasets, unchanged
│   ├── MT/                 with_makeup/, no_makeup/
│   ├── MakeupWild/         with_makeup/, no_makeup/
│   ├── LADN/               with_makeup/ (after makeup), no_makeup/ (before makeup)
│   └── Kaggle/             with_makeup/, no_makeup/, make_up.csv
│
├── v1/
│   ├── labeled/            hand-labelled images: Makeup 1,472 · NoMakeup 2,826
│   │   └── labels/         label logs (CSV) — in git
│   └── split/              train 3,008 · val 645 · test 645 (70 / 15 / 15, seed 42)
│
└── v2/
    └── labeled/            images after the second review: Makeup, NoMakeup
```

**Classes** — *Makeup*: heavy makeup dense enough to affect skin analysis · *NoMakeup*: no makeup or light / natural makeup.

**Every experiment (v1 and v2) trains on `v1/split`**, so results are directly comparable. `v2/labeled` is the result of the second label review and is kept for future training.

### Label logs (`v1/labeled/labels/`)

| File | Rows | What it records |
|---|---:|---|
| `mt_labels.csv` | 2,715 | First labelling of MT: 1,235 Heavy · 1,347 NotHeavy · 133 Skipped |
| `makeupwild_labels.csv` | 376 | First labelling of MIW: 243 Heavy · 128 NotHeavy · 5 Skipped |
| `ladn_labels.csv` | 247 | LADN *before makeup* images: 133 NotHeavy · 114 Skipped |
| `notheavy_review.csv` | 2,826 | Second review of all NoMakeup images: 812 confirmed · 940 moved to Makeup · 1,074 set aside |
| `skipped_review.csv` | 1,214 | Second review of skipped / set-aside images: 560 Makeup · 446 NoMakeup · 204 deleted · 4 skipped |

The logs use the old class names (`Heavy`, `NotHeavy`, `HeavyMakeup`, `NotHeavyMakeup`); they mean the same as *Makeup* and *NoMakeup*.

### Rebuilding the split

```bash
cd tools
python create_split.py --input ../data/v1/labeled --output ../data/v1/split
python count_dataset.py ../data/v1/split
```

---

## Türkçe

Projede kullanılan bütün görseller burada. Görseller veri seti lisansları nedeniyle GitHub'a **yüklenmez**; GitHub'da bu klasörde yalnızca bu dosya ve etiket kayıtları görünür.

```
data/
├── raw/                    indirilen veri setleri, olduğu gibi
│   ├── MT/                 with_makeup/, no_makeup/
│   ├── MakeupWild/         with_makeup/, no_makeup/
│   ├── LADN/               with_makeup/ (makyaj sonrası), no_makeup/ (makyaj öncesi)
│   └── Kaggle/             with_makeup/, no_makeup/, make_up.csv
│
├── v1/
│   ├── labeled/            elle etiketlenmiş görseller: Makeup 1.472 · NoMakeup 2.826
│   │   └── labels/         etiket kayıtları (CSV) — git'te
│   └── split/              train 3.008 · val 645 · test 645 (%70 / %15 / %15, seed 42)
│
└── v2/
    └── labeled/            ikinci kontrolden sonraki görseller: Makeup, NoMakeup
```

**Sınıflar** — *Makeup*: cilt analizini bozacak yoğunlukta (ağır) makyaj · *NoMakeup*: makyajsız ya da hafif / doğal makyaj.

**Bütün deneyler (v1 ve v2) `v1/split` ile eğitilir**; sonuçlar doğrudan karşılaştırılabilir. `v2/labeled` ikinci etiket kontrolünün sonucudur, ileriki eğitimler için saklanır.

### Etiket kayıtları (`v1/labeled/labels/`)

| Dosya | Satır | Ne kaydeder |
|---|---:|---|
| `mt_labels.csv` | 2.715 | MT'nin ilk etiketlemesi: 1.235 Heavy · 1.347 NotHeavy · 133 Skipped |
| `makeupwild_labels.csv` | 376 | MIW'nin ilk etiketlemesi: 243 Heavy · 128 NotHeavy · 5 Skipped |
| `ladn_labels.csv` | 247 | LADN *makyaj öncesi* görselleri: 133 NotHeavy · 114 Skipped |
| `notheavy_review.csv` | 2.826 | Bütün NoMakeup görsellerinin ikinci kontrolü: 812 onaylandı · 940 Makeup'a taşındı · 1.074 ayrıldı |
| `skipped_review.csv` | 1.214 | Atlanan / ayrılan görsellerin ikinci kontrolü: 560 Makeup · 446 NoMakeup · 204 silindi · 4 atlandı |

Kayıtlarda eski sınıf adları geçer (`Heavy`, `NotHeavy`, `HeavyMakeup`, `NotHeavyMakeup`); anlamları *Makeup* ve *NoMakeup* ile aynıdır.

### Bölmeyi yeniden üretmek

```bash
cd tools
python create_split.py --input ../data/v1/labeled --output ../data/v1/split
python count_dataset.py ../data/v1/split
```
