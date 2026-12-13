"""
Ayar dosyasını (YAML veya JSON) okur ve doğrular.

Yeni bir veri seti için kod değiştirmeye gerek yoktur: yalnızca yeni bir
ayar dosyası yazılır (bkz. configs/ klasörü).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

# Sınıflara renk verilmezse sırayla bu renkler kullanılır (RGB).
DEFAULT_COLORS = [
    (230, 120, 80),
    (80, 170, 230),
    (120, 200, 120),
    (200, 140, 220),
    (230, 190, 80),
    (110, 210, 200),
    (230, 110, 150),
    (170, 170, 170),
]

# Sınıf tuşu olarak kullanılamayan, araca ayrılmış tuşlar.
RESERVED_KEYS = {"z"}


@dataclass
class ClassSpec:
    """Bir hedef klasörü (sınıfı) tanımlar."""

    name: str
    key: str
    color: tuple = (200, 200, 200)
    description: str = ""


@dataclass
class Config:
    """Bir ayırma oturumunun tüm ayarları."""

    title: str
    source: Path
    output: Path
    classes: list
    mode: str = "copy"  # "copy" kaynağı korur, "move" taşır
    recursive: bool = False
    extensions: tuple = (".jpg", ".jpeg", ".png", ".webp", ".bmp")
    log_file: Path = None
    skip_key: str = "s"  # Karar verilemeyen görsel: hiçbir yere taşınmaz, logda kalır
    window: tuple = (1360, 820)
    extra: dict = field(default_factory=dict)

    def class_by_key(self, key: str):
        for spec in self.classes:
            if spec.key == key:
                return spec
        return None


def _read_file(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in (".yaml", ".yml"):
        import yaml  # İsteğe bağlı bağımlılık: yalnızca YAML ayar dosyası için

        return yaml.safe_load(text) or {}
    return json.loads(text)


def load_config(path, overrides: dict = None) -> Config:
    """Ayar dosyasını okur; göreli yollar ayar dosyasının klasörüne göre çözülür."""

    path = Path(path).resolve()
    raw = _read_file(path)
    raw.update({k: v for k, v in (overrides or {}).items() if v is not None})
    return build_config(raw, base_dir=path.parent)


def build_config(raw: dict, base_dir: Path = Path(".")) -> Config:
    """Sözlükten Config üretir ve hataları anlaşılır mesajlarla bildirir."""

    def resolve(p):
        p = Path(p).expanduser()
        return p if p.is_absolute() else (base_dir / p).resolve()

    for required in ("source", "output", "classes"):
        if required not in raw:
            raise ValueError(f"Ayar dosyasında '{required}' alanı eksik.")

    skip_key = str(raw.get("skip_key", "s")).lower()

    classes = []
    used_keys = {skip_key}
    for i, item in enumerate(raw["classes"]):
        key = str(item["key"]).lower()
        if len(key) != 1 or not key.isascii() or not key.isalnum():
            raise ValueError(f"'{item['name']}' sınıfının tuşu tek bir İngilizce harf ya da rakam olmalı.")
        if key in RESERVED_KEYS:
            raise ValueError(f"'{key}' tuşu araca ayrılmış (z: geri al).")
        if key in used_keys:
            raise ValueError(f"'{key}' tuşu birden fazla yerde kullanılmış.")
        used_keys.add(key)
        color = tuple(item.get("color", DEFAULT_COLORS[i % len(DEFAULT_COLORS)]))
        classes.append(
            ClassSpec(
                name=str(item["name"]),
                key=key,
                color=color,
                description=str(item.get("description", "")),
            )
        )

    if not classes:
        raise ValueError("En az bir sınıf tanımlanmalı.")

    mode = str(raw.get("mode", "copy")).lower()
    if mode not in ("copy", "move"):
        raise ValueError("mode yalnızca 'copy' veya 'move' olabilir.")

    output = resolve(raw["output"])
    log_file = resolve(raw["log_file"]) if raw.get("log_file") else output / "sort_log.csv"

    known = {
        "title", "source", "output", "classes", "mode", "recursive",
        "extensions", "log_file", "skip_key", "window",
    }

    return Config(
        title=str(raw.get("title", "Veri Ayırma Aracı")),
        source=resolve(raw["source"]),
        output=output,
        classes=classes,
        mode=mode,
        recursive=bool(raw.get("recursive", False)),
        extensions=tuple(e.lower() for e in raw.get("extensions", Config.extensions)),
        log_file=log_file,
        skip_key=skip_key,
        window=tuple(raw.get("window", (1360, 820))),
        extra={k: v for k, v in raw.items() if k not in known},
    )
