"""Opt-in, loopback-only bridge for one coder's Tailscale Serve session."""
import argparse
import http.client
import json
import re
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

LOCAL = "127.0.0.1"
LIMIT = 256 * 1024


def identity(status, scheme):
    """Trust the local client's current owner, never a name from the browser."""
    node = status["Self"]
    if status["BackendState"] != "Running" or node.get("Tags"):
        raise ValueError("Sign in on an untagged Tailscale device first.")
    login = status["User"][str(node["UserID"])]["LoginName"]
    host = node["DNSName"].rstrip(".").lower()
    if not login or not login.isascii() or not re.fullmatch(r"[a-z0-9.-]+", host):
        raise ValueError("A Tailscale login and DNS name are required.")
    return login, scheme + "://" + host


class Bridge(BaseHTTPRequestHandler):
    def log_message(self, *args):
        # Neither study paths nor identity headers belong in access logs.
        pass

    def do_GET(self):
        self.forward(False)

    def do_POST(self):
        self.forward(True)

    def forward(self, writing):
        login, origin = self.server.owner
        # Serve removes client-supplied identity headers before setting its own.
        if self.headers.get_all("Tailscale-User-Login") != [login]:
            return self.send_error(403, "Use the same personal Tailscale login on both devices.")
        if self.headers.get_all("Host") != [urlsplit(origin).netloc]:
            return self.send_error(403, "Use the exact URL printed by the bridge.")
        origins = self.headers.get_all("Origin", [])
        if (writing or origins) and origins != [origin]:
            return self.send_error(403, "Unexpected origin")
        if self.headers.get("Sec-Fetch-Site", "none") not in ("none", "same-origin"):
            if writing or self.path not in ("/", "/dashboard"):
                return self.send_error(403)
        path = self.path
        if writing:
            if path != "/api/save" or self.headers.get_content_type() != "application/json":
                return self.send_error(400)
            if not self.headers.get("X-Review-Token"):
                return self.send_error(403)
        elif path not in ("/", "/dashboard", "/api/bootstrap") and not re.fullmatch(
                r"/api/source\?id=[a-zA-Z0-9_-]{1,160}", path):
            return self.send_error(404)

        port = self.server.backend
        headers = {"Origin": f"http://{LOCAL}:{port}", "Accept-Encoding": "identity"}
        body = None
        if writing:
            lengths = self.headers.get_all("Content-Length", [])
            if (self.headers.get("Transfer-Encoding") or len(lengths) != 1
                    or not re.fullmatch(r"[0-9]{1,6}", lengths[0])
                    or not 0 < int(lengths[0]) <= LIMIT):
                return self.send_error(413)
            body = self.rfile.read(int(lengths[0]))
            if len(body) != int(lengths[0]):
                return self.send_error(400)
            headers["Content-Type"] = "application/json"
            headers["X-Review-Token"] = self.headers["X-Review-Token"]

        conn = http.client.HTTPConnection(LOCAL, port, timeout=45)
        try:
            conn.request(self.command, "/dashboard" if path == "/" else path, body, headers)
            reply = conn.getresponse()
            data = reply.read()
            mime = reply.getheader("Content-Type", "").split(";")[0].lower()
            expected = "text/html" if path in ("/", "/dashboard") else "application/json"
            if mime != expected or 300 <= reply.status < 400:
                return self.send_error(502, "Check the local app's routes and response types.")
        except (OSError, http.client.HTTPException):
            return self.send_error(503, "Check the desktop app. Reload to verify the last save.")
        finally:
            conn.close()
        self.send_response(reply.status)
        self.send_header("Cache-Control", "private, no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "frame-ancestors 'none'; base-uri 'none'; "
                         "default-src 'self'; style-src 'self' 'unsafe-inline'; "
                         "script-src 'self' 'unsafe-inline'; form-action 'self'")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Type", expected + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app-port", type=int, required=True)
    parser.add_argument("--port", type=int, default=9174)
    parser.add_argument("--tailscale", default="tailscale", help="Path to the Tailscale CLI")
    parser.add_argument("--socket", help="Optional path to a custom tailscaled socket")
    parser.add_argument("--http", action="store_true", help="Use private Serve HTTP instead of HTTPS")
    args = parser.parse_args()
    if args.port == args.app_port or not all(1024 <= v <= 65535 for v in [args.port, args.app_port]):
        parser.error("Choose two different ports between 1024 and 65535.")
    cmd = [args.tailscale] + (["--socket=" + args.socket] if args.socket else [])
    scheme = "http" if args.http else "https"
    try:
        status = json.loads(subprocess.check_output(cmd + ["status", "--json"], timeout=10))
        owner = identity(status, scheme)
    except (KeyError, TypeError, ValueError, OSError, subprocess.SubprocessError) as exc:
        parser.error(f"Check Tailscale login, CLI and MagicDNS. {exc}")
    with ThreadingHTTPServer((LOCAL, args.port), Bridge) as server:
        server.owner, server.backend = owner, args.app_port
        print(f"Local bridge on {LOCAL}:{args.port}. Start Tailscale Serve separately.")
        print("After Serve starts, open " + owner[1] + "/dashboard", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
