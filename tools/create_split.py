"""
Etiketli veriyi train / val / test olarak böler (sınıf bazında, katmanlı).

Her sınıf kendi içinde bölündüğü için sınıf oranı üç parçada da korunur.
Aynı --seed ile her çalıştırmada aynı bölme çıkar.

Kullanım:
    python create_split.py --input ../data/v1/labeled --output ../data/v1/split
    python create_split.py --input ../data/v2/labeled --output ../data/v2/split --ratios 0.7 0.15 0.15 --seed 42

Staj sırasında v1 için kullanılan ayar: %70 / %15 / %15, seed 42
→ Makeup 1030 / 221 / 221, NoMakeup 1978 / 424 / 424.
"""

import argparse
import csv
import shutil
from pathlib import Path

EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp", ".bmp")
SPLITS = ("train", "val", "test")


def split_files(files, ratios, seed):
    """
    Dosya listesini oranlara göre üçe böler.

    Staj sırasındaki bölmeyle birebir aynı sonucu vermek için aynı iki adımlı
    sklearn çağrısı kullanılır: önce train / geri kalan, sonra geri kalan val / test.
    (Windows'ta os.listdir alfabetik döndüğü için liste sıralanarak verilir.)
    """
    from sklearn.model_selection import train_test_split

    files = sorted(files)
    if len(files) < 3:
        print(f"  Uyarı: {len(files)} görselle bölme yapılamaz, hepsi train'e gitti.")
        return {"train": files, "val": [], "test": []}
    train, rest = train_test_split(files, test_size=1 - ratios[0], random_state=seed, shuffle=True)
    val_share = ratios[1] / (ratios[1] + ratios[2])
    val, test = train_test_split(rest, test_size=1 - val_share, random_state=seed, shuffle=True)
    return {"train": train, "val": val, "test": test}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True, type=Path, help="Alt klasörleri sınıf olan etiketli veri")
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--ratios", nargs=3, type=float, default=(0.70, 0.15, 0.15))
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--classes", nargs="*", help="Yalnızca bu sınıflar (varsayılan: tüm alt klasörler)")
    args = ap.parse_args()

    if abs(sum(args.ratios) - 1) > 1e-6:
        ap.error("Oranların toplamı 1 olmalı.")

    class_dirs = [p for p in sorted(args.input.iterdir()) if p.is_dir()]
    if args.classes:
        class_dirs = [p for p in class_dirs if p.name in args.classes]

    summary = []
    for class_dir in class_dirs:
        files = [p.name for p in class_dir.iterdir() if p.suffix.lower() in EXTENSIONS]
        if not files:  # ör. etiket kayıtlarının durduğu labels/ klasörü
            continue
        parts = split_files(files, args.ratios, args.seed)
        for split in SPLITS:
            target = args.output / split / class_dir.name
            target.mkdir(parents=True, exist_ok=True)
            for name in parts[split]:
                shutil.copy2(class_dir / name, target / name)
        counts = [len(parts[s]) for s in SPLITS]
        summary.append([class_dir.name, *counts, sum(counts)])
        print(f"{class_dir.name:<20} train {counts[0]:>5}  val {counts[1]:>4}  test {counts[2]:>4}")

    with open(args.output / "split_summary.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["class", *SPLITS, "total"])
        writer.writerows(summary)
    print(f"Özet: {args.output / 'split_summary.csv'}")


if __name__ == "__main__":
    main()
