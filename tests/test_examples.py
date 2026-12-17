import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

try:
    import jsonschema  # noqa: F401
    HAVE_JSONSCHEMA = True
except ImportError:
    HAVE_JSONSCHEMA = False


@unittest.skipUnless(HAVE_JSONSCHEMA, "pip install jsonschema to run schema tests")
class ExampleTests(unittest.TestCase):
    def test_examples_are_valid(self):
        from validate import check
        for name in ("example-record.json", "example-terms.json"):
            self.assertEqual(check(ROOT / "examples" / name), [], name)

    def test_ghana_card_number_is_refused(self):
        import json
        import tempfile
        from validate import check
        record = json.loads((ROOT / "examples" / "example-record.json").read_text(encoding="utf-8"))
        record["founders"][0]["role"] = "CEO, GHA-123456789-0"
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(record, f)
        problems = check(Path(f.name))
        self.assertTrue(any("Ghana Card" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
