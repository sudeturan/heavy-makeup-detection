import os
import cv2
import csv
import shutil

# ==================================================
# DATASET PATH
# ==================================================

#SOURCE_FOLDER = "../dataset/raw/MT/makeup"
#SOURCE_FOLDER = "../dataset/raw/MakeupWild/makeup/MAKE"
SOURCE_FOLDER = "../dataset/raw/LADNMakeupDataset/before"

#OUTPUT_FOLDER = "../dataset/labeled"
OUTPUT_FOLDER = "../dataset/labeled_version2/NotMakeup"

HEAVY_FOLDER = os.path.join(OUTPUT_FOLDER, "Makeup")
LIGHT_FOLDER = os.path.join(OUTPUT_FOLDER, "Makeup")
SKIP_FOLDER = os.path.join(OUTPUT_FOLDER, "Skipped")

#CSV_FILE = os.path.join(OUTPUT_FOLDER, "labels.csv")
#CSV_FILE = os.path.join(OUTPUT_FOLDER, "makeupwild_labels.csv")
CSV_FILE = os.path.join(OUTPUT_FOLDER, "ladn_labels.csv")

# ==================================================
# CREATE OUTPUT
# ==================================================

os.makedirs(HEAVY_FOLDER, exist_ok=True)
os.makedirs(LIGHT_FOLDER, exist_ok=True)
os.makedirs(SKIP_FOLDER, exist_ok=True)

if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["filename", "label"])

# ==================================================
# IMAGES
# ==================================================

images = sorted([
    x for x in os.listdir(SOURCE_FOLDER)
    if x.lower().endswith((".png", ".jpg", ".jpeg"))
])

# Daha önce etiketlenen dosyaları oku
processed = set()

if os.path.exists(CSV_FILE):
    with open(CSV_FILE, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)  # başlığı geç
        for row in reader:
            if row:
                processed.add(row[0])

# Sadece etiketlenmemiş görselleri göster
images = [img for img in images if img not in processed]

total = len(images)

heavy = 0
light = 0
skip = 0

print(f"\nToplam {total} fotoğraf bulundu.\n")

# ==================================================
# LOOP
# ==================================================

for i, img_name in enumerate(images):

    img_path = os.path.join(SOURCE_FOLDER, img_name)

    img = cv2.imread(img_path)

    if img is None:
        continue

    view = img.copy()

    h, w = view.shape[:2]

    scale = 800 / max(h, w)

    if scale < 1:

        view = cv2.resize(
            view,
            (int(w * scale), int(h * scale))
        )

    cv2.putText(view,
                f"{i+1}/{total}",
                (20,35),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255,255,0),
                2)

    cv2.putText(view,
                f"Heavy:{heavy}",
                (20,70),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0,255,0),
                2)

    cv2.putText(view,
                f"Not Heavy:{light}",
                (20,100),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0,255,0),
                2)

    cv2.putText(view,
                f"Skipped:{skip}",
                (20,130),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0,255,255),
                2)

    cv2.putText(view,
                "H = Heavy",
                (20,180),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255,255,255),
                2)

    cv2.putText(view,
                "L = Not Heavy",
                (20,210),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255,255,255),
                2)

    cv2.putText(view,
                "S = Skip",
                (20,240),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255,255,255),
                2)

    cv2.putText(view,
                "Q = Quit",
                (20,270),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0,0,255),
                2)

    cv2.imshow("Heavy Makeup Label Tool", view)

    key = cv2.waitKey(0)

    if key == ord("h"):

        shutil.copy2(img_path,
                    os.path.join(HEAVY_FOLDER, img_name))

        label = "Heavy"

        heavy += 1

    elif key == ord("l"):

        shutil.copy2(img_path,
         os.path.join(LIGHT_FOLDER, img_name))

        label = "NotHeavy"

        light += 1

    elif key == ord("s"):

        shutil.copy2(img_path,
                     os.path.join(SKIP_FOLDER, img_name))

        label = "Skipped"

        skip += 1

    elif key == ord("q"):

        break

    else:

        continue

    with open(CSV_FILE,
              "a",
              newline="",
              encoding="utf-8") as f:

        writer = csv.writer(f)

        writer.writerow([img_name, label])

cv2.destroyAllWindows()

print("\n===============================")
print("ETIKETLEME BITTI")
print("===============================")
print("Heavy      :", heavy)
print("Not Heavy  :", light)
print("Skipped    :", skip)