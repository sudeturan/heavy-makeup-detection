"""
Tekrar eden (aynı ya da çok benzer) görselleri bulur ve yalnızca birini tutar.

Yöntem: algısal özet (pHash). Görsel 32x32 gri tona küçültülür, DCT alınır,
sol üstteki 8x8 düşük frekans bloğu medyanla karşılaştırılarak 64 bitlik özet
çıkar. İki özet arasındaki farklı bit sayısı (Hamming mesafesi) eşik değerinin
altındaysa görseller kopya sayılır. Bu, imagehash kütüphanesinin phash
fonksiyonuyla aynı algoritmadır; ek kütüphane gerektirmez.

Kullanım:
    python duplicate_cleaner.py --input ../data/v1/labeled --output ../data/v1/cleaned
    python duplicate_cleaner.py --input ../data/v1/labeled --output ../data/v1/cleaned --threshold 3

--input içindeki her alt klasör bir sınıf kabul edilir; kopyalar sınıf içinde aranır.
Kaynak klasöre dokunulmaz, tutulan görseller --output altına kopyalanır.
"""

import argparse
import csv
import shutil
from pathlib import Path

import cv2
import numpy as np

EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp", ".bmp")


def phash(path: Path):
    """64 bitlik algısal özet; okunamayan dosyada None."""
    data = np.fromfile(str(path), dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_GRAYSCALE) if data.size else None
    if img is None:
        return None
    small = cv2.resize(img, (32, 32), interpolation=cv2.INTER_AREA).astype(np.float32)
    low = cv2.dct(small)[:8, :8]
    return (low > np.median(low)).flatten()


def clean_class(src: Path, dst: Path, threshold: int, report: list):
    dst.mkdir(parents=True, exist_ok=True)
    kept_hashes = []  # (özet, dosya adı)
    stats = {"total": 0, "kept": 0, "duplicate": 0, "unreadable": 0}

    for path in sorted(p for p in src.iterdir() if p.suffix.lower() in EXTENSIONS):
        stats["total"] += 1
        h = phash(path)
        if h is None:
            stats["unreadable"] += 1
            report.append([src.name, path.name, "Unreadable", ""])
            continue

        match = next((name for old, name in kept_hashes
                      if np.count_nonzero(h != old) <= threshold), None)
        if match:
            stats["duplicate"] += 1
            report.append([src.name, path.name, "Duplicate", match])
        else:
            kept_hashes.append((h, path.name))
            shutil.copy2(path, dst / path.name)
            stats["kept"] += 1
            report.append([src.name, path.name, "Kept", ""])
    return stats


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--threshold", type=int, default=3, help="Kopya sayılacak en büyük bit farkı (varsayılan 3)")
    args = ap.parse_args()

    report = []
    for class_dir in sorted(p for p in args.input.iterdir() if p.is_dir()):
        if not any(p.suffix.lower() in EXTENSIONS for p in class_dir.iterdir()):
            continue  # görsel içermeyen klasör (ör. labels/)
        stats = clean_class(class_dir, args.output / class_dir.name, args.threshold, report)
        print(f"{class_dir.name:<20} toplam {stats['total']:>5}  tutulan {stats['kept']:>5}  "
              f"kopya {stats['duplicate']:>4}  okunamayan {stats['unreadable']:>3}")

    report_path = args.output / "duplicate_report.csv"
    with open(report_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["class", "filename", "status", "duplicate_of"])
        writer.writerows(report)
    print(f"Rapor: {report_path}")


if __name__ == "__main__":
    main()
