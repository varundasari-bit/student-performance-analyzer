"""Local web server for the frontend and JSON API."""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from api import service
from database import db

HOST, PORT = "127.0.0.1", 8000
STATIC = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
}


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length > 1_000_000:
            raise service.APIError("Request is too large.")
        return json.loads(self.rfile.read(length) or b"{}")

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/state":
            self.send_json(200, service.get_state())
            return
        if path in STATIC:
            filename, content_type = STATIC[path]
            try:
                body = (ROOT / "frontend" / filename).read_bytes()
            except OSError:
                self.send_error(404, "Frontend file not found")
                return
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_error(404)

    def do_POST(self):
        path = urlsplit(self.path).path
        try:
            payload = self.read_json()
            if path == "/api/profile":
                result = service.create_profile(payload)
                self.send_json(201, result)
                return
            if path == "/api/profile/assessments":
                self.send_json(201, service.add_assessment(payload))
                return
            if path == "/api/settings":
                self.send_json(200, {"settings": service.update_settings(payload)})
                return
            self.send_error(404)
        except (service.APIError, json.JSONDecodeError) as error:
            self.send_json(400, {"error": str(error)})

    def do_PUT(self):
        try:
            path = urlsplit(self.path).path
            payload = self.read_json()
            if path == "/api/settings":
                self.send_json(200, {"settings": service.update_settings(payload)})
                return
            if path == "/api/profile":
                self.send_json(200, {"profile": service.update_profile(payload)})
                return
            self.send_error(404)
        except (service.APIError, json.JSONDecodeError) as error:
            self.send_json(400, {"error": str(error)})

    def log_message(self, fmt, *args):
        print("[http] " + fmt % args)


if __name__ == "__main__":
    db.initialize()
    print(f"Student Tracker running at http://{HOST}:{PORT} (Ctrl+C to stop)")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
