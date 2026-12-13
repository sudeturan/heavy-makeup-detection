"""
Tarayıcı arayüzü için küçük yerel sunucu (yalnızca Python standart kütüphanesi).

Sunucu sadece bu bilgisayardan erişilebilir (127.0.0.1) ve yalnızca oturumdaki
görselleri gönderir. Arayüz static/index.html dosyasındadır; dosya işlemleri
session.py'dadır. Arayüzü değiştirmek için yalnızca index.html düzenlenir.
"""

from __future__ import annotations

import json
import mimetypes
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .session import SortSession

STATIC = Path(__file__).parent / "static"


def _image_size(path: Path):
    """Pillow varsa görsel boyutunu döndürür; yoksa None."""
    try:
        from PIL import Image

        with Image.open(path) as im:
            return im.size
    except Exception:
        return None


def _short(path: Path) -> str:
    """Yolu çalışılan klasöre göre kısaltır (arayüzde okunaklı görünsün)."""
    import os

    try:
        return os.path.relpath(path)
    except ValueError:  # Windows'ta farklı sürücü
        return str(path)


def state_json(session: SortSession) -> dict:
    cfg = session.cfg
    current = session.current
    return {
        "title": cfg.title,
        "source": _short(cfg.source),
        "output": _short(cfg.output),
        "mode": cfg.mode,
        "skipKey": cfg.skip_key,
        "classes": [
            {"name": c.name, "key": c.key, "color": "#%02x%02x%02x" % tuple(c.color),
             "description": c.description, "count": session.counts.get(c.name, 0)}
            for c in cfg.classes
        ],
        "skipped": session.counts.get("Skipped", 0),
        "done": session.done_count,
        "total": session.total_at_start,
        "finished": session.finished,
        "current": None if current is None else {
            "name": current.name,
            "folder": str(current.parent.relative_to(cfg.source)) if current.parent != cfg.source else "",
            "size": _image_size(current),
            "bytes": current.stat().st_size if current.exists() else 0,
        },
        "recent": [
            {"name": Path(d.filename).name, "label": d.label} for d in session.recent(8)
        ],
    }


def make_handler(session: SortSession):
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # terminali sessiz tut
            pass

        def _send(self, code, body: bytes, ctype="application/json; charset=utf-8"):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, data, code=200):
            self._send(code, json.dumps(data, ensure_ascii=False).encode("utf-8"))

        def _file(self, path):
            if path is None or not Path(path).is_file():
                return self._send(404, b"not found", "text/plain")
            ctype = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
            self._send(200, Path(path).read_bytes(), ctype)

        def do_GET(self):
            route = self.path.split("?")[0]
            with lock:
                if route in ("/", "/index.html"):
                    return self._file(STATIC / "index.html")
                if route == "/api/state":
                    return self._json(state_json(session))
                if route == "/api/image/current":
                    return self._file(session.current)
                if route == "/api/image/next":
                    nxt = session.index + 1
                    return self._file(session.queue[nxt] if nxt < len(session.queue) else None)
                if route.startswith("/api/image/recent/"):
                    i = int(route.rsplit("/", 1)[1])
                    items = session.recent(8)
                    if 0 <= i < len(items):
                        d = items[i]
                        return self._file(d.dest_path if d.dest_path and d.dest_path.exists() else d.source_path)
            self._send(404, b"not found", "text/plain")

        def do_POST(self):
            length = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(length) or b"{}")
            with lock:
                if self.path == "/api/decide":
                    d = session.decide(str(body.get("key", "")).lower())
                    return self._json({"ok": d is not None,
                                       "label": d.label if d else None, "state": state_json(session)})
                if self.path == "/api/undo":
                    d = session.undo()
                    return self._json({"ok": d is not None,
                                       "label": d.label if d else None,
                                       "name": Path(d.filename).name if d else None,
                                       "state": state_json(session)})
            self._send(404, b"not found", "text/plain")

    return Handler


def serve(session: SortSession, port: int = 8765, open_browser: bool = True):
    server = None
    for candidate in range(port, port + 20):  # port doluysa sıradakini dene
        try:
            server = ThreadingHTTPServer(("127.0.0.1", candidate), make_handler(session))
            break
        except OSError:
            continue
    if server is None:
        raise SystemExit(f"{port}-{port + 19} arasında boş port bulunamadı.")
    url = f"http://127.0.0.1:{server.server_port}/"
    print(f"Arayüz açık: {url}   (kapatmak için bu pencerede Ctrl+C)")
    if open_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return server
