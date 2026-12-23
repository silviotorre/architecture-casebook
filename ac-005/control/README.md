# AC-005 · Synthetic investment control

[Case](../../AC-005.md) · [Protocol](../protocol.md) · [Reference architecture](../architecture.md) · [Decision record](expected.json)

**Question.** Can a local correction change investments elsewhere under one budget? In the synthetic P1 run, correcting exposure for U011 removed its tree project and admitted depaving in U058 and shade in U062. Only one input unit changed. The shared budget coupled all three choices.

## Reproduce

From this directory use Python 3.12 with the standard library. The commands work in PowerShell and Bash. No account, external data, network or installation is required.

```sh
python verify.py -v
python experiment.py
python contrasts.py
```

[Tests](verify.py) regenerate [the input](units.csv) in a temporary directory, compare a fresh calculation with the checked-in record and exercise failures. [Experiment](experiment.py) prints JSON to standard output. [Contrasts](contrasts.py) prints the [eight selections](contrasts.txt). Preserve LF endings for byte checks. Inspect differences before editing a baseline. Evidence assumes a trusted repository revision. Digests detect byte changes and do not authenticate the publisher.

## Measured locally on December 23, 2026

Python 3.12.16. All 18 test methods passed. A separate local process with only the input, model and experiment in a fresh directory produced byte-identical JSON on the same host. The record pins those three files. It does not certify the operating system, solver independence or future environment availability.

[Generator and optimizer](model.py) use seed 5005. Each of 100 units has three mutually exclusive options. Exposure, vulnerability and moderate heat are uniform integers in 25–100, 0–100 and 40–90 respectively. Extreme heat adds 0–30 capped at 100. Costs are €1–4 million in integer millions. Response is 15–95. Each scenario eligibility flag uses a separate draw with a 90% admission probability. Both flags were true for 244 of 300 projects. No point clipping was required during scoring. These inputs are artificial and carry no empirical Naples interpretation.

All five selected nine projects at €10 million. Agreement is the size of the selected intersection divided by the selected union with P1.

| Policy | S1 points | S2 points | Objective | Agreement with P1 |
| --- | ---: | ---: | ---: | ---: |
| P1 total benefit | 47,559 | 56,481 | 104,040 | 9/9 |
| P2 equity | 33,885 | 41,136 | 75,021 | 5/13 |
| P3 high risk | 39,950 | 52,810 | 92,760 | 7/11 |
| P4 robust | 47,559 | 56,481 | 159 | 9/9 |
| P5 blend | 39,821 | 49,122 | 88,943 | 8/10 |

P4 minimizes the larger shortfall against P1 hindsight maxima of 47,718 and 56,490. Those gaps are 159 and 9. P1 and P4 selected identical IDs here. The other objectives maximize sums on their own policy scales. Comparing their objective magnitudes would be misleading.

## Exact choice and checks

The dynamic program processes one unit at a time. At each spend keep the option to abstain and each affordable alternative. Collapse identical score pairs to the smallest ID tuple. Process unit prefixes in reverse lexical order so future choices prepend the same prefix to both tied states. Discard a state only when another at that spend strictly improves both scores. This conservative frontier may grow rapidly for finer budgets or additional scenarios.

The independent enumeration loop evaluates every feasible combination for 100 seeded four-unit fixtures in sum and minimax modes. All 200 comparisons matched including IDs, spend, both scores and maxima. This checks the search over supplied integer scores. Separate examples check the threshold, clipping, rounding, changed eligibility and ties. No exhaustive enumeration of the 100-unit case was attempted.

## E06 paired changes

The three columns in each run key are data, model and policy. D2 sets exposure to zero in U011. M2 halves the response of every depaving project with half-up rounding. P2 applies the equity weight. Hold costs, IDs and eligibility fixed. Under M1/P1 the data correction changes nine selections to ten. Under M2/P1 it replaces U011 trees with U038 shade, retaining nine. This interaction belongs to the synthetic input.

## Review counterexamples and limits

| Scope | Exercised here | Still open |
| --- | --- | --- |
| E01, E03, E12 | Pinned local replay, changed input and missing model | Full dependency graph, human evidence and independent runtime restoration |
| E02 | Equal-time partial interval overlay, eligibility expansion and reversal | Spatial index, polygon crosswalk and provider revisions |
| E04–E06 | Ties, threshold, common eligibility, two synthetic futures and eight paired runs | Supported projection source and domain calibration |
| E07, E08 | Two radius-one sums across a cut fail with one halo cell. Two cells match the untiled result at all seven cuts | Raster reprojection, general DAG invalidation and performance |
| E09, E12 | [Sequential model](evidence.py) of tombstones, stale generations, read-only retries, conflicts and approval ordering | Durable transactions, concurrent workers, real deletion and recovery |
| E10, E11 | No measurements | Retention economics and transfer benchmarks |

Ledger operations assume serialized transitions, validated identities and caller-supplied trust and lease facts. The model covers one recommendation. No distributed guarantees, administrative boundaries, Copernicus asset coverage or scientific validity are inferred.

## Review boundaries

Each credible conflicting object version holds its own bytes until an authorized disposition releases that specific reference. Release preserves the conflict history and does not clear approval. The temporal lookup rejects different values tied at the latest visible stamp for the queried instant. It does not validate unrelated intervals. E06 checks the complete LF artifact and both P1 swaps.
