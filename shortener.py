"""Minimal URL shortener: POST a URL, GET the code to be redirected."""
import json
import os
import secrets
import time
from urllib.parse import parse_qs, urlparse
from http.server import BaseHTTPRequestHandler, HTTPServer

DB = os.environ.get("SHORTENER_DB", "links.json")
MAX_TTL = 30 * 24 * 3600  # hard cap: 30 days
LINKS = json.load(open(DB)) if os.path.exists(DB) else {}


def save():
    tmp = DB + ".tmp"
    with open(tmp, "w") as f:
        json.dump(LINKS, f)
    os.replace(tmp, DB)  # atomic swap so a crash never leaves half a file


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        url = self.rfile.read(int(self.headers["Content-Length"])).decode().strip()
        ttl = parse_qs(urlparse(self.path).query).get("ttl", [None])[0]
        expires = time.time() + min(int(ttl), MAX_TTL) if ttl else None
        code = secrets.token_urlsafe(4)
        LINKS[code] = {"url": url, "expires": expires}
        save()
        self.send_response(201)
        self.end_headers()
        self.wfile.write(code.encode())

    def do_GET(self):
        link = LINKS.get(self.path.lstrip("/"))
        if not link or (link["expires"] and link["expires"] < time.time()):
            self.send_error(404)
            return
        url = link["url"]
        self.send_response(302)
        self.send_header("Location", url)
        self.end_headers()


if __name__ == "__main__":
    HTTPServer(("", 8000), Handler).serve_forever()
