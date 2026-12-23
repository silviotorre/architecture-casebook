# AC-005 · Geospatial reference architecture

[Case](../AC-005.md) · [Evidence contract](provenance.md) · [Source gates](copernicus.md) · [Test matrix](protocol.md)

## Where does a local change become a global decision?

A new coverage mask admits an intervention that had no input edge in the old run. Rechecking only the previously selected projects misses it. Freeze the universe of eligible alternatives before distributing work. Rebuild that universe after any boundary change. Reuse verified scientific outputs where possible and solve the shared budget again.

![Source adapters freeze an input snapshot. Parallel workers return verified partitions. A complete run feeds a global solve and independent review.](architecture.svg)

[Figure 01 at full size](architecture.svg). Proposed topology. Solid arrows carry references or results. Dashed lines record evidence. The metadata store owns visibility, while object storage preserves the referenced bytes.

## Service boundaries

| Owner | Reads and writes | Failure boundary |
| --- | --- | --- |
| Steward and source adapters | Read CDSE, CDS and Istat independently. Write staged bytes, scoped receipts, quality flags and access terms | Per-provider queues and concurrency caps. Honor retry hints, bound retries and isolate unsupported sources |
| Controller | Freeze source revisions, eligibility rules, geometry, processing graph and expected task IDs in one metadata transaction | Rebuild work from outstanding IDs after interruption. Never resolve a live alias within a frozen run |
| Scientific workers | Read allowed objects, produce tile features and scenario utilities, stage attempt-specific outputs | No grant to change source receipts, approved decisions or other attempts. Check lease generation when committing |
| Portfolio service | Read a sealed run plus candidate, policy and budget versions. Persist a recommendation and solver evidence | Reject partial or mixed manifests. Missing optimality proof yields a labeled incumbent only |
| Review service | Read permitted evidence and append an approval, rejection or review request | Recheck current authority and expected record version at commit. A changed input triggers review, never silent replacement |

Keep credentials in the runtime identity layer. Allow provider egress only from adapters. Use short-lived, scope-limited object access. Strip signed query parameters from receipts and logs. Historical authorization is evidence of past access. Enforce current rights on every export and replay.

## Spatial contract

1. **Freeze.** Capture both positive and negative intersections. Store the masks and selection predicates that excluded a site. Freeze jurisdiction and FUA separately. For a changed extent repeat discovery over both footprints, including islands, before partition reuse.
2. **Partition.** Assign each cell to a single half-open core extent on a fixed EPSG:3035 grid. For fused stages, walk the actual DAG backward from the output core. Union all upstream supports, inverse-map through each transform with conservative rounding and include each resampling kernel and neighborhood. Two consecutive radius-one filters on the same grid require two input cells on each side. Materialized stages may exchange one-cell halos only after all required intermediate cores are complete. Preserve transitive dependencies in both modes. Key reuse and invalidation on this footprint, edge padding, nodata rules and operation versions. In E07/E08 place an impulse two cells across the cut and compare two fused filters with the untiled result. Clip outputs to the core. Reject reuse when a radius, source window, grid origin, transform, code or mask changes. Global operators require a separate reduction barrier.
3. **Reduce.** For split units sum valid-area numerators and denominators by stable ID in deterministic order. Divide after reduction. For example, 10 valid hectares at 20% canopy and 90 at 60% give 56% overall. Averaging tile means gives 40%. Zero valid area is unknown. Apply the [coverage gate](copernicus.md) before admission.
4. **Join climate.** Preserve native cell IDs, overlap areas, scenario and time bounds. Do not infer street temperatures from finer land grids. Keep unsupported C3S statistics in the benchmark lane. Block primary climate claims until an approved source passes comparison.
5. **Seal.** Compare expected and accepted task ID sets exactly, including scenario and partition. Equal counts can conceal a duplicate and a missing tile. Require one verified digest per key and a common manifest. Serialize the seal with receipt acceptance. Late conflicts create a review event against the sealed run.
6. **Solve.** Restore common eligibility across scenarios. Use the [frozen oracle](protocol.md) and record cost, IDs, objective, gap and tie rule. Revalidate any human amendment against the same constraints.

## Decision records

| ADR | Decision and rejected alternative | Cost, failure and verification |
| --- | --- | --- |
| 01 · Data locality | Keep a permitted, pinned extract for replay. Compare whole downloads and provider-side execution only where supported | Extracts may omit future halos. Record read extent, bytes, provider recipe and equivalence in E11. Test offline restoration in E12 |
| 02 · Work dispatch | Use a durable task table and leased workers at first. Defer a separate broker until contention is measured | Polling adds database load. Test expired leases, lost replies and duplicate attempts in E09. A later broker carries hints, with the table still authoritative |
| 03 · Compute | Separate tile workers from the global optimizer. Avoid solving partitions independently | Shared budget couples distant units. Compare with exhaustive small cases and full recomputation in E04 and E08 |
| 04 · Evidence | Store typed edges in relational tables and immutable payloads in object storage. Defer a dedicated graph engine | Cross-store commits need reconciliation. Measure traversal cost and missed impact in E02, then restore in E12 |
| 05 · Portability | Start with one local process and files, then use Compose for independent services. Defer a managed cluster | Local tests cannot establish distributed throughput or fault isolation. Measure E09–E11 before scaling |

## Deployment and operations

| Logical role | Container trial | Azure mapping for evaluation |
| --- | --- | --- |
| Controller and review API | One modular service, separate identities and endpoints | Container Apps or AKS with workload identities |
| Receipts, tasks, spatial index | PostgreSQL with PostGIS and transactional constraints | Azure Database for PostgreSQL, subject to extension checks |
| Payloads and extracts | Object store behind a narrow adapter, local files for control | Blob Storage with version and retention settings tested independently |
| Raster and climate computation | GDAL and Xarray workers, bounded parallelism | AKS Jobs or Azure Batch with separate compute pools |
| Optimizer | Dedicated process with pinned solver and thread count | Isolated job with a memory ceiling |

The mapping is conceptual. Verify conditional writes, retention, identity and restore semantics per backend. Prefer windowed reads for [COG](https://docs.ogc.org/is/21-026/21-026.html) only when actual files and endpoints support them. Preserve original NetCDF. Evaluate Zarr conversion only after measuring repeated read amplification.

Track oldest pending task in seconds, incomplete manifests, quarantines, receipt conflicts, stale leases, CPU seconds per verified portfolio and bytes transferred per scenario. Alert on any attempt to approve incomplete evidence. Keep high-cardinality run IDs in logs. Correlate metrics with the [experiment definitions](protocol.md#measurement-rules).

Back up the metadata snapshot with its object-version inventory. Restore into an isolated namespace, verify every dependency and rebuild derived indexes before reopening decisions. Missing bytes downgrade replay capability and block verified status. Record measured recovery time and the newest recoverable approval. Recovery objectives and production capacity remain open.
