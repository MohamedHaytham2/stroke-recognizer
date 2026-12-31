"""Stroke: draw one line, the recognizer names it.

Standard library server. The recognizer is in recognizer.py, the templates in
templates.py, the measurement in bench.py.
"""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import recognizer as R
import templates as T

ROOT = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(ROOT, "static")
FONTS = os.path.join(ROOT, "fonts")
if not os.path.isdir(FONTS):
    FONTS = ROOT
PORT = int(os.environ.get("PORT", "8100"))

TEMPLATES = [{"name": g["name"], "points": g["points"]} for g in T.all_gestures()]
for t in TEMPLATES:
    t["normalized"] = R.normalize(t["points"])


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj).encode(), "application/json")

    def _file(self, path):
        if not os.path.isfile(path):
            return self._json({"error": "not found"}, 404)
        with open(path, "rb") as fh:
            body = fh.read()
        ctype = ("text/html; charset=utf-8" if path.endswith(".html") else
                 "text/css" if path.endswith(".css") else
                 "application/javascript" if path.endswith(".js") else
                 "font/ttf" if path.endswith(".ttf") else "application/octet-stream")
        self._send(200, body, ctype)

    def do_GET(self):
        p = urlparse(self.path)
        if p.path in ("/", "/index.html"):
            return self._file(os.path.join(STATIC, "index.html"))
        if p.path.startswith("/static/"):
            return self._file(os.path.join(STATIC, os.path.basename(p.path)))
        if p.path.startswith("/fonts/"):
            return self._file(os.path.join(FONTS, os.path.basename(p.path)))
        if p.path == "/api/templates":
            return self._json({"templates": [{"name": t["name"], "points": t["points"]} for t in TEMPLATES]})
        if p.path == "/api/results":
            path = os.path.join(ROOT, "results.json")
            if os.path.exists(path):
                with open(path) as fh:
                    return self._json(json.load(fh))
            return self._json({})
        return self._json({"error": "not found"}, 404)

    def do_POST(self):
        p = urlparse(self.path)
        if p.path != "/api/recognize":
            return self._json({"error": "not found"}, 404)
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length) or b"{}")
        points = [(float(x), float(y)) for x, y in (body.get("points") or [])]
        if len(points) < 3:
            return self._json({"error": "a stroke needs at least three points"}, 400)
        result = R.recognize(points, TEMPLATES, top=3)
        return self._json({
            "points": len(points),
            "results": result,
            "best": result[0] if result else None,
        })


if __name__ == "__main__":
    print("Stroke on http://127.0.0.1:%d" % PORT)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
