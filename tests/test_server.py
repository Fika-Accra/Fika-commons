import json
import os
import shutil
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "reference"))
from server import build_server  # noqa: E402


class ServerTests(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.terms = os.path.join(self.work, "terms.json")
        self.log = os.path.join(self.work, "log.jsonl")
        shutil.copy(ROOT / "examples" / "example-terms.json", self.terms)
        self.server = build_server(str(ROOT / "examples" / "example-record.json"), self.terms,
                                   port=0, log=self.log, quiet=True)
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        shutil.rmtree(self.work, ignore_errors=True)

    def get(self, path, **headers):
        req = urllib.request.Request(self.base + path, headers=headers)
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            return e.code, json.load(e)

    def set_terms(self, **changes):
        with open(self.terms, encoding="utf-8") as f:
            t = json.load(f)
        t.update(changes)
        with open(self.terms, "w", encoding="utf-8") as f:
            json.dump(t, f)
        st = os.stat(self.terms)
        os.utime(self.terms, (st.st_atime, st.st_mtime + 1))

    def test_terms_are_public(self):
        status, body = self.get("/terms")
        self.assertEqual(status, 200)
        self.assertEqual(body["uses"]["ai-train"], "denied")

    def test_no_reader_header(self):
        self.assertEqual(self.get("/record")[0], 401)

    def test_allowed_reader_gets_cited_claims(self):
        status, body = self.get("/record", **{"X-Reader": "agent:example-screening-assistant",
                                              "X-Purpose": "ai-input"})
        self.assertEqual(status, 200)
        self.assertEqual(len(body["claims"]), 3)
        self.assertNotIn("founders", body)

    def test_withdrawal_takes_effect_on_next_read(self):
        h = {"X-Reader": "investor:example-nordic-angels"}
        self.assertEqual(self.get("/record", **h)[0], 200)
        self.set_terms(revoked=True)
        status, body = self.get("/record", **h)
        self.assertEqual(status, 403)
        self.assertIn("withdrawn", body["error"])

    def test_broken_terms_file_shares_nothing(self):
        with open(self.terms, "w", encoding="utf-8") as f:
            f.write("{ not json")
        st = os.stat(self.terms)
        os.utime(self.terms, (st.st_atime, st.st_mtime + 1))
        self.assertEqual(self.get("/record", **{"X-Reader": "investor:example-nordic-angels"})[0], 403)

    def test_founder_sees_every_read_in_the_log(self):
        self.get("/record", **{"X-Reader": "investor:example-nordic-angels"})
        self.get("/record", **{"X-Reader": "investor:unknown-fund"})
        with open(self.log, encoding="utf-8") as f:
            entries = [json.loads(line) for line in f]
        self.assertEqual([e["allowed"] for e in entries], [True, False])
        self.assertNotIn("value", json.dumps(entries))


if __name__ == "__main__":
    unittest.main()
