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


def purge_expired():
    """Drop expired links so links.json stops growing forever."""
    now = time.time()
    for code in [c for c, l in LINKS.items() if isinstance(l, dict) and l["expires"] and l["expires"] < now]:
        del LINKS[code]
    save()


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        url = self.rfile.read(int(self.headers["Content-Length"])).decode().strip()
        if urlparse(url).scheme not in ("http", "https") or len(url) > 2048:
            self.send_error(400, "only http(s) URLs up to 2048 chars")
            return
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
        if isinstance(link, str):  # entries saved before expiry existed
            link = {"url": link, "expires": None}
        if not link or (link["expires"] and link["expires"] < time.time()):
            self.send_error(404)
            return
        url = link["url"]
        self.send_response(302)
        self.send_header("Location", url)
        self.end_headers()


if __name__ == "__main__":
    purge_expired()
    HTTPServer(("", 8000), Handler).serve_forever()
