# Research replay and spatial impact discovery

[Catalog](README.md) · [AC-005](../AC-005.md#pattern-review) · [Recovery contract](../ac-005/provenance.md) · [Experiment plan](../ac-005/protocol.md)

## Composition under review

These are established techniques combined for a spatial planning problem. The [synthetic control](../ac-005/control/README.md) exercises temporal overlays and the [recovery trial](../ac-005/runtime/README.md) tests receipt handling. Full spatial discovery, graph traversal and distributed sealing remain proposed. No novelty claim is made.

| Technique and context | Invariant and assumptions | Cost, counterexample and alternative | Verification and relation |
| --- | --- | --- | --- |
| [Bitemporal history](https://martinfowler.com/articles/bitemporal-history.html) for corrected observations | A later correction preserves the earlier as-known view. Requires reliable commit order and effective intervals | Temporal joins cost more. Sorting by observation date alone loses corrections. An edition log suffices for whole releases | E02 queries both cutoffs. The chosen IDs feed a snapshot |
| Input snapshot for a scientific run | Every task sees the same closed set of versions. Assumes readable retained payloads | Storage grows. A mutable alias breaks replay. Rereading a live catalog suits exploratory work only | E01 changes aliases. E03 removes bytes. E12 verifies restore using [reproducibility guidance](https://pmc.ncbi.nlm.nih.gov/articles/PMC3812051/) |
| [Provenance graph](https://www.w3.org/TR/prov-dm/) for derived products | Every declared dependency is traceable. Assumes capture of code, policy and negative spatial queries | Index maintenance and retention cost. A new intersection has no old positive edge. A full scan is the conservative alternative | E02 compares old and new footprints. E08 compares reuse with full recomputation |
| [Scatter-Gather](https://www.enterpriseintegrationpatterns.com/patterns/messaging/BroadcastAggregate.html) for independent partitions | Every expected key contributes exactly once to a sealed reduction. Assumes frozen partitioning and bounded halos | Stragglers delay completion. Equal counts hide missing IDs. A serial scan is simpler for small workloads | E09 retries a partition through [idempotent consumption](idempotent-consumer.md). A [single writer](single-writer-authority.md) seals the set |

## Open question

How much CPU time can be saved by reusing tile features while retaining a full portfolio solve? Compare with full rebuilds at identical coverage and selection. Any missed change rejects that reuse rule. Skipping the solve itself remains a separate research question.
