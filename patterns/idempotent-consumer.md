# Idempotent consumer

[Catalogue](README.md) · Local model · [AC-001](../AC-001.md) · [tests](../ac-001/verify.py) / [AC-002](../AC-002.md) · [tests](../ac-002-reference/verify.py)

## Intent

Make a repeated logical request safe after a lost reply.

## Context and invariant

Scope the key to the operation. Bind it to the intended content. AC-001 also binds a grant revision and rechecks authority. AC-002 uses archive and source revision across transports.

**Invariant.** Within retained history, a matching retry creates no second effect. A changed payload cannot silently replace the first. A retry may return a different status.

## Trade-offs and failure modes

Retained identity consumes space. Key reuse, premature expiry or process loss can undermine the guarantee. The agent model only retains memory.

**Alternative.** Reconcile against a durable downstream resource keyed by request identity if the effect is outside the local transaction.

## Verification

`test_T04` · `test_T05` · `test_concurrent_replay` · `test_conflict_after_newer_snapshot`

The brief returns its original identifier while still authorised. The archive reports a duplicate. Neither case proves exactly-once execution across systems.

[AC-004](../AC-004.md#experiment) · [Target tests](../ac-004/experiment.py). `test_replay` records both attempts and accepts one write per grant. `test_receipt_failure` verifies that the state change rolls back when the receipt cannot be recorded.

[AC-005](../ac-005/runtime/README.md). An equal retry returns a lookup. Conflicting bytes for a committed partition block reduction and preserve the original receipt.

## References

[Idempotent Consumer](https://microservices.io/patterns/communication-style/idempotent-consumer.html)
