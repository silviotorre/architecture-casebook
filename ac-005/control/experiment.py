"""Produce a deterministic decision record. Debug with python verify.py -v."""
import hashlib
import json
from pathlib import Path
from model import BUDGET, projects, read, solve

ROOT = Path(__file__).resolve().parent


def record(path=ROOT / "units.csv"):
    rows = read(path)
    decisions = {}
    for policy in range(1, 6):
        options, clips = projects(rows, policy)
        objective, cost, ids, s1, s2, m1, m2 = solve(options, policy == 4)
        decisions[f"P{policy}"] = dict(eligible=len(options), clips=clips, objective=objective,
                                        cost=cost, ids=list(ids), scores=[s1,s2], maxima=[m1,m2])
    return dict(budget=BUDGET, seed=5005, scenarios=["S1","S2"], decisions=decisions,
                sources={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in (path, ROOT/"model.py", ROOT/"experiment.py")})


def replay(root):
    # Use the caller's trusted local code only. Never execute supplied packages.
    saved = json.loads((root / "expected.json").read_text())
    for name in ("units.csv", "model.py", "experiment.py"):
        target = root / name
        if not target.is_file() or hashlib.sha256(target.read_bytes()).hexdigest() != saved["sources"][name]:
            return False
    return saved == record(root / "units.csv")


if __name__ == "__main__":
    print(json.dumps(record(), indent=2, sort_keys=True))
