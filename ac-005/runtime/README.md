# AC-005 · Partitioned scoring and crash recovery

[Case](../../AC-005.md) · [Frozen control](../control/README.md) · [Run record](local.json) · [Architecture](../architecture.md)

## Can partitioned scoring preserve a shared investment budget?

Four workers score independent units. One controller solves the entire budget. On the synthetic control, all 24 permutations of receipt insertion produced the same five decisions as the serial baseline. Two forced writer exits tested the difference between losing a write and losing its acknowledgment.

**Evidence class.** Local process experiment on December 23, 2026. Python 3.12.16 and SQLite 3.55.0. No Docker or Podman runtime was installed. Compose execution and image build remain unverified. No Copernicus asset was retrieved.

## Reproduce locally

From this directory in PowerShell or Bash with Python 3.12, run

```sh
python verify.py -v
python trial.py
```

[Verification](verify.py) compares the full run summary with the checked-in record. [Trial](trial.py) uses a fresh temporary database, launches four Python worker processes through a thread pool and intentionally stops two separate writer processes with exit codes 71 and 72. Do not interpret these expected child exits as service health signals. The parent fails on unexpected exits, baseline changes or incorrect retry outcomes. No live database is used.

## Container path for the same workload

With a local Docker Engine and Compose v2, run these commands from this directory.

```sh
docker compose config
docker compose build worker
python trial.py --compose
```

The [Compose service](compose.yaml) starts four disposable containers through separate run commands. Each returns one JSON payload on stdout. The controller, global solve and fault injection remain on the host. The [image](Dockerfile) includes only the worker, controller source for fingerprinting, scoring model and CSV. Worker networking is disabled at runtime. Building may require a base image download. The Python tag floats. Record the resolved image digest, platform, Python build and Compose version before comparing environments. Use an isolated Compose project when running simultaneous trials.

The Python files and CSV need LF endings on both sides. A mismatch in source bytes fails admission. The fingerprint identifies these four inputs only. It does not attest the image or bind a human approval. For a container run require mode compose, four receipts, identical partition counts, both retry outcomes and all five matching decision records. Preserve the resulting JSON separately from the local baseline.

## Method and observations

[Partitioning](worker.py) routes numeric unit IDs modulo four. This preserves project exclusivity within a unit. It simulates independent scoring after spatial preprocessing. It does not implement a raster partitioner. The synthetic rows require no clipping. Reject a clipped input in this trial. Before optimization, both paths compare every sorted (unit, project, cost, S1 score, S2 score) multiset with scoring of the entire serial input grouped afterward. This checks 1,220 tuples across 20 policy-partition pairs. Three negative tests change the score, cost or identity of an unselected candidate. The two paths share the scoring formula, so agreement alone cannot establish scientific validity. Compare selected IDs, cost, objective, scenario scores, hindsight maxima, eligibility count and clipping list with [expected.json](../control/expected.json).

| Probe | Observed locally | Interpretation |
| --- | --- | --- |
| Four partitions | 57, 63, 65 and 59 eligible projects | 244 projects enter one global optimization per policy |
| Writer exit before commit | Exit 71, retry inserted | Uncommitted receipt absent on reopening the database |
| Writer exit after commit | Exit 72, retry returned lookup | Commit survived the missing acknowledgment |
| Reverse deliveries and duplicates | Four final receipt keys | No duplicate contribution |
| All insertion orders | 24/24 matched all five decisions | In-memory permutation test with ordered reduction |
| Invalid input | Missing IDs, foreign manifests, conflicting payloads, wrong unit and missing policy detected | Conflicting payload retained separately and reduction blocked |

Ten runtime tests and eighteen control tests passed locally. A clean directory containing only the four files copied by the Dockerfile produced identical worker payloads for all four partitions. YAML parsing passed. Neither check substitutes for a container run.

## Boundaries

The controller buffers worker outputs and serializes receipt admission. The SQLite primary key applies to one run per database. Reduction starts only after all writers exit. It uses a trusted local input and compares against a frozen baseline. The trial does not implement concurrent sealing, worker authentication, production lease management, controller restart or persistent multi-run reconciliation. The crashes target the writer process, not the operating system or storage device. E09 is partially exercised. E10 and E11 remain open. No latency, scaling or cloud cost claim follows from these checks.
