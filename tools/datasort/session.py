"""
Ayırma oturumunun arayüzden bağımsız çekirdeği.

Dosya işlemleri, CSV kaydı, kaldığı yerden devam ve geri alma burada.
Tarayıcı arayüzü (server.py + static/index.html) yalnızca bu sınıfın metotlarını çağırır; böylece başka bir
arayüz (ör. web) yazmak istediğinde bu dosyaya dokunman gerekmez.
"""

from __future__ import annotations

import csv
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from .config import Config

LOG_FIELDS = ["time", "action", "filename", "label", "source_path", "dest_path"]


@dataclass
class Decision:
    filename: str
    label: str  # sınıf adı veya "Skipped"
    source_path: Path
    dest_path: Path  # skip için None


class SortSession:
    def __init__(self, config: Config):
        self.cfg = config
        self.cfg.output.mkdir(parents=True, exist_ok=True)
        for spec in self.cfg.classes:
            (self.cfg.output / spec.name).mkdir(parents=True, exist_ok=True)

        self.history: list[Decision] = []  # geri alma yığını (bu oturum + eski kayıtlar)
        self.counts = {spec.name: 0 for spec in self.cfg.classes}
        self.counts["Skipped"] = 0

        done = self._replay_log()
        self.queue = [p for p in self._scan_source() if self._key(p) not in done]
        self.total_at_start = len(self.queue) + len(done)
        self.index = 0

    # ------------------------------------------------------------------ tarama

    def _scan_source(self) -> list[Path]:
        pattern = "**/*" if self.cfg.recursive else "*"
        files = [
            p for p in self.cfg.source.glob(pattern)
            if p.is_file() and p.suffix.lower() in self.cfg.extensions
        ]
        return sorted(files, key=lambda p: str(p).lower())

    def _key(self, path: Path) -> str:
        # Aynı isimli dosyalar farklı alt klasörlerde olabilir: kaynağa göre göreli yol
        try:
            return str(path.relative_to(self.cfg.source)).replace("\\", "/")
        except ValueError:
            return path.name

    # ------------------------------------------------------------------ kayıt

    def _replay_log(self) -> set:
        """Önceki oturumların kaydını okuyup işlenmiş dosyaları ve sayaçları kurar."""

        done = {}
        if not self.cfg.log_file.exists():
            return set()

        with open(self.cfg.log_file, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                key = row["filename"]
                if row["action"] == "decision":
                    done[key] = Decision(
                        filename=key,
                        label=row["label"],
                        source_path=Path(row["source_path"]),
                        dest_path=Path(row["dest_path"]) if row["dest_path"] else None,
                    )
                elif row["action"] == "undo":
                    done.pop(key, None)

        for decision in done.values():
            self.counts[decision.label] = self.counts.get(decision.label, 0) + 1
            self.history.append(decision)
        return set(done)

    def _write_log(self, action: str, d: Decision):
        new_file = not self.cfg.log_file.exists()
        self.cfg.log_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.cfg.log_file, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)
            if new_file:
                writer.writeheader()
            writer.writerow({
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "action": action,
                "filename": d.filename,
                "label": d.label,
                "source_path": str(d.source_path),
                "dest_path": str(d.dest_path) if d.dest_path else "",
            })

    # ------------------------------------------------------------------ durum

    @property
    def current(self):
        return self.queue[self.index] if self.index < len(self.queue) else None

    @property
    def done_count(self) -> int:
        return sum(self.counts.values())

    @property
    def finished(self) -> bool:
        return self.current is None

    def recent(self, n: int = 6) -> list[Decision]:
        return self.history[-n:][::-1]

    # ------------------------------------------------------------------ işlemler

    @staticmethod
    def _unique_path(folder: Path, name: str) -> Path:
        target = folder / name
        stem, suffix = target.stem, target.suffix
        i = 1
        while target.exists():
            target = folder / f"{stem}_{i}{suffix}"
            i += 1
        return target

    def decide(self, key: str):
        """Basılan tuşa göre geçerli görseli sınıfına gönderir. Geçersiz tuşta None döner."""

        path = self.current
        if path is None:
            return None

        if key == self.cfg.skip_key:
            decision = Decision(self._key(path), "Skipped", path, None)
        else:
            spec = self.cfg.class_by_key(key)
            if spec is None:
                return None
            dest = self._unique_path(self.cfg.output / spec.name, path.name)
            if self.cfg.mode == "move":
                shutil.move(str(path), str(dest))
            else:
                shutil.copy2(path, dest)
            decision = Decision(self._key(path), spec.name, path, dest)

        self._write_log("decision", decision)
        self.history.append(decision)
        self.counts[decision.label] = self.counts.get(decision.label, 0) + 1
        self.index += 1
        return decision

    def undo(self):
        """Son kararı geri alır: dosyayı eski yerine döndürür ve görseli tekrar gösterir."""

        if not self.history:
            return None
        decision = self.history.pop()

        if decision.dest_path is not None and decision.dest_path.exists():
            if self.cfg.mode == "move":
                decision.source_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(decision.dest_path), str(decision.source_path))
            else:
                decision.dest_path.unlink()  # yalnızca aracın yaptığı kopya silinir

        self._write_log("undo", decision)
        self.counts[decision.label] = max(0, self.counts.get(decision.label, 0) - 1)

        # Görsel kuyruğa geri girer ve hemen tekrar gösterilir
        if decision.source_path in self.queue:
            pos = self.queue.index(decision.source_path)
            self.queue.pop(pos)
            if pos < self.index:
                self.index -= 1
        self.queue.insert(self.index, decision.source_path)
        return decision
