# Architecture Pattern Catalogue

[Casebook](../README.md) · [Agent harness](../AC-001.md) · [Enterprise integration](../AC-002.md)

Start with the failure you need to prevent. Each entry states the invariant, a counterexample or limitation, and the evidence available. A model check applies only to its stated assumptions.

| Question | Pattern or principle | Case | Evidence |
| --- | --- | --- | --- |
| Can a late result undo a correction? | [Monotonic versioning and high-water mark](monotonic-versioning.md) | AC-002 | Local model |
| What survives an interrupted commit? | [Transactional inbox](transactional-inbox.md) | AC-002 | Local model |
| Can we retry after losing a reply? | [Idempotent consumer](idempotent-consumer.md) | AC-001 · AC-002 | Local model |
| Who may modify the published state? | [Single-writer authority](single-writer-authority.md) | AC-002 | Design only |
| What happens when authority changes mid-run? | [Authority revalidation](authority-revalidation.md) | AC-001 | Local model |
| Can a stalled log backend delay progress signals? | [Bulkhead](../AC-003.md#decision-records) | AC-003 | Single runtime trial |

## Compositions

**AC-001 · Revocation during retry.** A stable key prevents duplicate drafts. Authority revalidation determines whether even an existing draft may be returned. Compare T04 with the grant change in T05 to see why replay cannot bypass access control.

**AC-002 · Monotonic catalogue publication under at-least-once delivery.** The revision comparison prevents regression. The inbox remembers identity across retries. A single write authority is the proposed enforcement boundary. Removing the older identity preserves ordering while breaking historical conflict detection. See the [experiment](../AC-002.md#experiment).

## Reproduce

From the Casebook directory with Python 3.12 run `python ac-001/verify.py -v` and `python ac-002-reference/verify.py -v`. The two suites use synthetic inputs. Neither requires a cloud account.

## Open research

- [AC-003](../AC-003.md#experiment) observed timely progress with separate exporters. At what load does shared process contention justify dedicated collectors?

- Measure the interval between a revocation and the last permitted handoff when policy replicas lag. Compare fresh reads with bounded leases.
- Vary the archive replay horizon and retention window. Measure conflict detection, retained bytes and write latency. Separate safety of the pointer from integrity of history.
- Give two publishers concurrent authority over one archive. Compare a sequencer with version vectors and domain-specific reconciliation. Define a valid merge before testing a CRDT.

These are proposed experiments. No novelty or production guarantees are claimed.
