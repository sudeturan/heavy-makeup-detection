"""
datasort: klasördeki görselleri klavyeyle sınıflara ayıran araç.

Kullanım (tools klasöründe):

    python -m datasort --config configs/heavy_makeup.yaml
    python -m datasort --config configs/heavy_makeup.yaml --source ../data/raw/LADN/no_makeup
    python -m datasort --source yeni_fotolar --output ayrilmis --classes "Kedi:k,Kopek:d"

Komut çalışınca tarayıcıda arayüz açılır. Kapatmak için terminalde Ctrl+C.
"""

import argparse
import sys

from .config import build_config, load_config
from .server import serve
from .session import SortSession


def parse_classes(text: str) -> list:
    classes = []
    for part in text.split(","):
        name, _, key = part.strip().rpartition(":")
        if not name or not key:
            raise SystemExit(f"Sınıf biçimi 'Ad:tuş' olmalı, gelen: '{part}'")
        classes.append({"name": name, "key": key})
    return classes


def main(argv=None):
    ap = argparse.ArgumentParser(prog="datasort", description="Klavyeyle görsel ayırma aracı")
    ap.add_argument("--config", help="YAML veya JSON ayar dosyası")
    ap.add_argument("--source", help="Ayrılacak görsellerin klasörü")
    ap.add_argument("--output", help="Sınıf klasörlerinin oluşturulacağı klasör")
    ap.add_argument("--classes", help="Ayar dosyası yoksa: 'Ad:tuş,Ad:tuş'")
    ap.add_argument("--mode", choices=["copy", "move"])
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true", help="Tarayıcıyı otomatik açma")
    args = ap.parse_args(argv)

    overrides = {k: v for k, v in
                 {"source": args.source, "output": args.output, "mode": args.mode}.items()
                 if v is not None}
    try:
        if args.config:
            cfg = load_config(args.config, overrides)
        else:
            if not (args.source and args.output and args.classes):
                ap.error("--config ya da --source, --output ve --classes birlikte verilmeli.")
            cfg = build_config({**overrides, "classes": parse_classes(args.classes)})
    except ValueError as err:
        sys.exit(f"Ayar hatası: {err}")

    if not cfg.source.is_dir():
        sys.exit(f"Kaynak klasör bulunamadı: {cfg.source}")

    session = SortSession(cfg)
    print(f"{cfg.title}: {len(session.queue)} görsel ayrılacak "
          f"({session.done_count} tanesi önceki oturumlarda ayrılmış).")
    serve(session, port=args.port, open_browser=not args.no_browser)
    print("Oturum kaydedildi:", session.counts)


if __name__ == "__main__":
    main()
