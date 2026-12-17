# Open Founder Record — v0.1 (draft)

The Open Founder Record is a JSON document that describes a company in claims. A founder owns it, keeps it up to date, and shares it under their [Founder Terms](founder-terms-v0.1.md).

The machine-readable schema is [`schema/open-founder-record.schema.json`](../schema/open-founder-record.schema.json). A fictional example is [`examples/example-record.json`](../examples/example-record.json).

## Design rules

1. **The founder is the source.** Only the founder, or someone they invite, can add or change claims.
2. **Every fact is a claim.** A claim has a value, a verification tier, who attested it, and a date.
3. **Show trust, don't hide doubt.** Self-reported claims stay visible, labelled tier 0.
4. **No identity numbers.** Records never hold national ID, passport or bank account numbers. A check is recorded as an event: what was checked, by whom, and when.
5. **Small first.** v0.1 covers what a seed investor asks in a first meeting. Everything else waits for the council.

## Structure

```text
record
├── record_version     "0.1"
├── record_id          stable identifier, e.g. "ofr:gh:example-foods"
├── company            name, country, city, sector, founded, stage
├── founders[]         display name, role, links (no ID numbers)
├── claims[]           the facts, each with tier and attester
├── terms_url          where the current Founder Terms live
└── updated            ISO 8601 timestamp
```

## A claim

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Unique within the record, e.g. `revenue-ttm` |
| `field` | yes | What the claim is about, from the field list below |
| `value` | yes | The value. Numbers use `amount` + `currency` for money |
| `as_of` | yes | The date the value was true |
| `tier` | yes | 0 to 4, see [verification tiers](verification-tiers.md) |
| `attester` | tier 1+ | Who verified it: type and name |
| `attested_on` | tier 1+ | The date of verification |
| `evidence` | no | A description of the evidence. Never the document itself |
| `signature` | no | A detached signature from the attester (format agreed in v0.5) |

## Field list (v0.1)

| Field | Example value |
|---|---|
| `registration` | `{"registry": "Office of the Registrar of Companies", "status": "registered"}` |
| `revenue_ttm` | `{"amount": 84000, "currency": "USD"}` |
| `customers` | `{"count": 42, "type": "paying business customers"}` |
| `team_size` | `{"full_time": 6, "co_founders": 2}` |
| `funding_raised` | `{"amount": 50000, "currency": "USD", "instrument": "grant"}` |
| `round_open` | `{"amount": 300000, "currency": "USD", "instrument": "SAFE"}` |
| `pilots` | `{"description": "Three pilot customers in Kumasi"}` |
| `impact` | `{"metric": "smallholder farmers served", "value": 1200}` |

Currencies use ISO 4217 codes (GHS, USD, EUR, SEK, NOK, DKK).

## Questions for co-design

- Which fields do founders want in v0.5, and which feel too exposing?
- Which attesters do founders and investors both trust?
- How should a founder correct a claim that an attester signed?
