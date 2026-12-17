"""Fika Commons reference server (v0.1 draft).

Serves one founder record, but only on the founder's terms, and tells the
founder about every read.

    python reference/server.py --record examples/example-record.json \
                               --terms examples/example-terms.json

Readers identify themselves and declare a purpose with two headers:

    X-Reader:  investor:example-nordic-angels
    X-Purpose: read | ai-input

Endpoints:
    GET /          a short description of this server
    GET /terms     the founder's terms (public, so readers know the rules)
    GET /record    the record, filtered to what this reader may see
    GET /health    ok

The terms file is read again on every request, so when a founder withdraws
access (sets "revoked": true) it takes effect on the very next read.

Every decision, allowed or refused, is written to an access log the founder
owns (default: access-log.jsonl). The log holds who asked, for what, and which
claims were shared. It never holds the record content.

This is a teaching implementation, not production code: it does not yet
authenticate readers. Reader identity is agreed in specification v0.5.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from policy import decide, filter_record  # noqa: E402


class Store:
    """Holds the record and reloads the terms whenever the file changes."""

    def __init__(self, record_path: str, terms_path: str, log_path: str | None):
        self.record_path, self.terms_path, self.log_path = record_path, terms_path, log_path
        self._lock = threading.Lock()
        self._record = self._load(record_path)
        self._terms, self._terms_mtime = self._load(terms_path), os.path.getmtime(terms_path)
        if self._record["record_id"] != self._terms["record_id"]:
            raise ValueError("the record and the terms are for different companies")

    @staticmethod
    def _load(path: str) -> dict:
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    @property
    def record(self) -> dict:
        return self._record

    @property
    def terms(self) -> dict:
        with self._lock:
            mtime = os.path.getmtime(self.terms_path)
            if mtime != self._terms_mtime:
                try:
                    self._terms, self._terms_mtime = self._load(self.terms_path), mtime
                except (OSError, json.JSONDecodeError):
                    # A half-saved file must never open access: refuse everything until it is valid.
                    self._terms = dict(self._terms, revoked=True)
            return self._terms

    def log(self, entry: dict) -> None:
        if not self.log_path:
            return
        entry = {"at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), **entry}
        with self._lock, open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def make_handler(store: Store):
    class Handler(BaseHTTPRequestHandler):
        server_version = "FikaCommons/0.1"

        def _send(self, status: int, body: dict) -> None:
            data = json.dumps(body, indent=2, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Link", '</terms>; rel="license"')
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:  # noqa: N802
            path = self.path.split("?", 1)[0].rstrip("/") or "/"
            if path == "/":
                return self._send(200, {
                    "name": "Fika Commons reference server",
                    "record_id": store.record["record_id"],
                    "how_to_read": "GET /record with headers X-Reader and X-Purpose. Read /terms first.",
                })
            if path == "/health":
                return self._send(200, {"status": "ok"})
            if path == "/terms":
                return self._send(200, store.terms)
            if path == "/record":
                return self._record()
            return self._send(404, {"error": "not found"})

        def _record(self) -> None:
            reader = self.headers.get("X-Reader", "")
            purpose = self.headers.get("X-Purpose", "") or "read"
            terms = store.terms
            decision = decide(terms, reader, purpose)
            if not decision.allowed:
                store.log({"reader": reader, "purpose": purpose, "allowed": False, "reason": decision.reason})
                status = 401 if not reader.strip() else 403
                return self._send(status, {"error": decision.reason, "terms": "/terms"})
            body = filter_record(store.record, decision.fields)
            body["access"] = {"reader": reader.strip().lower(), "purpose": purpose, "expires": terms["expires"]}
            store.log({"reader": body["access"]["reader"], "purpose": purpose, "allowed": True,
                       "claims": [c["id"] for c in body["claims"]]})
            return self._send(200, body)

        def log_message(self, fmt: str, *args) -> None:
            if getattr(self.server, "quiet", False):
                return
            # Console log of who asked for what, never the record content.
            sys.stderr.write(f"{self.command} {self.path} reader={self.headers.get('X-Reader', '-')} "
                             f"purpose={self.headers.get('X-Purpose', '-')}\n")

    return Handler


def build_server(record: str, terms: str, host: str = "127.0.0.1", port: int = 8787,
                 log: str | None = "access-log.jsonl", quiet: bool = False) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer((host, port), make_handler(Store(record, terms, log)))
    server.quiet = quiet
    return server


def main() -> None:
    parser = argparse.ArgumentParser(description="Fika Commons reference server")
    parser.add_argument("--record", required=True)
    parser.add_argument("--terms", required=True)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--log", default="access-log.jsonl", help="where to write the founder's access log")
    args = parser.parse_args()
    try:
        server = build_server(args.record, args.terms, args.host, args.port, args.log)
    except ValueError as e:
        sys.exit(str(e))
    print(f"Fika Commons reference server on http://{args.host}:{args.port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
