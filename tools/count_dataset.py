"""
Bir veri klasöründeki görselleri sınıf (ve varsa train/val/test) bazında sayar.

Kullanım:
    python count_dataset.py ../data/v1/labeled
    python count_dataset.py ../data/v2/split --csv ../data/v2/counts.csv

Klasör yapısı ya sinif/gorsel ya da bolum/sinif/gorsel olabilir; ikisini de tanır.
"""

import argparse
import csv
from pathlib import Path

EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp", ".bmp")


def count_images(folder: Path) -> int:
    return sum(1 for p in folder.iterdir() if p.is_file() and p.suffix.lower() in EXTENSIONS)


def collect(root: Path):
    rows = []
    for first in sorted(p for p in root.iterdir() if p.is_dir()):
        subdirs = sorted(p for p in first.iterdir() if p.is_dir())
        if subdirs and count_images(first) == 0:
            for cls in subdirs:  # bolum/sinif yapısı
                rows.append((first.name, cls.name, count_images(cls)))
        elif count_images(first):  # sinif yapısı (görselsiz klasörler, ör. labels/, atlanır)
            rows.append(("-", first.name, count_images(first)))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", type=Path)
    ap.add_argument("--csv", type=Path, help="Sonucu CSV olarak da kaydet")
    args = ap.parse_args()

    rows = collect(args.root)
    print(f"{'Bölüm':<8} {'Sınıf':<22} {'Görsel':>7}")
    for split, cls, n in rows:
        print(f"{split:<8} {cls:<22} {n:>7}")
    print(f"{'':<8} {'TOPLAM':<22} {sum(r[2] for r in rows):>7}")

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["split", "class", "images"])
            writer.writerows(rows)


if __name__ == "__main__":
    main()
