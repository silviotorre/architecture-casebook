# Single-writer authority

[Catalogue](README.md) · Design only · [AC-002](../AC-002.md) · [tests](../ac-002-reference/verify.py)

## Intent

Keep policy consistent across live processing and batch replay.

## Context and invariant

One logical service owns writes. Several service instances may share an atomic store. Adapters only submit candidates.

**Invariant.** Only the publication authority may change the pointer. Every authorised writer must enforce the same conditional update.

## Trade-offs and failure modes

An outage delays publication. A second database credential can bypass the rule. Monitor rejected writes and reconcile source and catalogue revisions.

**Alternative.** Partition authority by archive if contention warrants it. Give each partition an unambiguous owner and fence stale owners during transfer.

## Verification

`test_concurrent_replay`

Design only. SQLite tests serialisation. Deployment verification must deny direct writes from each adapter, allow the service and exercise failover with a stale writer.

[AC-004](../AC-004.md#experiment) · [Target tests](../ac-004/experiment.py). `test_pending_revocation` exercises local writer exclusion. `test_receipt_failure` checks atomic rollback. External credentials remain outside the experiment.

[AC-005](../ac-005/runtime/README.md). The proposed review service serializes approvals. The local trial only exercises receipt admission with serialized writers. Concurrent approval enforcement remains unverified.

## References

[Access policy and enforcement](https://csrc.nist.gov/pubs/sp/800/207/final) · [SQLite writer isolation](https://www.sqlite.org/lang_transaction.html)

References provide background. The case-specific design and test interpretation are original to this catalogue.
