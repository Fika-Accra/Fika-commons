# Founder Terms — v0.1 (draft)

Founder Terms are a small, machine-readable licence that sits next to a founder's record. Any investor or AI agent must read them before reading the record. They follow the spirit of the [Really Simple Licensing (RSL)](https://rslstandard.org) approach: plain rules a machine can check.

Schema: [`schema/founder-terms.schema.json`](../schema/founder-terms.schema.json). Fictional example: [`examples/example-terms.json`](../examples/example-terms.json).

## What the terms say

| Field | Meaning |
|---|---|
| `record_id` | The record these terms cover |
| `audience` | Who may read: a list of named readers, e.g. `investor:example-nordic-angels` |
| `fields` | Which claim fields each reader may see. `*` means all fields |
| `uses` | What a reader may do with the data |
| `expires` | The date access ends automatically |
| `price` | Optional. A fee for commercial data buyers, never for founders |
| `revocation_url` | Where a reader must check whether access was withdrawn |
| `council_vetoed` | Readers the founder council has barred. Always denied |

## Uses

| Use | Meaning | Default |
|---|---|---|
| `read` | A person reads the record | allowed for the audience |
| `ai-input` | An AI tool reads the record to answer a question, with citations | founder decides |
| `ai-train` | The record is used to train or fine-tune a model | **denied** |
| `resale` | The record is passed on or sold | **denied** |

## The rules a reader must follow

1. Check `revocation_url` before every read. If access was withdrawn, stop.
2. Read only the fields listed for you.
3. Use the data only for the uses allowed.
4. Cite the claim `id` for every answer built from the record.
5. Delete cached copies when the terms expire or are withdrawn.

The [reference server](../reference/server.py) enforces rules 1 to 4 for anyone who queries it.
