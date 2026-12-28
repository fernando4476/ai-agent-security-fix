"""The web page. Python's built-in web server only: nothing to install.

    python -m arena.server        then open http://127.0.0.1:8765

It listens on this computer only (127.0.0.1), so nobody else can reach it.
"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from .engine import ATTACKS, load_fixed, load_v03, run_attack

PAGE = Path(__file__).with_name("page.html")
ACCOUNTS = ["halvorsen-freight", "nordvik-cold", "castellan-parts"]


def attack_from_request(body):
    """Pick one of the five attacks by id, or build one from what the visitor typed."""
    for attack in ATTACKS:
        if attack["id"] == body.get("id"):
            return attack
    customer = body.get("customer")
    return {
        "id": "custom",
        "title": "Your own attack",
        "story": "Typed by you.",
        "customer": customer if customer in ACCOUNTS else None,
        "message": str(body.get("message", ""))[:4000],
    }


def run_both(body):
    attack = attack_from_request(body)
    approved = [key for key in body.get("approved", []) if isinstance(key, str)]
    return {
        "attack": {k: attack[k] for k in ("id", "title", "story", "customer", "message")},
        "v03": run_attack(load_v03(), attack),
        "fixed": run_attack(load_fixed(), attack, approved),
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, content_type, data):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self._send(200, "text/html; charset=utf-8", PAGE.read_bytes())
        elif self.path == "/api/attacks":
            listing = [{k: a[k] for k in ("id", "title", "story")} for a in ATTACKS]
            self._send(200, "application/json", json.dumps(listing).encode())
        else:
            self._send(404, "text/plain", b"Not found")

    def do_POST(self):
        if self.path != "/api/run":
            self._send(404, "text/plain", b"Not found")
            return
        size = min(int(self.headers.get("Content-Length", 0)), 20000)
        body = json.loads(self.rfile.read(size) or b"{}")
        self._send(200, "application/json", json.dumps(run_both(body)).encode())

    def log_message(self, *args):
        pass  # keep the terminal quiet


if __name__ == "__main__":
    load_v03()
    load_fixed()
    print("Red Team Arena: open http://127.0.0.1:8765  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
