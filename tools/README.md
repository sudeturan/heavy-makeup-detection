# tools/

**[English](#english) · [Türkçe](#türkçe)**

## English

Data tools written for this project. None of them is tied to makeup: they work on any folder of images.

```bash
pip install -r ../requirements.txt
cd tools
```

### datasort — labelling in the browser

<p align="center"><img src="../docs/images/datasort_ui.png" width="700" alt="datasort"></p>

Shows images one by one in a local web page; one key press puts the image into a class folder.

```bash
python -m datasort --config configs/heavy_makeup.yaml                              # this project
python -m datasort --config configs/heavy_makeup.yaml --source ../data/raw/LADN/no_makeup   # another source
python -m datasort --source new_photos --output sorted --classes "Cat:c,Dog:d"      # any new task, no config
```

| Key | Action |
|---|---|
| class keys from the config (`h`, `l` …) | put the image into that class |
| `S` | skip (logged, not copied) |
| `Z` or Backspace | undo the last decision |

- **Config file** (YAML or JSON): title, source, output, `copy` / `move`, classes with key, colour and description. Examples: [`configs/`](configs/) — including a three-class example.
- **Resumes:** every decision is written to `sort_log.csv` in the output folder; starting again continues where you stopped.
- **Safe:** runs only on `127.0.0.1`; in copy mode the source is never touched. Stop with Ctrl+C.
- **No extra libraries:** the web server is Python's standard library (`http.server`); YAML configs need PyYAML.

| File | Role |
|---|---|
| `__main__.py` | command line |
| `config.py` | reads and checks the config (single-letter keys, no clashes, `z` reserved for undo) |
| `session.py` | queue, decisions, undo, CSV log, resume |
| `server.py` | local web server and JSON API |
| `static/index.html` | the interface |

### Data scripts

| Script | Example | What it does |
|---|---|---|
| `duplicate_cleaner.py` | `python duplicate_cleaner.py --input ../data/v1/labeled --output ../data/v1/cleaned` | 64-bit perceptual hash (pHash); images within Hamming distance 3 count as copies and only one is kept. Writes `duplicate_report.csv` |
| `create_split.py` | `python create_split.py --input ../data/v1/labeled --output ../data/v1/split` | Per-class 70 / 15 / 15 split, `--seed 42`. Reproduces the internship split exactly |
| `count_dataset.py` | `python count_dataset.py ../data/v1/split` | Images per class (and split) |

Folders without images (e.g. `labels/`) are ignored by all three.

### legacy/

The scripts written during the internship, unchanged, for reference. The tools above replace them. See [`legacy/README.md`](legacy/README.md).

---

## Türkçe

Bu proje için yazılmış veri araçları. Hiçbiri makyaja bağlı değil; her görsel klasöründe çalışır.

```bash
pip install -r ../requirements.txt
cd tools
```

### datasort — tarayıcıda etiketleme

Görselleri yerel bir web sayfasında tek tek gösterir; tek tuşla görsel bir sınıf klasörüne gider.

```bash
python -m datasort --config configs/heavy_makeup.yaml                              # bu proje
python -m datasort --config configs/heavy_makeup.yaml --source ../data/raw/LADN/no_makeup   # başka kaynak
python -m datasort --source yeni_fotolar --output ayrilmis --classes "Kedi:k,Kopek:d"   # ayar dosyasız, yeni iş
```

| Tuş | İşlem |
|---|---|
| ayar dosyasındaki sınıf tuşları (`h`, `l` …) | görseli o sınıfa koy |
| `S` | atla (kayda geçer, kopyalanmaz) |
| `Z` ya da Backspace | son kararı geri al |

- **Ayar dosyası** (YAML ya da JSON): başlık, kaynak, çıktı, `copy` / `move`, tuşu, rengi ve açıklamasıyla sınıflar. Örnekler: [`configs/`](configs/) — üç sınıflı bir örnek de var.
- **Kaldığı yerden devam:** her karar çıktı klasöründeki `sort_log.csv` dosyasına yazılır; yeniden başlatınca kaldığın yerden devam eder.
- **Güvenli:** yalnızca `127.0.0.1` üzerinde çalışır; copy modunda kaynağa dokunmaz. Kapatmak için Ctrl+C.
- **Ek kütüphane yok:** web sunucusu Python'un standart kütüphanesi (`http.server`); YAML ayarları için PyYAML gerekir.

| Dosya | Görevi |
|---|---|
| `__main__.py` | komut satırı |
| `config.py` | ayar dosyasını okur ve denetler (tek harfli tuşlar, çakışma yok, `z` geri almaya ayrılmış) |
| `session.py` | kuyruk, kararlar, geri alma, CSV kaydı, devam |
| `server.py` | yerel web sunucusu ve JSON API |
| `static/index.html` | arayüz |

### Veri betikleri

| Betik | Örnek | Ne yapar |
|---|---|---|
| `duplicate_cleaner.py` | `python duplicate_cleaner.py --input ../data/v1/labeled --output ../data/v1/cleaned` | 64 bit algısal özet (pHash); Hamming mesafesi 3 ve altındaki görseller kopya sayılır, biri tutulur. `duplicate_report.csv` yazar |
| `create_split.py` | `python create_split.py --input ../data/v1/labeled --output ../data/v1/split` | Sınıf bazında %70 / %15 / %15, `--seed 42`. Staj bölmesini birebir üretir |
| `count_dataset.py` | `python count_dataset.py ../data/v1/split` | Sınıf (ve bölüm) başına görsel sayısı |

Görsel içermeyen klasörleri (ör. `labels/`) üçü de atlar.

### legacy/

Staj sırasında yazılan betikler, değiştirilmeden, kayıt için. Yukarıdaki araçlar bunların yerini alır. Bkz. [`legacy/README.md`](legacy/README.md).
