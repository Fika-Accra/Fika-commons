"""Check Open Founder Records and Founder Terms against the v0.1 schemas.

    pip install jsonschema
    python tools/validate.py examples/example-record.json examples/example-terms.json

A file is treated as terms if it has "terms_version", otherwise as a record.
Also refuses anything that looks like a national ID or bank account number.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

try:
    from jsonschema import Draft202012Validator, FormatChecker
except ImportError:
    sys.exit("Install jsonschema first: pip install jsonschema")

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS = {
    "record": ROOT / "schema" / "open-founder-record.schema.json",
    "terms": ROOT / "schema" / "founder-terms.schema.json",
}

# Ghana Card numbers look like GHA-123456789-0. Long digit runs may be account numbers.
FORBIDDEN = [
    (re.compile(r"\bGHA-?\d{9}-?\d\b", re.I), "a Ghana Card number"),
    (re.compile(r"\b\d{10,}\b"), "a long number that may be an account or ID number"),
]


def check(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    problems = [f"looks like it holds {what}" for rx, what in FORBIDDEN if rx.search(text)]
    doc = json.loads(text)
    kind = "terms" if "terms_version" in doc else "record"
    schema = json.loads(SCHEMAS[kind].read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    for err in sorted(validator.iter_errors(doc), key=lambda e: list(e.path)):
        where = "/".join(str(p) for p in err.path) or "(top)"
        problems.append(f"{where}: {err.message}")
    return problems


def main(paths: list[str]) -> int:
    if not paths:
        print(__doc__)
        return 2
    failed = 0
    for p in paths:
        problems = check(Path(p))
        if problems:
            failed += 1
            print(f"FAIL {p}")
            for line in problems:
                print(f"  - {line}")
        else:
            print(f"ok   {p}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
