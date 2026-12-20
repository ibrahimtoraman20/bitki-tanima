"""Yerel arayüz. Fotoğraf ve analiz sonuçları diske kaydedilmez."""
import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from yaprak import analiz
from tahmin import tahmin
from io import BytesIO

MODEL = Path(__file__).parent / "model" / "bitki.pt"


def incele(rgb, w, h, ornek=False):
    if len(rgb) != 3*w*h:
        raise ValueError("Eksik görüntü.")
    try:
        sonuc = analiz(rgb, w, h)
    except ValueError as hata:
        sonuc = {"sekil_hatasi": str(hata)}
    if ornek:
        sonuc["bilgi"] = "Yapay örnek yalnızca şekil ölçümlerini gösterir."
    elif not MODEL.exists():
        sonuc["bilgi"] = "Tür tahmini için model/bitki.pt gerekli."
    else:
        try:
            from PIL import Image
            foto = BytesIO()
            Image.frombytes("RGB", (w,h), rgb).save(foto, format="PNG")
            foto.seek(0)
            sonuc["tahmin"] = tahmin(foto, MODEL)
        except ImportError:
            sonuc["bilgi"] = "Tür tahmini için requirements.txt paketlerini kurun."
        except (OSError, RuntimeError, KeyError, ValueError):
            sonuc["bilgi"] = "Model açılamadı. Dosyayı ve PyTorch kurulumunu kontrol edin."
    return sonuc


class Uygulama(BaseHTTPRequestHandler):
    timeout = 15

    def gonder(self, veri, tur, kod=200):
        self.send_response(kod)
        self.send_header("Content-Type", tur)
        self.send_header("Content-Length", str(len(veri)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(veri)

    def do_GET(self):
        if self.path != "/":
            return self.send_error(404)
        self.gonder(Path(__file__).with_name("index.html").read_bytes(), "text/html; charset=utf-8")

    def do_POST(self):
        if self.path != "/analiz" or self.headers.get("Content-Type") != "application/octet-stream":
            return self.send_error(400)
        try:
            w, h = int(self.headers["Width-Px"]), int(self.headers["Height-Px"])
            if not (1 <= w <= 480 and 1 <= h <= 480 and int(self.headers["Content-Length"]) == 3*w*h):
                raise ValueError("Geçersiz görüntü boyutu.")
            sonuc = incele(self.rfile.read(3*w*h), w, h, self.headers.get("Ornek") == "1")
        except (TypeError, ValueError) as hata:
            return self.gonder(json.dumps({"hata": str(hata)}).encode(), "application/json", 400)
        self.gonder(json.dumps(sonuc).encode(), "application/json")


if __name__ == "__main__":
    # Tarayıcının boşta tuttuğu bağlantılar diğer istekleri engellemesin.
    with ThreadingHTTPServer(("127.0.0.1", 0), Uygulama) as sunucu:
        adres = f"http://127.0.0.1:{sunucu.server_port}/"
        print(f"Bitki Tanıma - {adres} - Durdurmak için Ctrl+C", flush=True)
        Thread(target=webbrowser.open, args=(adres,), daemon=True).start()
        try:
            sunucu.serve_forever()
        except KeyboardInterrupt:
            pass
