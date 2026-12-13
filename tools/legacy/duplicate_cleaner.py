import os
import shutil
import imagehash
from PIL import Image
from tqdm import tqdm
import csv

# ==========================
# PATHS
# ==========================

BASE_DATASET = "../dataset"

INPUT_DIRS = {
    "Heavy": os.path.join(BASE_DATASET, "labeled", "HeavyMakeup"),
    "NotHeavy": os.path.join(BASE_DATASET, "labeled", "NotHeavyMakeup")
}

OUTPUT_DIRS = {
    "Heavy": os.path.join(BASE_DATASET, "cleaned", "HeavyMakeup"),
    "NotHeavy": os.path.join(BASE_DATASET, "cleaned", "NotHeavyMakeup")
}

REPORT_DIR = os.path.join(BASE_DATASET, "reports")
REPORT_FILE = os.path.join(REPORT_DIR, "duplicate_report.csv")

HASH_THRESHOLD = 3

os.makedirs(REPORT_DIR, exist_ok=True)

for folder in OUTPUT_DIRS.values():
    os.makedirs(folder, exist_ok=True)

report_rows = []

# ==========================
# PROCESS
# ==========================

for class_name in INPUT_DIRS:

    source = INPUT_DIRS[class_name]
    target = OUTPUT_DIRS[class_name]

    print(f"\nProcessing {class_name}...")

    hashes = []

    total = 0
    duplicate = 0
    kept = 0

    images = sorted([
        x for x in os.listdir(source)
        if x.lower().endswith((".jpg", ".jpeg", ".png"))
    ])

    for image_name in tqdm(images):

        total += 1

        image_path = os.path.join(source, image_name)

        try:

            img = Image.open(image_path).convert("RGB")

            phash = imagehash.phash(img)

        except:

            continue

        is_duplicate = False

        for old_hash, _ in hashes:

            if phash - old_hash <= HASH_THRESHOLD:

                duplicate += 1

                report_rows.append([
                    class_name,
                    image_name,
                    "Duplicate"
                ])

                is_duplicate = True

                break

        if not is_duplicate:

            hashes.append((phash, image_name))

            kept += 1

            shutil.copy2(
                image_path,
                os.path.join(target, image_name)
            )

            report_rows.append([
                class_name,
                image_name,
                "Kept"
            ])

    print("------------------------")
    print("Total      :", total)
    print("Kept       :", kept)
    print("Duplicate  :", duplicate)

# ==========================
# SAVE REPORT
# ==========================

with open(REPORT_FILE,
          "w",
          newline="",
          encoding="utf-8") as f:

    writer = csv.writer(f)

    writer.writerow([
        "Class",
        "Filename",
        "Status"
    ])

    writer.writerows(report_rows)

print("\nDuplicate report saved.")
print(REPORT_FILE)