# ![Architecture Casebook — Silvio Torre](index.svg)

[01 Profile](https://github.com/silviotorre)  ·  [02 Publications](https://github.com/silviotorre/miniguide)  ·  **03 Architecture**

## [AC-001 · Agent Harness Engineering](AC-001.md)

**Designing bounded autonomy for recurring AI agents**

A source accepts a request. Its owner withdraws access. The response arrives a moment later. Can it reach the model? Can a reviewer still see the draft?

The study follows that sequence through the gateway, the grant ledger and the review service. Three decisions cover authority, recovery and the limits of automated action.

[Decision records](AC-001.md#decision-records) · [Verification plan](AC-001.md#verification-plan) · [Python model](ac-001/verify.py)

### Reproduce the checks

Run from the repository root with Python 3.12. The model uses the standard library and synthetic data.

```sh
python -m unittest discover -s ac-001 -p verify.py -v
```

Seven tests exercise the in-memory model. Crash recovery and distributed enforcement require separate runtime verification.
