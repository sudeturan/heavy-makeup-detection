# tools/legacy/

**[English](#english) · [Türkçe](#türkçe)**

## English

The original scripts written during the internship (July 2026), kept **unchanged** as a record. They have hard-coded paths (`../dataset/...`) and the old class names (`HeavyMakeup`, `NotHeavyMakeup`), so they do not run with the current folder layout. Use the tools one level up instead.

| Script | Used for | Replaced by |
|---|---|---|
| `label_dataset.py` | First labelling (OpenCV window, keys) of MT, Makeup in the Wild and LADN | `datasort` |
| `review_labels.py` | Second review of all NotHeavyMakeup images (27 July) | `datasort` + `configs/review_notheavy.yaml` |
| `review_skipped.py` | Second review of skipped images (28 July) | `datasort` |
| `duplicate_cleaner.py` | Duplicate removal with the `imagehash` library | `duplicate_cleaner.py` (same pHash, no extra library) |
| `create_split.py` | 70 / 15 / 15 split, `random_state=42` | `create_split.py` (same result, any classes) |

---

## Türkçe

Staj sırasında (Temmuz 2026) yazılan özgün betikler, kayıt olarak **değiştirilmeden** tutuluyor. Yolları sabit (`../dataset/...`) ve eski sınıf adlarını (`HeavyMakeup`, `NotHeavyMakeup`) kullandıkları için bugünkü klasör düzeniyle çalışmazlar. Bunların yerine bir üst klasördeki araçları kullan.

| Betik | Ne için kullanıldı | Yerini alan |
|---|---|---|
| `label_dataset.py` | MT, Makeup in the Wild ve LADN'nin ilk etiketlemesi (OpenCV penceresi, tuşlar) | `datasort` |
| `review_labels.py` | Bütün NotHeavyMakeup görsellerinin ikinci kontrolü (27 Temmuz) | `datasort` + `configs/review_notheavy.yaml` |
| `review_skipped.py` | Atlanan görsellerin ikinci kontrolü (28 Temmuz) | `datasort` |
| `duplicate_cleaner.py` | `imagehash` kütüphanesiyle kopya temizliği | `duplicate_cleaner.py` (aynı pHash, ek kütüphane yok) |
| `create_split.py` | %70 / %15 / %15 bölme, `random_state=42` | `create_split.py` (aynı sonuç, her sınıf sayısıyla) |
