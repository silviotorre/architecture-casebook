"""Synthetic AC-005 control. Run python verify.py -v to isolate any failed invariant.

Multiple-choice knapsack with two-scenario frontier pruning. Inputs are
integer points. Immutable tuples keep solver state independent of row order.
"""
import csv
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from random import Random

BUDGET = 10_000_000
HEADER = "unit,option,cost,exposure,vulnerability,heat1,heat2,response,eligible1,eligible2".split(",")


def generate(path, seed=5005, count=100):
    rng = Random(seed)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(HEADER)
        for i in range(count):
            exposure, vulnerability = rng.randint(25, 100), rng.randint(0, 100)
            h = rng.randint(40, 90)
            heat = h, min(100, h + rng.randint(0, 30))
            for option in ("trees", "depave", "shade"):
                writer.writerow([f"U{i:03}", option, rng.randint(1, 4)*1_000_000,
                                 exposure, vulnerability, *heat, rng.randint(15, 95),
                                 rng.randrange(10) != 0, rng.randrange(10) != 0])


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader) != HEADER:
            raise ValueError("schema")
        rows = []
        for unit, name, *values in reader:
            if len(values) != 8 or any(x not in ("True", "False") for x in values[-2:]):
                raise ValueError("fields")
            rows.append((unit, name, *map(int, values[:-2]), values[-2] == "True", values[-1] == "True"))
        return rows


def score(exposure, vulnerability, heat, response, policy, clips):
    def normalized(value):
        if type(value) is not int:
            raise ValueError("missing or noninteger point")
        if not 0 <= value <= 100:
            clips.append(value)
        return Decimal(max(0, min(value, 100))) / 100
    x, v, h, r = map(normalized, (exposure, vulnerability, heat, response))
    b = x * h * r
    e, high = b * v, b if h >= Decimal("0.8") else Decimal(0)
    value = {1: b, 2: e, 3: high, 4: b, 5: (5*b + 3*e + 2*high)/10}[policy]
    return int((10000 * value).to_integral_value(rounding=ROUND_HALF_UP))


def projects(rows, policy):
    clips, seen, options = [], set(), []
    for unit, name, cost, x, v, h1, h2, response, ok1, ok2 in rows:
        key = unit + ":" + name
        if key in seen or cost <= 0 or not unit or not name or ":" in unit:
            raise ValueError("identity or cost")
        seen.add(key)
        scores = [score(x, v, h, response, policy, clips) for h in (h1, h2)]
        if ok1 and ok2:
            options.append((unit, key, cost, *scores))
    return options, clips


def frontier(states):
    # At equal cost only strict improvement in BOTH scenarios always
    # beats a competitor. A one-axis tie can still win on project IDs.
    best = -1
    for (a, b), ids in sorted(states.items(), key=lambda item: (-item[0][0], item[0][1])):
        if b >= best:
            yield (a, b), ids
            best = b


def solve(options, robust=False, budget=BUDGET):
    """Return objective (regret for P4), cost, IDs, two scores and hindsight maxima."""
    groups = defaultdict(list)
    for unit, key, cost, a, b in options:
        groups[unit].append((key, cost, a, b))
    # Reverse prefix order means future choices prepend identical IDs
    # when comparing equal-score states with the same remaining choices.
    dp = {0: {(0, 0): ()}}
    for unit in sorted(groups, key=lambda u: u + ":", reverse=True):
        new = {cost: dict(states) for cost, states in dp.items()}
        for key, price, x, y in groups[unit]:
            for cost, states in dp.items():
                if cost + price > budget:
                    continue
                dest = new.setdefault(cost + price, {})
                for (a, b), ids in states.items():
                    pair, chosen = (a+x, b+y), (key,) + ids
                    dest[pair] = min(chosen, dest.get(pair, chosen))
        dp = {cost: dict(frontier(states)) for cost, states in new.items()}
    plans = [(cost, ids, a, b) for cost, states in dp.items() for (a,b), ids in states.items()]
    m, n = max(p[2] for p in plans), max(p[3] for p in plans)
    def rank(plan):
        cost, ids, a, b = plan
        return (max(m-a, n-b) if robust else -a-b, cost, ids)
    winner = min(plans, key=rank)
    return (rank(winner)[0] if robust else -rank(winner)[0], *winner, m, n)
