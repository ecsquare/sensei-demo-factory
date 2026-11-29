"""Minimal URL shortener: POST a URL, GET the code to be redirected."""
import json
import os
import secrets
from http.server import BaseHTTPRequestHandler, HTTPServer

DB = os.environ.get("SHORTENER_DB", "links.json")
LINKS = json.load(open(DB)) if os.path.exists(DB) else {}


def save():
    tmp = DB + ".tmp"
    with open(tmp, "w") as f:
        json.dump(LINKS, f)
    os.replace(tmp, DB)  # atomic swap so a crash never leaves half a file


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        url = self.rfile.read(int(self.headers["Content-Length"])).decode().strip()
        code = secrets.token_urlsafe(4)
        LINKS[code] = url
        save()
        self.send_response(201)
        self.end_headers()
        self.wfile.write(code.encode())

    def do_GET(self):
        url = LINKS.get(self.path.lstrip("/"))
        if not url:
            self.send_error(404)
            return
        self.send_response(302)
        self.send_header("Location", url)
        self.end_headers()


if __name__ == "__main__":
    HTTPServer(("", 8000), Handler).serve_forever()
