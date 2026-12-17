"""A two-minute walk through Fika Commons, using the fictional Example Foods.

    python tools/demo.py

No install needed. It starts the reference server on a free port, asks for the
record as different readers, withdraws access, and prints the founder's
access log at the end.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import threading
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "reference"))
from server import build_server  # noqa: E402


def ask(base: str, reader: str, purpose: str) -> tuple[int, dict]:
    req = urllib.request.Request(base + "/record", headers={"X-Reader": reader, "X-Purpose": purpose})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)


def show(step: str, reader: str, purpose: str, status: int, body: dict) -> None:
    print(f"\n{step}\n  {reader}  wants  {purpose}")
    if status == 200:
        print(f"  ALLOWED  {len(body['claims'])} claims shared: {', '.join(body['cite_as'])}")
    else:
        print(f"  REFUSED  {body['error']}")


def main() -> None:
    work = tempfile.mkdtemp(prefix="fika-commons-demo-")
    terms_path = os.path.join(work, "terms.json")
    log_path = os.path.join(work, "access-log.jsonl")
    shutil.copy(os.path.join(ROOT, "examples", "example-terms.json"), terms_path)

    server = build_server(os.path.join(ROOT, "examples", "example-record.json"), terms_path,
                          port=0, log=log_path, quiet=True)
    base = f"http://127.0.0.1:{server.server_address[1]}"
    threading.Thread(target=server.serve_forever, daemon=True).start()

    print("Fika Commons demo: Example Foods Ltd (fictional) holds its own record.")
    show("1. A named Nordic angel reads the full record", "investor:example-nordic-angels", "read",
         *ask(base, "investor:example-nordic-angels", "read"))
    show("2. An AI screening tool reads only three fields, with citations", "agent:example-screening-assistant",
         "ai-input", *ask(base, "agent:example-screening-assistant", "ai-input"))
    show("3. The same angel tries to train a model on it", "investor:example-nordic-angels", "ai-train",
         *ask(base, "investor:example-nordic-angels", "ai-train"))
    show("4. A fund the founder never invited", "investor:unknown-fund", "read",
         *ask(base, "investor:unknown-fund", "read"))
    show("5. A fund the founder council has barred", "investor:example-barred-fund", "read",
         *ask(base, "investor:example-barred-fund", "read"))

    with open(terms_path, encoding="utf-8") as f:
        terms = json.load(f)
    terms["revoked"] = True
    with open(terms_path, "w", encoding="utf-8") as f:
        json.dump(terms, f)
    os.utime(terms_path, (os.path.getmtime(terms_path) + 1,) * 2)
    show("6. The founder withdraws access. The angel asks again", "investor:example-nordic-angels", "read",
         *ask(base, "investor:example-nordic-angels", "read"))

    server.shutdown()
    print("\nThe founder's access log (who asked, for what, what was shared):")
    with open(log_path, encoding="utf-8") as f:
        for line in f:
            e = json.loads(line)
            verdict = "shared " + ", ".join(e["claims"]) if e["allowed"] else "refused: " + e["reason"]
            print(f"  {e['reader']:<36} {e['purpose']:<9} {verdict}")
    shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
