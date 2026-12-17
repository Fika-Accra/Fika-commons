# Contributing to Fika Commons

Thank you for helping. Fika Commons is built in the open, with the founders it serves.

## Ways to help

- **Review the specification.** Open an issue on anything unclear, missing or risky for founders.
- **Review the Accra Audit plan** before it runs. Method critiques are most useful now.
- **Write code.** The reference server and validator are small on purpose. Keep them readable.
- **Translate.** Consent and terms explanations in Twi, Ga, Ewe and other Ghanaian languages.

## Before you send a pull request

```bash
pip install jsonschema
python tools/validate.py examples/*.json
python -m unittest discover -s tests
```

## Rules

- Never commit real founder data. Use fictional companies and names only.
- Never add fields for national ID, passport or bank account numbers.
- Changes to the specification or the Founder Terms need council ratification before release.
- Code is Apache-2.0 and documents are CC BY 4.0. By contributing, you agree your work is shared under these licences.
- Follow the [Code of Conduct](CODE_OF_CONDUCT.md).
