import json, mimetypes, os, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from . import storage
from .browser import open_site
from .config import DATA_DIR, DATA_FILE, HOSTS, PORT, STATIC, URL
from .titles import page_title

TYPES = {".js": "text/javascript", ".css": "text/css", ".html": "text/html"}

class Handler(BaseHTTPRequestHandler):
    def reply(self, body=b"", kind="application/json", code=200):
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get("Host") not in HOSTS:
            return self.reply(code=403)
        path = self.path.split("?")[0]
        if path == "/api/items":
            return self.reply(json.dumps(storage.load()).encode())
        if path == "/api/info":
            return self.reply(json.dumps({"data": str(DATA_FILE)}).encode())
        file = (STATIC / (path.lstrip("/") or "index.html")).resolve()
        if STATIC not in file.parents or not file.is_file():
            return self.reply(code=404)
        kind = TYPES.get(file.suffix) or mimetypes.guess_type(file.name)[0] or "application/octet-stream"
        self.reply(file.read_bytes(), kind)

    def do_POST(self):
        # The custom header stops other websites from writing to your data.
        if self.headers.get("Host") not in HOSTS or self.headers.get("X-Keep") != "1":
            return self.reply(code=403)
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/api/quit":
            self.reply(b"true")
            return threading.Thread(target=self.server.shutdown).start()
        if self.path == "/api/title":
            return self.reply(json.dumps(page_title(body["url"])).encode())
        if self.path == "/api/put":
            storage.upsert(body)
        elif self.path == "/api/delete":
            storage.delete(body["id"])
        else:
            return self.reply(code=404)
        self.reply(b"true")

    def log_message(self, *args):
        pass

def main():
    if sys.stdout is None:  # started with pythonw: no window, so log to a file
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        sys.stdout = sys.stderr = open(DATA_DIR / "error.log", "a", encoding="utf-8", buffering=1)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        print("Port is busy. Keep may already be running.")
        return open_site(URL)
    storage.backup()
    print(f"Keep is running at {URL}. Use About > Quit to stop it.")
    threading.Timer(0.5, open_site, [URL]).start()
    server.serve_forever()
