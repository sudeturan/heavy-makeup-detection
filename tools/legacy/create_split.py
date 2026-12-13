import os
import shutil
from sklearn.model_selection import train_test_split

# ============================
# AYARLAR
# ============================

BASE_DIR = "../dataset"

SOURCE = {
    "HeavyMakeup": os.path.join(BASE_DIR, "labeled", "HeavyMakeup"),
    "NotHeavyMakeup": os.path.join(BASE_DIR, "labeled", "NotHeavyMakeup")
}

DEST = os.path.join(BASE_DIR, "split")

TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15

RANDOM_STATE = 42

# ============================
# KLASÖRLERİ OLUŞTUR
# ============================

for split in ["train", "val", "test"]:
    for cls in SOURCE.keys():
        os.makedirs(os.path.join(DEST, split, cls), exist_ok=True)

# ============================
# HER SINIFI AYRI AYRI BÖL
# ============================

for class_name, folder in SOURCE.items():

    print(f"\nProcessing {class_name}")

    images = [
        x for x in os.listdir(folder)
        if x.lower().endswith((".jpg", ".jpeg", ".png"))
    ]

    train_files, temp_files = train_test_split(
        images,
        test_size=(1 - TRAIN_RATIO),
        random_state=RANDOM_STATE,
        shuffle=True
    )

    val_files, test_files = train_test_split(
        temp_files,
        test_size=0.5,
        random_state=RANDOM_STATE,
        shuffle=True
    )

    print(f"Train : {len(train_files)}")
    print(f"Val   : {len(val_files)}")
    print(f"Test  : {len(test_files)}")

    def copy_files(file_list, split_name):

        target = os.path.join(
            DEST,
            split_name,
            class_name
        )

        for file in file_list:

            shutil.copy2(
                os.path.join(folder, file),
                os.path.join(target, file)
            )

    copy_files(train_files, "train")
    copy_files(val_files, "val")
    copy_files(test_files, "test")

print("\nDataset başarıyla oluşturuldu!")