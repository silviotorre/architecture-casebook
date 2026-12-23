# ![Architecture Casebook — Silvio Torre](index.svg)

[01 Profile](https://github.com/silviotorre)  ·  [02 Publications](https://github.com/silviotorre/miniguide)  ·  **03 Architecture**

[Pattern catalogue](patterns/README.md) · [Run the experiments](#reproduce-the-checks)

## [AC-001 · Agent Harness Engineering](AC-001.md)

**Designing bounded autonomy for recurring AI agents**

A source accepts a request. Its owner withdraws access. The response arrives a moment later. Can it reach the model? Can a reviewer still see the draft?

The study follows that sequence through the gateway, the grant ledger and the review service. Three decisions cover authority, recovery and the limits of automated action.

[Decision records](AC-001.md#decision-records) · [Verification plan](AC-001.md#verification-plan) · [Python model](ac-001/verify.py)

## [AC-002 · Enterprise Integration](AC-002.md)

**Resilience and governance across heterogeneous cloud runtimes**

A correction is published before an older batch finishes. Which revision should researchers see? The experiment separates two decisions. A maximum protects the current catalogue. Retained identities allow the archive to recognise conflicting submissions long after publication.

[Decision records](AC-002.md#decision-records) · [Experiment](AC-002.md#experiment) · [Python model](ac-002-reference/verify.py)

## [AC-003 · Cloud-native observability](AC-003.md)

**Can operators still see progress while logging stalls?**

Loki stops responding for twelve seconds. Follow the telemetry through Alloy and check what Grafana can still show during the outage and after recovery.

[Results](ac-003/runtime/RESULTS.md) · [Run the lab](ac-003/runtime/README.md) · [Audit the evidence](ac-003/verify.py)

## [AC-004 · Delivery Governance and Separation of Duties](AC-004.md)

**Can a queued release outlive its approval?**

A reviewer loses production authority while a release waits in the queue. Compare a cached pipeline decision with a target that checks the grant again before committing the change. Follow the same controls through emergency deployment and rollback.

[Decision records](AC-004.md#decision-records) · [Experiment](AC-004.md#experiment) · [Production gate](ac-004/delivery.py)

## [AC-005 · Research Decision Support System](AC-005.md)

**Can a local correction change investments across town?**

In a synthetic scenario with a hypothetical €10 million heat adaptation budget, correcting one exposure value replaces a tree project with two investments elsewhere. Trace the choice from the scientific inputs to the shared budget, then test recovery after a writer crash.

[Decision records](AC-005.md#decision-records) · [Synthetic control](ac-005/control/README.md) · [Recovery trial](ac-005/runtime/README.md)

## Reproduce the checks

From the repository root, run both commands with Python 3.12. The models use synthetic data and the standard library. The second suite creates disposable SQLite databases.

```sh
python ac-001/verify.py -v
python ac-002-reference/verify.py -v
```

Expect seven agent tests and fourteen archive tests. Both models rely on local serialisation. See the [patterns](patterns/README.md) for what carries over to a distributed design and what remains to be tested.

Run `python ac-003/verify.py -v` separately to audit the recorded runtime observations offline.

For AC-004, run the two commands below from the same directory. Expect 10 policy tests and 21 transactional tests. Only the Python standard library is needed.

```sh
python ac-004/verify.py -v
python ac-004/experiment.py -v
```

For AC-005, run the 18 control and 10 runtime tests locally with Python 3.12. The second suite starts local processes and deliberately interrupts two SQLite writers in a temporary directory.

```sh
python ac-005/control/verify.py -v
python ac-005/runtime/verify.py -v
```

The CI job below covers AC-001 and AC-002 only.

### Reproduce the figures

Use a disposable checkout with no local edits. These commands remove both tracked SVGs before regeneration so a missing output fails the comparison even if the generator exits successfully.

```sh
set -e
git ls-files --error-unmatch ac-002-reference/authority.svg ac-002-reference/recovery.svg
rm -- ac-002-reference/authority.svg ac-002-reference/recovery.svg
python ac-002-reference/figures.py
git diff --exit-code HEAD -- ac-002-reference/authority.svg ac-002-reference/recovery.svg
```

[Casebook reproducibility](.github/workflows/reproducibility.yml) runs both suites and checks the figures in one job on pull requests into `main` and pushes to `main` that touch either model directory or the workflow. Documentation-only changes outside those paths skip the job. A manual run is also available.
