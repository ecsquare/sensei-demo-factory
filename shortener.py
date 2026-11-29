"""Minimal URL shortener: POST a URL, GET the code to be redirected."""
import secrets
from http.server import BaseHTTPRequestHandler, HTTPServer

LINKS = {}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        url = self.rfile.read(int(self.headers["Content-Length"])).decode().strip()
        code = secrets.token_urlsafe(4)
        LINKS[code] = url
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
