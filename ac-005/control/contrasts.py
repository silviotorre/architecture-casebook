"""E06 paired contrasts. Run python contrasts.py for auditable selected IDs."""
import itertools
from decimal import Decimal
from experiment import ROOT
from model import read, solve, projects


def contrasts():
    original = read(ROOT / "units.csv")
    runs = {}
    for data, model, policy in itertools.product((1,2), repeat=3):
        rows = []
        for unit, name, cost, x, v, h1, h2, response, a, b in original:
            # One exposure correction and a separate depaving-response assumption.
            if data == 2 and unit == "U011":
                x = 0
            if model == 2 and name == "depave":
                response = Decimal(response) / 2
                response = int(response.to_integral_value(rounding="ROUND_HALF_UP"))
            rows.append((unit,name,cost,x,v,h1,h2,response,a,b))
        options, clips = projects(rows,policy)
        if clips or len(options) != 244:
            raise ValueError("unexpected eligibility or range")
        runs[data,model,policy] = solve(options)[2]
    return runs


def serialize(runs):
    """Stable E06 key order and LF endings for the complete selection history."""
    return "".join(f"{key} {' '.join(runs[key])}\n" for key in sorted(runs))


if __name__ == "__main__":
    print(serialize(contrasts()), end="")
