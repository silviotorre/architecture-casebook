"""Pure partition worker. Use python worker.py 0 for the first JSON envelope."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
CONTROL = ROOT.parent / "control"
sys.path.insert(0, str(CONTROL))
from model import projects, read

COUNT = 4


def fingerprint():
    """Bind data, scoring code, partitioning and reduction to one execution."""
    digest = hashlib.sha256()
    for path in (CONTROL/"model.py", CONTROL/"units.csv", ROOT/"worker.py", ROOT/"trial.py"):
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def partition(key):
    if key not in range(COUNT):
        raise ValueError("unexpected partition")
    stamp = fingerprint()
    rows = [r for r in read(CONTROL/"units.csv") if int(r[0][1:]) % COUNT == key]
    scores = {}
    for policy in range(1, 6):
        options, clips = projects(rows, policy)
        if clips:
            raise ValueError("unexpected clipping")
        scores[str(policy)] = options
    return dict(manifest=stamp, key=key, scores=scores)


if __name__ == "__main__":
    print(json.dumps(partition(int(sys.argv[1])), sort_keys=True))
