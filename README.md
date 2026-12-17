# Fika Commons

[![checks](https://github.com/Fika-Accra/Fika-commons/actions/workflows/checks.yml/badge.svg)](https://github.com/Fika-Accra/Fika-commons/actions/workflows/checks.yml)
![status: v0.1 draft](https://img.shields.io/badge/status-v0.1%20draft-FFC20E)
![code: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-8CB8E8)
![docs: CC BY 4.0](https://img.shields.io/badge/docs-CC%20BY%204.0-B9A6E8)

**Founders hold the record.**

Fika Commons is an open, founder-governed project. Ghanaian founders keep a verified record of their company, decide which investors and AI tools may read it, and can withdraw access at any time.

> Status: **v0.1 draft**. Co-design opens in Accra in June 2027. Everything here can change, and the elected founder council must ratify v1.0.

Project page: https://fika-accra.com/fika-commons.html

---

## Why this exists

Investors increasingly screen startups with AI tools. Those tools learn from databases where Ghanaian companies barely appear, and the founders cannot see, correct or withdraw what the tools read about them.

Fika Commons turns that around. The founder becomes both the source of their company data and the person who decides who can read it.

## The three open parts

| Part | What it is | Where |
|---|---|---|
| **The Record** | An open format for a company's traction, team and funding. Every claim shows who verified it and when. | [`spec/open-founder-record-v0.1.md`](spec/open-founder-record-v0.1.md), [`schema/open-founder-record.schema.json`](schema/open-founder-record.schema.json) |
| **The Terms** | A machine-readable licence that says which investors and AI agents may read which fields, for what purpose, and until when. | [`spec/founder-terms-v0.1.md`](spec/founder-terms-v0.1.md), [`schema/founder-terms.schema.json`](schema/founder-terms.schema.json) |
| **The Audit** | An open, repeatable test of how AI models score identical Ghanaian and Nordic companies, re-run every quarter. | [`audit/accra-audit-preregistration.md`](audit/accra-audit-preregistration.md) |

How a claim is trusted is explained in [`spec/verification-tiers.md`](spec/verification-tiers.md), which covers tiers 0 to 4.

## How it works

```mermaid
flowchart LR
    F([Founder]) -->|keeps| R[Open Founder Record<br/>claims with tiers]
    F -->|sets| T[Founder Terms<br/>who, which fields, what use, until when]
    A[Accountant, registry,<br/>bank, founder council] -->|verify claims| R
    I([Investor or AI tool]) -->|asks, saying who and why| S{Reference server}
    T --> S
    R --> S
    S -->|allowed: only those fields, with citations| I
    S -->|refused: says why| I
    S -->|every read| L[Access log<br/>the founder sees]
    L --> F
```

## Try the pilot app

The founder app is live as a pilot: **https://fika-accra.com/fika-commons-app.html**

Founders create a record, add claims, ask an accountant or the council to verify them, choose who may read what, preview exactly what each reader sees, and withdraw access. In the pilot everything stays on the founder's own device, and records export in the v0.1 format in this repository. The app applies the same rules as [`reference/policy.py`](reference/policy.py).

## Try it in two minutes

You need Python 3.10 or later. Nothing to install for the demo.

```bash
git clone https://github.com/Fika-Accra/Fika-commons.git
cd Fika-commons
python tools/demo.py
```

The demo uses a fictional company, Example Foods. A named Nordic angel reads the full record. An AI screening tool gets only three fields, each with a citation. The same angel is refused when it tries to train a model. An uninvited fund and a fund the council has barred are both refused. Then the founder withdraws access, and the next read is refused at once. The demo ends with the founder's access log, which lists every read.

### Run the server yourself

```bash
python reference/server.py --record examples/example-record.json --terms examples/example-terms.json

# in another window
curl -H "X-Reader: agent:example-screening-assistant" -H "X-Purpose: ai-input" http://localhost:8787/record
```

### Check files and run the tests

```bash
pip install jsonschema
python tools/validate.py examples/*.json
python -m unittest discover -s tests -v
```

### The rules the server enforces

1. A reader must say who they are and why they are reading.
2. The founder can withdraw access at any time. It takes effect on the next read.
3. Readers barred by the founder council are always refused.
4. Nothing is shared after the terms expire, or if they have no valid expiry date.
5. AI training and resale are always refused, even if a terms file is edited to allow them.
6. A reader sees only the fields the founder listed for them, and every claim comes with a citation.
7. Every read, allowed or refused, goes into an access log that the founder owns. The log never holds record content.
8. A damaged terms file shares nothing until it is fixed.

## Who decides

An elected founder council governs Fika Commons. Fika Accra does not. See [`governance/CHARTER.md`](governance/CHARTER.md).

- The council has 5 to 7 founders, with at least one woman-led and one non-Accra seat.
- The council ratifies the specification and the terms, and can veto any investor or data buyer.
- Council members are paid honoraria for their time.
- Fika Accra is one investor-side user, with no exclusive or early access.

## Privacy

- We never store Ghana Card numbers or other national ID numbers. We store only that a check happened, who did it and when.
- Records are processed under Ghana's Data Protection Act, 2012 (Act 843). Founders can see, correct and delete their data.
- See [`SECURITY.md`](SECURITY.md) to report a privacy or security problem.

## Licences

| What | Licence |
|---|---|
| Code | [Apache-2.0](LICENSE) |
| Specification and documents | [CC BY 4.0](LICENSE-docs.md) |
| Founder data | [Founder-consented community data licence (draft)](DATA-LICENSE.md) |

## Roadmap

See [`ROADMAP.md`](ROADMAP.md). In brief: council elected and spec v0.5 by August 2027, first 15 records by November 2027, 30 records and 15 investors by February 2028, v1.0 ratified by May 2028.

## Get involved

- **Founders:** help design the record and stand for the council. Email wofa@fika-accra.com with the subject "Fika Commons – founder co-design".
- **Investors:** pilot reading founder records on the founders' terms. Email with the subject "Fika Commons – investor pilot".
- **Researchers and developers:** open an issue, review the spec or the audit plan, or send a pull request. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

All examples in this repository use **fictional** companies and people.
