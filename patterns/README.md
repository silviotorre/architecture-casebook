# Architecture Pattern Catalogue

[Casebook](../README.md) · [Agent harness](../AC-001.md) · [Enterprise integration](../AC-002.md)

Start with the failure you need to prevent. Each entry states the invariant, a counterexample or limitation, and the evidence available. A model check applies only to its stated assumptions.

| Question | Pattern or principle | Case | Evidence |
| --- | --- | --- | --- |
| Can a late result undo a correction? | [Monotonic versioning and high-water mark](monotonic-versioning.md) | AC-002 | Local model |
| What survives an interrupted commit? | [Transactional inbox](transactional-inbox.md) | AC-002 | Local model |
| Can we retry after losing a reply? | [Idempotent consumer](idempotent-consumer.md) | AC-001 · AC-002 · AC-004 | Local models |
| Who may modify the published state? | [Single-writer authority](single-writer-authority.md) | AC-002 · AC-004 | Design in AC-002, local transaction in AC-004 |
| What happens when authority changes mid-run? | [Authority revalidation](authority-revalidation.md) | AC-001 · AC-004 | Local models |
| Can a stalled log backend delay progress signals? | [Bulkhead](../AC-003.md#decision-records) | AC-003 | Single runtime trial |
| Can a previously absent site change a plan? | [Research replay and spatial impact discovery](research-replay.md) | AC-005 | Synthetic control and recovery trial |

## Compositions

**AC-001 · Revocation during retry.** A stable key prevents duplicate drafts. Authority revalidation determines whether even an existing draft may be returned. Compare T04 with the grant change in T05 to see why replay cannot bypass access control.

**AC-002 · Monotonic catalogue publication under at-least-once delivery.** The revision comparison prevents regression. The inbox remembers identity across retries. A single write authority is the proposed enforcement boundary. Removing the older identity preserves ordering while breaking historical conflict detection. See the [experiment](../AC-002.md#experiment).

**[AC-004 · Revocation during promotion](../AC-004.md#experiment).** A current role check and a single writer protect the desired release. The accepted receipt prevents a second write under the same grant. Direct deployment credentials would bypass the gate.

**[AC-005 · Partitioned scoring](../AC-005.md#what-had-to-match).** Serial scoring checks every tuple before the global solve. A durable receipt distinguishes an interrupted insert from a lost reply. The writer tests use a single local database.

## Reproduce

From the Casebook directory with Python 3.12 run `python ac-001/verify.py -v` and `python ac-002-reference/verify.py -v`. For AC-004 run `python ac-004/verify.py -v` and `python ac-004/experiment.py -v`. All four suites use synthetic inputs and run without a cloud account.

## Open research

- [AC-005](../AC-005.md#pattern-review). How much tile processing can be reused without missing new alternatives when coverage changes?

- [AC-003](../AC-003.md#experiment) observed timely progress with separate exporters. At what load does shared process contention justify dedicated collectors?

- Measure the interval between a revocation and the last permitted handoff when policy replicas lag. Compare fresh reads with bounded leases.
- Vary the archive replay horizon and retention window. Measure conflict detection, retained bytes and write latency. Separate safety of the pointer from integrity of history.
- Give two publishers concurrent authority over one archive. Compare a sequencer with version vectors and domain-specific reconciliation. Define a valid merge before testing a CRDT.

These are proposed experiments. No novelty or production guarantees are claimed.
