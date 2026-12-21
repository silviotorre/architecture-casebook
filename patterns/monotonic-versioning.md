# Monotonic versioning and high-water mark

[Catalogue](README.md) · Local model · [AC-002](../AC-002.md) · [tests](../ac-002-reference/verify.py)

## Intent

Keep a delayed backfill from replacing a correction.

## Context and invariant

One authoritative sequence per archive. Complete snapshots can skip revisions. A delta stream needs gap handling.

**Invariant.** After each commit the pointer equals the highest accepted revision for that archive. The maximum is a domain high-water mark within a continuous store history. It is not a replicated log commit index. It says nothing about completeness below the mark.

## Trade-offs and failure modes

A conditional update is cheap. A false high revision can suppress legitimate work. Validate provenance and use a newer revision for a correction.

**Alternative.** Buffer missing deltas in order. With concurrent authorities consider explicit conflict resolution.

## Verification

`test_transient_regression` · `test_concurrent_revisions` · `test_orders` · `test_archive_isolation` · `test_control_last_arrival_wins`

A late 41 cannot displace 42. A maximum alone cannot identify a changed manifest for 41.

## References

[High-water mark in replication](https://martinfowler.com/articles/patterns-of-distributed-systems/high-watermark.html) · [SQLite conditional UPSERT](https://www.sqlite.org/lang_upsert.html)

References provide background. The case-specific design and test interpretation are original to this catalogue.
