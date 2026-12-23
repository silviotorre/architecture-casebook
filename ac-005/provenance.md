# AC-005 · Decision provenance and recovery

[Case](../AC-005.md) · [Architecture](architecture.md) · [Pattern composition](../patterns/research-replay.md) · [Experiments](protocol.md)

## Two questions, two reads

**Historical replay** starts with the approved decision ID and follows pinned references. **Reassessment** starts a child run at a new knowledge cutoff and states what changed. A catalog query reconstructed today cannot substitute for either recorded input bytes or the original approval.

![A masked site B becomes eligible. The corrected run selects B. A later policy comparison is separate from the historical approval of A.](reassessment.svg)

[Figure 02 at full size](reassessment.svg). Synthetic E02 example. The €10 million budget admits one €6 million option. Scores are illustrative points. The historical approval remains readable even when its use is under review.

## Records and invariants

| Record | Required fields and rule |
| --- | --- |
| Source receipt | Unique provider, collection, item, asset, role, revision and canonical extract scope. Immutable digest, length, storage version and terms. Unknown revision identity stays in staging |
| Temporal assertion | Subject, valid interval, recorded interval, receipt and correction link. Use UTC and half-open intervals. Derive recording end from the next committed correction in the same scope. Order simultaneous commits by sequence. Reject ambiguous overlapping effective values |
| Spatial dependency | Source, unit, geometry version, query envelope, mask, positive or negative match, buffer and predicate version. Retain the full search footprint even for an empty result |
| Run manifest | Run ID, parent, purpose, cutoff, source receipts, candidate set, expected tasks, DAG, code, environment, parameters, precision, seed and thread settings |
| Task receipt | Unique run, stage, partition and scenario. Track lease generation separately. Pin dependency digests, output version, validation and attempt history |
| Recommendation | Run ID, policy and budget versions, eligibility set, solver version, bound, gap, tie rule, selected IDs, objective and alternatives where known |
| Decision event | Immutable event ID, predecessor, recommendation, actor, time, reason, final IDs and constraint verdict. Enforce one successor per approved revision for formal supersession. Allow multiple exploratory comparisons |

A valid time of 2018 and a recording time of 2026 can coexist. For an as-known query select assertions whose valid interval contains the requested phenomenon time and whose recorded interval contains the knowledge cutoff. Use an inclusive (UTC, commit sequence) cutoff on nondecreasing ledger time. Resolve the specific source and spatial scope. E02 starts with [Jan, Dec) at sequence 1 and corrects [Jun, Jul) at sequence 2 at the same recorded time. February retains the first value at both cutoffs. June changes only at 2. July retains the original. If evidence for an earlier edition was never retained, mark the gap. A reconstructed time filter does not recreate lost content.

## Publication and crash boundaries

1. Write attempt bytes to a unique object version. Verify length, digest and read access. Retain the reference until its outcome is known.
2. Authenticate the caller and authorize reads before lookup. For an existing committed key, an equal digest returns a read-only receipt even after seal or lease expiry. A stale attempt cannot publish. Independently validate a conflicting submission against the same manifest, identity and trusted attempt evidence. Reject untrusted claims. Quarantine credible discrepancies and advance the change barrier even after sealing. Never mutate a sealed receipt.
3. For a new key, atomically require an open run, current lease, expected key and live object version. Lock that version while inserting the receipt and references. Serialize competing inserts and recheck existing keys. Reclamation uses the same lock to test references, leases and holds and set a durable tombstone before external deletion. All new references require a live version. Delete only the exact tombstoned version and retry lost acknowledgments idempotently. Never resurrect it. Retry using a fresh version. E09/E12 alternate adoption-first, tombstone-first and delayed deletion after retry.
4. Serialize seal with receipt acceptance. Check exact task sets and dependencies, then bind solver output to this immutable seal. A source correction or credible conflict increments a shared change sequence and creates pending impact work in the same transaction. Serialize current approval against that same sequence. Block while any earlier impact is unresolved. Require the exact current sequence on an unaffected clearance or a fresh reviewed recommendation, current authority, expected decision revision and valid constraints. A previous clearance cannot be carried forward silently. Late impact workers cannot clear a newer change. If approval commits first, preserve it and suspend current use pending review. Historical as-known inspection grants no current approval. E09 tests both orders, including approval before flag propagation, read-only retries and late conflicts.
5. Keep recommendation, human amendment and rationale separately. A reviewer can reaffirm, supersede or invalidate. None of these actions erases the previous evidence. Record the current replay verdict separately from both scientific validity and governance status.

## Discovery beyond the old graph

For E02, combine historical dependency edges with new spatial matches and previously empty queries. Rebuild the union of affected units, expand by operator radius, then traverse shared reductions, model and policy dependencies. A new eligibility rule, ambiguous crosswalk, incomplete index or global normalization invalidates narrower reuse. Fall back to an entire jurisdiction rebuild. Run a global solve even when only one tile changed.

| Diagnostic run | Data | Policy | Question |
| --- | --- | --- | --- |
| R00 | Original | Original | Can we reproduce the old machine choice? |
| R10 | Corrected | Original | What changed with evidence alone? |
| R01 | Original | Revised | What changed with policy alone? |
| R11 | Corrected | Revised | Do their effects interact? |

Hold budget, code, model and environment fixed for this slice. Repeat for the second model in E06. Report entered and exited IDs with mapped coverage, feasibility and within-policy scores. Avoid interpreting cross-policy utility differences as benefits. Human approval is retrieved, never replayed by the solver.

## Evidence export

Map receipts, manifests, policies and decisions to PROV entities, processing and review to activities, and roles to agents. Export the graph with a versioned manifest, permitted payloads and an exclusion list. Require a legal basis for any redistribution and redact credentials and unnecessary personal identifiers. Test reconstruction with network access disabled. Report execution, score tolerance, exact choice, rationale availability and scientific review independently. A portable manifest with missing bytes supports inspection only to the extent of retained evidence.
