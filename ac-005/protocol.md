# AC-005 · Research protocol

[Case](../AC-005.md) · [Data admission](copernicus.md) · Experimental design, December 23, 2026

See the [control results](control/README.md) and [recovery trial](runtime/README.md) for the subset executed locally. The matrix below describes the full research plan.

## What the evidence can support

- [Naples surface heat and population study](https://www.mdpi.com/2072-4292/17/19/3306). Local precedent for combining surface heat and population information. Keep land surface temperature separate from 2 m air temperature. Neither establishes the causal cooling benefit of an intervention.
- [IPCC AR6 WGII, Chapter 17](https://www.ipcc.ch/report/ar6/wg2/downloads/report/IPCC_AR6_WGII_Chapter17.pdf). Stress-test plans across plausible futures. Treat scenario frequency as a property of the test set. Assign no probability to an emissions pathway.
- [Sandve et al., 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3812051/). Preserve executable steps, software versions and intermediates needed to investigate differences. Record solver settings and random seeds.
- [OGC STAC 1.1.0](https://www.ogc.org/standards/stac/) describes source assets. [W3C PROV-DM](https://www.w3.org/TR/prov-dm/) connects entities, activities and responsible agents. Evaluate [Workflow Run RO-Crate](https://www.researchobject.org/workflow-run-crate/profiles/) for portable run evidence. Pin the export profile and validate a round trip before claiming interoperability.

This targeted review motivates a design. It does not validate intervention coefficients, establish novelty or demonstrate standards compliance.

## Control and comparison

Use 100 synthetic planning units with three exclusive options per unit (tree planting, depaving and shade), plus the option to abstain. A €10 million capital cap applies once. Use fixed integer euro costs, integer utility points and unique project IDs. Publish a seeded generator and input file before testing. In the first control, keep geography, costs, social assumptions and candidate IDs fixed across futures. Real geospatial inputs require a separate run class.

For each project and scenario, model a dimensionless benefit from exposed population, normalized heat pressure and an assumed intervention response. Use fixed reference bounds, record clipping and declare every synthetic coefficient. Treat vulnerability as a separate equity weight. Avoid counting canopy deficit twice in both pressure and response. Disallow overlapping benefits in the control. If interactions are introduced, version the joint utility model.

Maximize the sum of selected project utilities subject to the budget, eligibility and exclusivity. Compare total benefit, vulnerability-weighted benefit, high-risk-area benefit, minimum worst-case regret and a predeclared weighted blend. Use identical units within each regret comparison. For scenario s, regret equals the best feasible utility for s minus the tested portfolio's utility for s. Compute the maximum over the same scenario set. Report bounds if optimality is unproven.

Break exact ties by lower cost, then lexicographically smallest sorted project ID list. Archive time limit, solver build, seed, thread count, termination, bound and gap. Compare small cases with exhaustive enumeration. Keep human overrides and reasons separate from machine replay.

**Hand-checkable fixture.** Take two distant units A and B, one €6 million option each, a €10 million cap and scores 51 and 50. Only A is selected. Correct A to 49 and B wins with unchanged local inputs. At 50 the tie rule picks A. This is a designed counterexample to local-only selection. No solver has been run.

## Frozen synthetic oracle for E04–E06

Use scenarios S1 and S2 (synthetic moderate and extreme heat). Keep the same feasible set in both. Require eligibility in both scenarios, otherwise exclude the project from both benchmarks and choices. A change to eligibility creates a new comparison with recomputed benchmarks. For each policy freeze one portfolio before evaluating both futures. Scenario-specific maxima are hindsight benchmarks only. Never pool regret across policies.

Normalize each synthetic input (exposure, heat, response, vulnerability) in points by clipping to [0,100] and dividing by 100. Flag every clip and reject missing values. For each project let B be exposure × heat × response, E = B × vulnerability and H = B when heat is at least 0.8, otherwise zero. Use exact decimal arithmetic and round each final project score times 10,000 half up to integer points. P1 uses B, P2 uses E as a separately versioned equity weight with no eligibility change, P3 uses H and P5 uses 0.5 B + 0.3 E + 0.2 H. Maximize the equal-weight sum over both scenarios for these four policies. P4 minimizes maximum regret in P1 points per scenario. Resolve ties by the declared cost and ID rules.

**Exhaustive P4 fixture in final points.** With the same €6 million costs and €10 million cap, A scores (51,49) and B (49,51). Enumerate abstention, A and B. The pair exceeds budget. Maxima are (51,51), worst regrets are 51, 2 and 2, so choose A by ID. If A loses eligibility in S2, only abstention and B remain. Maxima become (49,51) and B has zero regret. Verified abstention is a valid optimum. Proven infeasibility and termination without a solution are distinct failures with undefined agreement and regret, counted in replay attempts. A feasible incumbent without proof gets bounds only.

## E02 discovery before reuse

For a provider correction keep the jurisdiction fixed. For an administrative change version the jurisdiction itself and rebuild the candidate universe. In both cases intersect the union of old and new footprints with old and new units, including masks, buffers and recorded no-match predicates. Inspect additions, removals and changed coverage before following recorded edges and global constraints. A complete old graph cannot discover a new intersection by itself.

**Expansion fixture.** A scores 51. A previously masked B becomes eligible at 52 under expanded coverage, displacing A at the same costs. Reverse the change to test removal. Repeat with B entering via annexation instead. Compare full discovery and a fresh global solve against selective processing. Use stable IDs or a versioned split/merge crosswalk to common atomic footprints paired with intervention types. Report changes over the union of old and new eligible keys, including entries and exits. Selection Jaccard uses the selected union only. Unmapped units block comparison and trigger full review.

## Experiment matrix

| ID | Intervention and control | Primary check |
| --- | --- | --- |
| E01 | Advance live data, model and policy, then replay pinned versions | Compare exact recommended IDs, feasibility and scores with the original |
| E02 | Revise one tile or boundary, include one unrelated decision | Compare flagged records with known dependency sets and actual changes from a full run, separately |
| E03 | Deprecate a source, then remove retained model bytes or a lineage edge | Retained evidence can still work. Missing dependencies must prevent verified replay |
| E04 | Perturb scores around ties and swap solver order | Separate equal objective, equal IDs and compliance using the small oracle |
| E05 | Vary available climate pathways and time labels | Report per-project selection frequency and worst-case regret |
| E06 | Cross two data editions, two model versions and two policies | Run all eight combinations at fixed budget. Compare paired changes and interactions |
| E07 | Vary 100, 250, 500 and 1,000 m grids, then shift origins at fixed scale | Hold project footprints constant. Map results to common IDs before comparison |
| E08 | Compare full rebuild, tile cache and dependency-based reuse | Include distant displacement, global normalization and ties. Count missed changes and CPU saved |
| E09 | Interrupt a worker and drop a completion event. Retry the same key with equal then conflicting bytes and vary extract scope | Expect replay, quarantine preserving original, then distinct scoped receipt. Require one committed result per logical run and no partial approvals |
| E10 | Compare references, extracts and complete snapshots over a fixed retention horizon | Report byte-months, restoration success and cost under named price assumptions |
| E11 | Compare full transfer, windowed reads and supported remote processing | Match extent and transformations, count transferred bytes and verify outputs first |
| E12 | Restore the export offline in a clean environment | Check completeness, launch, numeric tolerance, selection and rationale retrieval separately |

## Measurement rules

- Count all requested historical decisions, including unavailable dependencies. Report execution completion and verified decision replay separately as counts over this denominator. Require complete mandatory lineage, successful execution, declared numeric tolerance, feasible selection and exact IDs for verified replay. A reproducible decision can still be scientifically invalid.
- Record maximum absolute score drift in points. Integer controls require zero drift. Freeze floating tolerances by variable before real runs. Report intersection over union of project IDs, defining two empty feasible sets as agreement 1. Report objective differences within the same policy only.
- For E02 distinguish exposure to a changed input from an actual selection change. For each label report true positives over flagged records and true positives over known positives. Undefined rates are N/A. A missing edge must trigger expanded review.
- Use one warm-up and five paired measured runs per performance condition, reporting raw values, median and range. Separate cold and warm caches. Pin machine, concurrency, dataset, software and network conditions. Measure recovery seconds from fault injection to validated commit. CPU savings equal one minus reused-run CPU seconds divided by full-run CPU seconds at identical output. Record negative savings.
- Divide total retention and replay cost in euros by verified replays over the same workload and horizon. Report zero successes as undefined alongside costs and failures. Separate measured consumption from estimates. No energy claim without instrumentation.

**Decision gate.** A single missed changed portfolio rejects selective reuse for that dependency class. Zero misses in fixtures justify further testing only. Until a safe bound is established, reuse scientific intermediates and solve the portfolio globally. Validate local intervention effectiveness separately before any planning use.
