# Transactional inbox

[Catalogue](README.md) · Local model · [AC-002](../AC-002.md) · [tests](../ac-002-reference/verify.py)

## Intent

Recover when the caller cannot tell whether a commit succeeded.

## Context and invariant

The submission key and the pointer share one transactional store. Both adapters preserve the archive identity and revision.

**Invariant.** A new identity and any required pointer change commit together. An unseen stale submission adds only a history row.

## Trade-offs and failure modes

Writer contention and growing history buy rollback and replay checks. Losing a historical row can turn a conflict into an apparently ordinary late delivery.

**Alternative.** A conditional pointer alone suffices when historical conflicts need no detection. An outbound event would require a separate delivery design.

## Verification

`test_competing_manifests` · `test_interruption` · `test_reply_loss` · `test_history_loss_counterexample`

First commit binds the manifest. Resolving a dispute requires the source authority. After deletion of the older identity, a changed manifest is recorded as stale. The pointer still holds. The inbox records distinct identities, not every attempt.

[AC-005](../ac-005/runtime/README.md). Two forced exits on either side of the SQLite commit demonstrate when a retry inserts a receipt and when it returns an existing one.

## References

[Transactional message tracking](https://microservices.io/patterns/communication-style/idempotent-consumer.html) · [SQLite transactions](https://www.sqlite.org/lang_transaction.html)

References provide background. The case-specific design and test interpretation are original to this catalogue.
