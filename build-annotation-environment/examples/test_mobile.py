"""Loopback integration checks. No login, account, network service or real study needed."""
import http.client
import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest

import phone_demo
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import mobile


class PhoneChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.app = phone_demo.build(0, Path(cls.tmp.name) / "demo.sqlite")
        cls.proxy = mobile.ThreadingHTTPServer((mobile.LOCAL, 0), mobile.Bridge)
        cls.proxy.owner = ("coder", "https://demo.example")
        cls.proxy.backend = cls.app.server_port
        for server in (cls.app, cls.proxy):
            threading.Thread(target=server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        for server in (cls.proxy, cls.app):
            server.shutdown()
            server.server_close()
        cls.tmp.cleanup()

    def call(self, path, status, data=None, headers=None, local=False):
        server = self.app if local else self.proxy
        conn = http.client.HTTPConnection(mobile.LOCAL, server.server_port, timeout=5)
        h = {} if local else {"Tailscale-User-Login": "coder", "Host": "demo.example"}
        if data is not None:
            h.update({"Content-Type": "application/json", "Origin": "https://demo.example"})
        h.update(headers or {})
        conn.request("GET" if data is None else "POST", path, None if data is None else json.dumps(data), h)
        res = conn.getresponse()
        raw = res.read()
        conn.close()
        self.assertEqual(res.status, status, path)
        if status == 200:
            self.assertIn("no-store", res.getheader("Cache-Control"))
            return json.loads(raw) if "json" in res.getheader("Content-Type") else raw

    def test_mobile_save_desktop_resume_and_stale_conflict(self):
        packet = self.call("/api/bootstrap", 200)
        self.assertEqual(set(packet), {"notices", "token", "saved"})
        self.assertEqual(len(packet["notices"]), 4)
        auth = {"X-Review-Token": packet["token"]}
        data = {"unit": "U1", "answer": "no", "revision": 0}
        saved = self.call("/api/save", 200, data, auth)
        self.assertEqual(saved["revision"], 1)
        self.assertEqual(self.call("/api/bootstrap", 200, local=True)["saved"]["U1"], saved)
        self.call("/api/save", 409, dict(data, answer="yes"), auth)
        self.assertEqual(self.call("/api/bootstrap", 200)["saved"]["U1"], saved)

    def test_missing_or_wrong_identity_and_host(self):
        for h in ({"Tailscale-User-Login": ""}, {"Tailscale-User-Login": "other"}, {"Host": "other.example"}):
            self.call("/api/bootstrap", 403, headers=h)

    def test_only_coder_routes(self):
        for path in ["/../", "/original/data", "/api/export", "/api/source?id=../../a", "/owner.sqlite", "/dashboard?q=x"]:
            self.call(path, 404)
        self.assertIn(b"Fictional notices", self.call("/", 200))

    def test_untrusted_writes(self):
        token = self.call("/api/bootstrap", 200)["token"]
        data = {"unit": "U2", "answer": "no", "revision": 0}
        for h in ({}, {"X-Review-Token": "bad"}, {"X-Review-Token": token, "Origin": "https://other.example"}):
            self.call("/api/save", 403, data, h)
        self.call("/api/save", 400, dict(data, answer="invalid"), {"X-Review-Token": token})
        self.assertNotIn("U2", self.call("/api/bootstrap", 200)["saved"])

    def test_login_check(self):
        state = dict(BackendState="Running", Self=dict(UserID=9, DNSName="demo.example."),
                     User={"9": {"LoginName": "coder"}})
        self.assertEqual(mobile.identity(state, "https"), self.proxy.owner)
        with self.assertRaises(ValueError):
            mobile.identity(dict(state, BackendState="NeedsLogin"), "https")


if __name__ == "__main__":
    unittest.main()
