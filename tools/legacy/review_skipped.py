import os
import cv2
import csv
import shutil
import numpy as np
from datetime import datetime


# ==================================================
# PATHS
# ==================================================

SOURCE_FOLDER = "../dataset/labeled/Skipped"

MAKEUP_FOLDER = "../dataset/labeled/Makeup"
NOT_MAKEUP_FOLDER = "../dataset/labeled/NotMakeup"

REPORT_FOLDER = "../dataset/labeled"
CSV_FILE = os.path.join(REPORT_FOLDER, "skipped_review.csv")


# ==================================================
# WINDOW SETTINGS
# ==================================================

IMAGE_AREA_WIDTH = 900
IMAGE_AREA_HEIGHT = 800
PANEL_WIDTH = 400

WINDOW_WIDTH = IMAGE_AREA_WIDTH + PANEL_WIDTH
WINDOW_HEIGHT = IMAGE_AREA_HEIGHT

WINDOW_NAME = "Skipped Dataset Review"


# ==================================================
# COLORS
# OpenCV BGR format
# ==================================================

BACKGROUND_COLOR = (24, 24, 24)
PANEL_COLOR = (36, 36, 36)

WHITE = (240, 240, 240)
GRAY = (165, 165, 165)
GREEN = (90, 210, 120)
YELLOW = (80, 210, 240)
RED = (90, 90, 240)
BLUE = (230, 170, 70)
ORANGE = (70, 150, 245)


# ==================================================
# FILE HELPERS
# ==================================================

def create_directories():
    os.makedirs(SOURCE_FOLDER, exist_ok=True)
    os.makedirs(MAKEUP_FOLDER, exist_ok=True)
    os.makedirs(NOT_MAKEUP_FOLDER, exist_ok=True)
    os.makedirs(REPORT_FOLDER, exist_ok=True)


def create_csv_if_missing():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            writer.writerow([
                "filename",
                "decision",
                "source_path",
                "destination_path",
                "review_time"
            ])


def load_processed_images():
    """
    Daha önce kesin karar verilmiş görselleri okur.

    Makeup, NotMakeup ve Deleted kararları tekrar gösterilmez.
    SkippedAgain kararları ise tekrar gösterilir.
    """

    processed = set()

    if not os.path.exists(CSV_FILE):
        return processed

    with open(CSV_FILE, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            filename = row.get("filename")
            decision = row.get("decision")

            if not filename:
                continue

            if decision in {
                "MovedToMakeup",
                "MovedToNotMakeup",
                "Deleted",
                "Unreadable"
            }:
                processed.add(filename)

    return processed


def save_review_result(
    filename,
    decision,
    source_path="",
    destination_path=""
):
    review_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            filename,
            decision,
            source_path,
            destination_path,
            review_time
        ])


def get_unique_destination_path(destination_folder, filename):
    """
    Aynı isimde bir dosya varsa üzerine yazmaz.
    Dosya adına _1, _2 gibi ekler koyar.
    """

    destination_path = os.path.join(destination_folder, filename)

    if not os.path.exists(destination_path):
        return destination_path

    name, extension = os.path.splitext(filename)
    counter = 1

    while True:
        new_filename = f"{name}_{counter}{extension}"

        destination_path = os.path.join(
            destination_folder,
            new_filename
        )

        if not os.path.exists(destination_path):
            return destination_path

        counter += 1


# ==================================================
# IMAGE HELPERS
# ==================================================

def resize_image_to_fit(image, target_width, target_height):
    height, width = image.shape[:2]

    if height == 0 or width == 0:
        return image

    width_scale = target_width / width
    height_scale = target_height / height

    scale = min(width_scale, height_scale)

    new_width = max(1, int(width * scale))
    new_height = max(1, int(height * scale))

    interpolation = (
        cv2.INTER_AREA
        if scale < 1
        else cv2.INTER_CUBIC
    )

    return cv2.resize(
        image,
        (new_width, new_height),
        interpolation=interpolation
    )


def place_image_on_canvas(image):
    """
    Fotoğrafı sol alana ortalar.
    Fotoğrafın üstüne hiçbir yazı yazmaz.
    """

    image_area = np.full(
        (IMAGE_AREA_HEIGHT, IMAGE_AREA_WIDTH, 3),
        BACKGROUND_COLOR,
        dtype=np.uint8
    )

    resized_image = resize_image_to_fit(
        image,
        IMAGE_AREA_WIDTH,
        IMAGE_AREA_HEIGHT
    )

    image_height, image_width = resized_image.shape[:2]

    x_start = (IMAGE_AREA_WIDTH - image_width) // 2
    y_start = (IMAGE_AREA_HEIGHT - image_height) // 2

    image_area[
        y_start:y_start + image_height,
        x_start:x_start + image_width
    ] = resized_image

    return image_area


# ==================================================
# PANEL HELPERS
# ==================================================

def draw_text(
    panel,
    text,
    x,
    y,
    font_scale=0.65,
    color=WHITE,
    thickness=1
):
    cv2.putText(
        panel,
        text,
        (x, y),
        cv2.FONT_HERSHEY_SIMPLEX,
        font_scale,
        color,
        thickness,
        cv2.LINE_AA
    )


def draw_progress_bar(
    panel,
    current,
    total,
    x=25,
    y=210,
    width=350,
    height=18
):
    cv2.rectangle(
        panel,
        (x, y),
        (x + width, y + height),
        (80, 80, 80),
        thickness=-1
    )

    progress = current / total if total > 0 else 0
    filled_width = int(width * progress)

    if filled_width > 0:
        cv2.rectangle(
            panel,
            (x, y),
            (x + filled_width, y + height),
            GREEN,
            thickness=-1
        )

    percentage = int(progress * 100)

    draw_text(
        panel,
        f"%{percentage}",
        x + width - 58,
        y - 8,
        font_scale=0.55,
        color=WHITE
    )


def create_information_panel(
    filename,
    current_index,
    total,
    moved_makeup,
    moved_not_makeup,
    kept_skipped,
    deleted
):
    panel = np.full(
        (WINDOW_HEIGHT, PANEL_WIDTH, 3),
        PANEL_COLOR,
        dtype=np.uint8
    )

    draw_text(
        panel,
        "MAKEUP DATASET",
        25,
        48,
        font_scale=0.9,
        color=WHITE,
        thickness=2
    )

    draw_text(
        panel,
        "SKIPPED REVIEW",
        25,
        80,
        font_scale=0.75,
        color=BLUE,
        thickness=2
    )

    cv2.line(
        panel,
        (25, 105),
        (PANEL_WIDTH - 25, 105),
        (90, 90, 90),
        thickness=1
    )

    draw_text(
        panel,
        "Dosya:",
        25,
        140,
        font_scale=0.55,
        color=GRAY
    )

    displayed_filename = filename

    if len(displayed_filename) > 40:
        displayed_filename = displayed_filename[:37] + "..."

    draw_text(
        panel,
        displayed_filename,
        25,
        168,
        font_scale=0.52,
        color=WHITE
    )

    draw_text(
        panel,
        f"Gorsel: {current_index} / {total}",
        25,
        198,
        font_scale=0.6,
        color=WHITE
    )

    draw_progress_bar(
        panel,
        current_index,
        total
    )

    remaining = max(total - current_index, 0)

    draw_text(
        panel,
        f"Kalan: {remaining}",
        25,
        260,
        font_scale=0.62,
        color=WHITE
    )

    cv2.line(
        panel,
        (25, 285),
        (PANEL_WIDTH - 25, 285),
        (90, 90, 90),
        thickness=1
    )

    draw_text(
        panel,
        "Bu oturumdaki sonuclar",
        25,
        320,
        font_scale=0.62,
        color=GRAY
    )

    draw_text(
        panel,
        f"Makeup'a tasinan: {moved_makeup}",
        25,
        357,
        font_scale=0.6,
        color=GREEN
    )

    draw_text(
        panel,
        f"NotMakeup'a tasinan: {moved_not_makeup}",
        25,
        394,
        font_scale=0.6,
        color=BLUE
    )

    draw_text(
        panel,
        f"Skipped kalan: {kept_skipped}",
        25,
        431,
        font_scale=0.6,
        color=YELLOW
    )

    draw_text(
        panel,
        f"Silinen: {deleted}",
        25,
        468,
        font_scale=0.6,
        color=RED
    )

    cv2.line(
        panel,
        (25, 495),
        (PANEL_WIDTH - 25, 495),
        (90, 90, 90),
        thickness=1
    )

    draw_text(
        panel,
        "KONTROLLER",
        25,
        530,
        font_scale=0.7,
        color=WHITE,
        thickness=2
    )

    draw_text(
        panel,
        "H  Makeup klasorune tasi",
        25,
        568,
        font_scale=0.58,
        color=GREEN
    )

    draw_text(
        panel,
        "L  NotMakeup klasorune tasi",
        25,
        604,
        font_scale=0.58,
        color=BLUE
    )

    draw_text(
        panel,
        "S  Skipped klasorunde birak",
        25,
        640,
        font_scale=0.58,
        color=YELLOW
    )

    draw_text(
        panel,
        "D  Fotografı kalici sil",
        25,
        676,
        font_scale=0.58,
        color=RED
    )

    draw_text(
        panel,
        "Q  Kaydet ve cik",
        25,
        712,
        font_scale=0.58,
        color=ORANGE
    )

    draw_text(
        panel,
        "Buyuk-kucuk harf fark etmez.",
        25,
        760,
        font_scale=0.47,
        color=GRAY
    )

    return panel


def create_window_view(
    image,
    filename,
    current_index,
    total,
    moved_makeup,
    moved_not_makeup,
    kept_skipped,
    deleted
):
    image_area = place_image_on_canvas(image)

    information_panel = create_information_panel(
        filename=filename,
        current_index=current_index,
        total=total,
        moved_makeup=moved_makeup,
        moved_not_makeup=moved_not_makeup,
        kept_skipped=kept_skipped,
        deleted=deleted
    )

    return np.hstack((image_area, information_panel))


# ==================================================
# SUMMARY
# ==================================================

def print_summary(
    title,
    moved_makeup,
    moved_not_makeup,
    kept_skipped,
    deleted,
    unreadable
):
    print("\n======================================")
    print(title)
    print("======================================")
    print(f"Makeup'a tasinan     : {moved_makeup}")
    print(f"NotMakeup'a tasinan  : {moved_not_makeup}")
    print(f"Skipped kalan        : {kept_skipped}")
    print(f"Silinen              : {deleted}")
    print(f"Okunamayan           : {unreadable}")
    print(f"Rapor                 : {CSV_FILE}")


# ==================================================
# MAIN
# ==================================================

def main():
    create_directories()
    create_csv_if_missing()

    processed_images = load_processed_images()

    valid_extensions = (
        ".png",
        ".jpg",
        ".jpeg",
        ".bmp",
        ".webp"
    )

    images = sorted([
        filename
        for filename in os.listdir(SOURCE_FOLDER)
        if filename.lower().endswith(valid_extensions)
        and filename not in processed_images
    ])

    total = len(images)

    if total == 0:
        print("\nKontrol edilecek yeni görsel bulunamadı.")
        print(f"Kaynak klasör: {SOURCE_FOLDER}")
        return

    moved_makeup = 0
    moved_not_makeup = 0
    kept_skipped = 0
    deleted = 0
    unreadable = 0

    cv2.namedWindow(
        WINDOW_NAME,
        cv2.WINDOW_NORMAL
    )

    cv2.resizeWindow(
        WINDOW_NAME,
        WINDOW_WIDTH,
        WINDOW_HEIGHT
    )

    print("\n======================================")
    print("SKIPPED KLASORU KONTROLU BASLADI")
    print("======================================")
    print(f"Kontrol edilecek görsel: {total}")
    print(f"Kaynak: {SOURCE_FOLDER}")
    print(f"Makeup hedefi: {MAKEUP_FOLDER}")
    print(f"NotMakeup hedefi: {NOT_MAKEUP_FOLDER}")
    print(f"Rapor: {CSV_FILE}")
    print("======================================\n")

    for index, filename in enumerate(images, start=1):

        source_path = os.path.join(
            SOURCE_FOLDER,
            filename
        )

        # Dosya önceki işlem nedeniyle artık yoksa atla.
        if not os.path.exists(source_path):
            continue

        image = cv2.imread(source_path)

        if image is None:
            unreadable += 1

            save_review_result(
                filename=filename,
                decision="Unreadable",
                source_path=source_path,
                destination_path=""
            )

            print(f"Okunamayan görsel: {filename}")
            continue

        while True:
            window_view = create_window_view(
                image=image,
                filename=filename,
                current_index=index,
                total=total,
                moved_makeup=moved_makeup,
                moved_not_makeup=moved_not_makeup,
                kept_skipped=kept_skipped,
                deleted=deleted
            )

            cv2.imshow(
                WINDOW_NAME,
                window_view
            )

            key = cv2.waitKey(0) & 0xFF

            # Büyük harfi küçük harfe çevirir.
            if 65 <= key <= 90:
                key += 32

            # --------------------------------------
            # H -> Makeup klasörüne taşı
            # --------------------------------------
            if key == ord("h"):
                destination_path = get_unique_destination_path(
                    MAKEUP_FOLDER,
                    filename
                )

                shutil.move(
                    source_path,
                    destination_path
                )

                save_review_result(
                    filename=filename,
                    decision="MovedToMakeup",
                    source_path=source_path,
                    destination_path=destination_path
                )

                moved_makeup += 1
                break

            # --------------------------------------
            # L -> NotMakeup klasörüne taşı
            # --------------------------------------
            elif key == ord("l"):
                destination_path = get_unique_destination_path(
                    NOT_MAKEUP_FOLDER,
                    filename
                )

                shutil.move(
                    source_path,
                    destination_path
                )

                save_review_result(
                    filename=filename,
                    decision="MovedToNotMakeup",
                    source_path=source_path,
                    destination_path=destination_path
                )

                moved_not_makeup += 1
                break

            # --------------------------------------
            # S -> Skipped klasöründe bırak
            # --------------------------------------
            elif key == ord("s"):
                save_review_result(
                    filename=filename,
                    decision="SkippedAgain",
                    source_path=source_path,
                    destination_path=source_path
                )

                kept_skipped += 1
                break

            # --------------------------------------
            # D -> Kalıcı olarak sil
            # --------------------------------------
            elif key == ord("d"):
                try:
                    os.remove(source_path)

                    save_review_result(
                        filename=filename,
                        decision="Deleted",
                        source_path=source_path,
                        destination_path=""
                    )

                    deleted += 1
                    break

                except OSError as error:
                    print(
                        f"Dosya silinemedi: {filename}\n"
                        f"Hata: {error}"
                    )

            # --------------------------------------
            # Q -> Çık
            # --------------------------------------
            elif key == ord("q"):
                cv2.destroyAllWindows()

                print_summary(
                    title="KONTROL ERKEN SONLANDIRILDI",
                    moved_makeup=moved_makeup,
                    moved_not_makeup=moved_not_makeup,
                    kept_skipped=kept_skipped,
                    deleted=deleted,
                    unreadable=unreadable
                )

                return

            else:
                # Geçersiz tuşa basılırsa aynı fotoğraf kalır.
                continue

    cv2.destroyAllWindows()

    print_summary(
        title="KONTROL TAMAMLANDI",
        moved_makeup=moved_makeup,
        moved_not_makeup=moved_not_makeup,
        kept_skipped=kept_skipped,
        deleted=deleted,
        unreadable=unreadable
    )


if __name__ == "__main__":
    main()