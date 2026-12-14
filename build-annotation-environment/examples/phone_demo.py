"""Connectivity example for the four fictional notices. No study uploads or owner data."""
import json
import os
import secrets
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOTICES = json.loads((HERE / "study.json").read_text(encoding="utf8"))["units"]
assert list(NOTICES) == ["U1", "U2", "U3", "U4"]
PAGE = (HERE / "phone_demo.html").read_bytes()


class Demo(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, status, data):
        raw = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", ("text/html" if isinstance(data, bytes) else "application/json") + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def allowed(self):
        host = f"127.0.0.1:{self.server.server_port}"
        return self.headers.get("Host") == host and self.headers.get("Origin", "http://" + host) == "http://" + host

    def do_GET(self):
        if not self.allowed():
            return self.send(403, {})
        if self.path in ("/", "/dashboard"):
            return self.send(200, PAGE)
        if self.path != "/api/bootstrap":
            return self.send(404, {})
        with sqlite3.connect(self.server.db) as db:
            events = db.execute("SELECT unit, answer, revision FROM events ORDER BY revision").fetchall()
        self.send(200, dict(notices=NOTICES, token=self.server.token,
                            saved={u: dict(answer=a, revision=r) for u, a, r in events}))

    def do_POST(self):
        if self.path != "/api/save":
            return self.send(404, {})
        if not self.allowed() or self.headers.get("X-Review-Token") != self.server.token:
            return self.send(403, {})
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size < 2048:
                raise ValueError
            data = json.loads(self.rfile.read(size))
            unit, answer, revision = data["unit"], data["answer"], data["revision"]
            if unit not in NOTICES or answer not in ("yes", "no") or type(revision) != int:
                raise ValueError
        except (ValueError, TypeError, KeyError):
            return self.send(400, {})
        with sqlite3.connect(self.server.db) as db:
            db.execute("BEGIN IMMEDIATE")
            current = db.execute("SELECT coalesce(max(revision),0) FROM events WHERE unit=?", (unit,)).fetchone()[0]
            if current != revision:
                return self.send(409, {})
            db.execute("INSERT INTO events(unit,answer,revision) VALUES(?,?,?)", (unit, answer, current + 1))
        self.send(200, dict(answer=answer, revision=current + 1))


def build(port, db_path):
    with sqlite3.connect(db_path) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS events (
            unit TEXT, answer TEXT, revision INTEGER, saved TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY(unit,revision))""")
    server = ThreadingHTTPServer(("127.0.0.1", port), Demo)
    server.db = db_path
    server.token = secrets.token_urlsafe(32)
    return server


if __name__ == "__main__":
    os.umask(0o077)
    with build(9173, Path("phone-demo.sqlite")) as server:
        print("Open http://127.0.0.1:9173/dashboard on this computer. Ctrl+C stops the example.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
