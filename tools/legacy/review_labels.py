
# Kaynak klasör NotHeavyMakeup, amaç notHeavyMakeup klasörünü kontrol ederek yanlış labelların önüne geçmektir.
# H: görseli HeavyMakeup klasörüne taşır
# L: görseli yerinde bırakır ve kontrol edildi olarak kaydeder
# S: görseli atlar, dosyaya dokunmaz
# Q: programı kapatır
# Görselin üzerinde hiçbir yazı bulunmaz
# Bilgiler sağ taraftaki ayrı panelde gösterilir

import os
import cv2
import csv
import shutil
import numpy as np
from datetime import datetime

from HeavyMakeupCNN.src.review_skipped import MAKEUP_FOLDER


# ==================================================
# PATHS
# ==================================================

SOURCE_FOLDER = "../dataset/labeled/NotHeavyMakeup"
HEAVY_FOLDER = "../dataset/labeled/HeavyMakeup"
SKIPPED_FOLDER = "../dataset/labeled/Skipped"

REPORT_FOLDER = "../dataset/labeled"
CSV_FILE = os.path.join(REPORT_FOLDER, "notheavy_review.csv")


# ==================================================
# WINDOW SETTINGS
# ==================================================

IMAGE_AREA_WIDTH = 900
IMAGE_AREA_HEIGHT = 800
PANEL_WIDTH = 380

WINDOW_WIDTH = IMAGE_AREA_WIDTH + PANEL_WIDTH
WINDOW_HEIGHT = IMAGE_AREA_HEIGHT

WINDOW_NAME = "Not Heavy Makeup Dataset Review"


# ==================================================
# COLORS
# OpenCV uses BGR
# ==================================================

BACKGROUND_COLOR = (25, 25, 25)
PANEL_COLOR = (35, 35, 35)
WHITE = (240, 240, 240)
GRAY = (165, 165, 165)
GREEN = (90, 210, 120)
YELLOW = (80, 210, 240)
RED = (90, 90, 240)
BLUE = (230, 170, 70)


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def create_directories():
    """Gerekli klasörleri oluşturur."""

    os.makedirs(SOURCE_FOLDER, exist_ok=True)
    os.makedirs(HEAVY_FOLDER, exist_ok=True)
    os.makedirs(REPORT_FOLDER, exist_ok=True)
    os.makedirs(SKIPPED_FOLDER, exist_ok=True)


def create_csv_if_missing():
    """Rapor CSV dosyasını oluşturur."""

    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            writer.writerow([
                "filename",
                "decision",
                "source_folder",
                "destination_folder",
                "review_time"
            ])


def load_processed_images():
    """Daha önce kontrol edilen görselleri CSV'den okur."""

    processed = set()

    if not os.path.exists(CSV_FILE):
        return processed

    with open(CSV_FILE, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            filename = row.get("filename")

            if filename:
                processed.add(filename)

    return processed


def save_review_result(
    filename,
    decision,
    source_folder="",
    destination_folder=""
):
    """Verilen kararı CSV dosyasına kaydeder."""

    review_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            filename,
            decision,
            source_folder,
            destination_folder,
            review_time
        ])


def get_unique_destination_path(destination_folder, filename):
    """
    Hedef klasörde aynı isimde dosya varsa mevcut dosyanın
    üzerine yazmaz. Dosya adına sıra numarası ekler.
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


def resize_image_to_fit(image, target_width, target_height):
    """
    Görüntünün en-boy oranını bozmadan belirtilen alana sığdırır.
    Küçük görseller gerektiğinde büyütülür.
    """

    height, width = image.shape[:2]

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
    Görseli yazısız biçimde sol alana ortalayarak yerleştirir.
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


def draw_text(
    panel,
    text,
    x,
    y,
    font_scale=0.65,
    color=WHITE,
    thickness=1
):
    """Panel üzerine metin yazar."""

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
    y=205,
    width=330,
    height=18
):
    """Sağ panelde ilerleme çubuğu oluşturur."""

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
        x + width - 55,
        y - 8,
        font_scale=0.55,
        color=WHITE
    )


def create_information_panel(
    filename,
    current_index,
    total,
    moved_heavy,
    confirmed_notheavy,
    skipped
):
    """Görselden ayrı olan sağ bilgi panelini oluşturur."""

    panel = np.full(
        (WINDOW_HEIGHT, PANEL_WIDTH, 3),
        PANEL_COLOR,
        dtype=np.uint8
    )

    draw_text(
        panel,
        "NOT MAKEUP",
        25,
        50,
        font_scale=0.9,
        color=WHITE,
        thickness=2
    )

    draw_text(
        panel,
        "DATASET REVIEW",
        25,
        82,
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

    if len(displayed_filename) > 38:
        displayed_filename = displayed_filename[:35] + "..."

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
        195,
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
        f"Makeup klasorune tasinan: {moved_heavy}",
        25,
        360,
        font_scale=0.62,
        color=GREEN
    )

    draw_text(
        panel,
        f"Not Makeup kalan: {confirmed_notheavy}",
        25,
        400,
        font_scale=0.62,
        color=BLUE
    )

    draw_text(
        panel,
        f"Atlanan: {skipped}",
        25,
        440,
        font_scale=0.62,
        color=YELLOW
    )

    cv2.line(
        panel,
        (25, 475),
        (PANEL_WIDTH - 25, 475),
        (90, 90, 90),
        thickness=1
    )

    draw_text(
        panel,
        "KONTROLLER",
        25,
        515,
        font_scale=0.7,
        color=WHITE,
        thickness=2
    )

    draw_text(
        panel,
        "H  Makeup klasorune tasi",
        25,
        560,
        font_scale=0.58,
        color=GREEN
    )

    draw_text(
        panel,
        "L  Not Makeup olarak birak",
        25,
        600,
        font_scale=0.58,
        color=BLUE
    )

    draw_text(
    panel,
    "S  Skipped klasorune tasi",
    25,
    640,
    font_scale=0.58,
    color=YELLOW
)

    draw_text(
        panel,
        "Q  Kaydet ve cik",
        25,
        680,
        font_scale=0.58,
        color=RED
    )

    draw_text(
        panel,
        "Buyuk-kucuk harf fark etmez.",
        25,
        740,
        font_scale=0.48,
        color=GRAY
    )

    return panel


def create_window_view(
    image,
    filename,
    current_index,
    total,
    moved_heavy,
    confirmed_notheavy,
    skipped
):
    """Temiz görüntü alanını ve bilgi panelini birleştirir."""

    image_area = place_image_on_canvas(image)

    panel = create_information_panel(
        filename=filename,
        current_index=current_index,
        total=total,
        moved_heavy=moved_heavy,
        confirmed_notheavy=confirmed_notheavy,
        skipped=skipped
    )

    return np.hstack((image_area, panel))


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

    moved_heavy = 0
    confirmed_notheavy = 0
    skipped = 0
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
    print("NOT MAKEUP KONTROLU BASLADI")
    print("======================================")
    print(f"Kontrol edilecek görsel: {total}")
    print(f"Kaynak: {SOURCE_FOLDER}")
    print(f"Makeup hedefi: {MAKEUP_FOLDER}")
    print(f"Rapor: {CSV_FILE}")
    print("======================================\n")

    for index, filename in enumerate(images, start=1):

        source_path = os.path.join(
            SOURCE_FOLDER,
            filename
        )

        image = cv2.imread(source_path)

        if image is None:
            unreadable += 1

            save_review_result(
                filename=filename,
                decision="Unreadable",
                source_folder=SOURCE_FOLDER,
                destination_folder=""
            )

            print(f"Okunamayan görsel atlandı: {filename}")
            continue

        while True:
            window_view = create_window_view(
                image=image,
                filename=filename,
                current_index=index,
                total=total,
                moved_heavy=moved_heavy,
                confirmed_notheavy=confirmed_notheavy,
                skipped=skipped
            )

            cv2.imshow(
                WINDOW_NAME,
                window_view
            )

            key = cv2.waitKey(0) & 0xFF

            # Büyük harfi küçük harfe çevirir.
            if 65 <= key <= 90:
                key += 32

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
                    source_folder=SOURCE_FOLDER,
                    destination_folder=destination_path
                )

                moved_heavy += 1
                break

            elif key == ord("l"):
                save_review_result(
                    filename=filename,
                    decision="ConfirmedNotHeavy",
                    source_folder=SOURCE_FOLDER,
                    destination_folder=SOURCE_FOLDER
                )

                confirmed_notheavy += 1
                break

            elif key == ord("s"):
                destination_path = get_unique_destination_path(SKIPPED_FOLDER,filename)

                shutil.move(source_path,destination_path)

                save_review_result( filename=filename,decision="MovedToSkipped",source_folder=SOURCE_FOLDER,destination_folder=destination_path)

                skipped += 1
                break

            elif key == ord("q"):
                cv2.destroyAllWindows()

                print("\n======================================")
                print("KONTROL ERKEN SONLANDIRILDI")
                print("======================================")
                print(f"Heavy'e taşınan     : {moved_heavy}")
                print(f"Not Heavy bırakılan : {confirmed_notheavy}")
                print(f"Atlanan             : {skipped}")
                print(f"Okunamayan          : {unreadable}")
                print(f"Rapor                : {CSV_FILE}")
                return

            else:
                # Geçersiz tuşa basılırsa aynı görsel açık kalır.
                continue

    cv2.destroyAllWindows()

    print("\n======================================")
    print("KONTROL TAMAMLANDI")
    print("======================================")
    print(f"Heavy'e taşınan     : {moved_heavy}")
    print(f"Not Heavy bırakılan : {confirmed_notheavy}")
    print(f"Atlanan             : {skipped}")
    print(f"Okunamayan          : {unreadable}")
    print(f"Rapor                : {CSV_FILE}")


if __name__ == "__main__":
    main()
