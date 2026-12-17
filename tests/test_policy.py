import copy
import datetime as dt
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "reference"))
from policy import decide, filter_record  # noqa: E402

RECORD = json.loads((ROOT / "examples" / "example-record.json").read_text(encoding="utf-8"))
TERMS = json.loads((ROOT / "examples" / "example-terms.json").read_text(encoding="utf-8"))
TODAY = dt.date(2027, 6, 1)


class PolicyTests(unittest.TestCase):
    def test_named_investor_sees_everything(self):
        d = decide(TERMS, "investor:example-nordic-angels", "read", TODAY)
        self.assertTrue(d.allowed)
        out = filter_record(RECORD, d.fields)
        self.assertEqual(len(out["claims"]), len(RECORD["claims"]))

    def test_agent_sees_only_allowed_fields(self):
        d = decide(TERMS, "agent:example-screening-assistant", "ai-input", TODAY)
        self.assertTrue(d.allowed)
        fields = {c["field"] for c in filter_record(RECORD, d.fields)["claims"]}
        self.assertEqual(fields, {"registration", "revenue_ttm", "team_size"})

    def test_every_claim_can_be_cited(self):
        d = decide(TERMS, "investor:example-nordic-angels", "read", TODAY)
        out = filter_record(RECORD, d.fields)
        self.assertIn("ofr:gh:example-foods#revenue-ttm", out["cite_as"])

    def test_stranger_is_refused(self):
        self.assertFalse(decide(TERMS, "investor:unknown-fund", "read", TODAY).allowed)

    def test_training_is_always_refused(self):
        d = decide(TERMS, "investor:example-nordic-angels", "ai-train", TODAY)
        self.assertFalse(d.allowed)

    def test_resale_is_always_refused(self):
        self.assertFalse(decide(TERMS, "investor:example-nordic-angels", "resale", TODAY).allowed)

    def test_council_veto_wins(self):
        terms = copy.deepcopy(TERMS)
        terms["audience"].append({"reader": "investor:example-barred-fund", "fields": ["*"]})
        self.assertFalse(decide(terms, "investor:example-barred-fund", "read", TODAY).allowed)

    def test_withdrawn_access(self):
        terms = dict(TERMS, revoked=True)
        d = decide(terms, "investor:example-nordic-angels", "read", TODAY)
        self.assertFalse(d.allowed)
        self.assertIn("withdrawn", d.reason)

    def test_expired_terms(self):
        d = decide(TERMS, "investor:example-nordic-angels", "read", dt.date(2028, 7, 1))
        self.assertFalse(d.allowed)

    def test_unknown_purpose(self):
        self.assertFalse(decide(TERMS, "investor:example-nordic-angels", "scrape", TODAY).allowed)

    def test_training_refused_even_if_terms_file_is_edited(self):
        terms = copy.deepcopy(TERMS)
        terms["uses"]["ai-train"] = "allowed"
        self.assertFalse(decide(terms, "investor:example-nordic-angels", "ai-train", TODAY).allowed)

    def test_missing_expiry_shares_nothing(self):
        terms = {k: v for k, v in TERMS.items() if k != "expires"}
        self.assertFalse(decide(terms, "investor:example-nordic-angels", "read", TODAY).allowed)

    def test_reader_names_ignore_case_and_spaces(self):
        self.assertTrue(decide(TERMS, "  Investor:Example-Nordic-Angels ", "READ", TODAY).allowed)

    def test_empty_reader_is_refused(self):
        self.assertFalse(decide(TERMS, "", "read", TODAY).allowed)


if __name__ == "__main__":
    unittest.main()
