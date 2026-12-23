"""Scatter-gather trial with transactional inbox and crash injection.

Run python trial.py locally or python trial.py --compose after building.
Use python verify.py -v for isolated boundary checks. No external data.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

from worker import CONTROL, COUNT, ROOT, fingerprint
from model import projects, read, solve


def dispatch(key, compose):
    command = (["docker", "compose", "run", "--rm", "--no-deps", "-T", "worker"]
               if compose else [sys.executable, "worker.py"])
    payload = subprocess.check_output(command + [str(key)], cwd=ROOT, timeout=180)
    envelope = json.loads(payload)
    if envelope["key"] != key:
        raise ValueError("wrong partition")
    return envelope


def connect(path):
    db = sqlite3.connect(path, isolation_level=None)
    db.execute("CREATE TABLE IF NOT EXISTS receipts (id INTEGER PRIMARY KEY, payload TEXT NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS conflicts (id INTEGER, payload TEXT, PRIMARY KEY(id,payload))")
    return db


def accept(db, envelope, fault=None):
    key = envelope["key"]
    if type(key) is not int or key not in range(COUNT) or envelope["manifest"] != fingerprint():
        raise ValueError("foreign receipt")
    payload = json.dumps(envelope, sort_keys=True, separators=(",", ":"))
    db.execute("BEGIN IMMEDIATE")
    try:
        prior = db.execute("SELECT payload FROM receipts WHERE id=?", (key,)).fetchone()
        if prior and prior[0] != payload:
            db.execute("INSERT OR IGNORE INTO conflicts VALUES (?,?)", (key, payload))
            db.commit()
            raise ValueError("conflicting payload")
        if not prior:
            db.execute("INSERT INTO receipts VALUES (?,?)", (key, payload))
        if fault == "before":
            os._exit(71)
        db.commit()
    except Exception:
        db.rollback()
        raise
    if fault == "after":
        os._exit(72)
    return "lookup" if prior else "insert"


def serial_oracle():
    """Score the entire input once per policy before grouping by destination."""
    source = read(CONTROL/"units.csv")
    expected = {}
    for policy in range(1, 6):
        options, clips = projects(source, policy)
        if clips:
            raise ValueError("unexpected serial clipping")
        for key in range(COUNT):
            expected[key, str(policy)] = sorted(
                row for row in options if int(row[0][1:]) % COUNT == key)
    return expected


def reduce_all(db):
    # The controller closes admission before reduction. All writers have exited.
    if db.execute("SELECT 1 FROM conflicts LIMIT 1").fetchone():
        raise ValueError("quarantined conflict")
    rows = db.execute("SELECT id,payload FROM receipts ORDER BY id").fetchall()
    if [k for k,_ in rows] != list(range(COUNT)):
        raise ValueError("incomplete set")
    expected = serial_oracle()
    inputs = {str(i): [] for i in range(1,6)}
    for key, raw in rows:
        event = json.loads(raw)
        if event["key"] != key or event["manifest"] != fingerprint() or event["scores"].keys() != inputs.keys():
            raise ValueError("mixed manifest or policy set")
        for policy, options in event["scores"].items():
            if any(int(row[0][1:]) % COUNT != key for row in options):
                raise ValueError("wrong unit")
            # Compare the complete multiset, including unselected projects.
            if any(len(row) != 5 or any(type(x) is not int for x in row[2:]) for row in options):
                raise ValueError("invalid score tuple")
            if sorted(map(tuple, options)) != expected[key, policy]:
                raise ValueError(f"serial mismatch in partition {key}, policy {policy}")
            inputs[policy].extend(options)
    decisions = {}
    for policy, options in inputs.items():
        if len(set(p[1] for p in options)) != len(options):
            raise ValueError("duplicate project")
        value, cost, ids, a, b, m, n = solve(options, policy == "4")
        decisions["P"+policy] = dict(eligible=len(options), clips=[], objective=value,
                                       cost=cost, ids=list(ids), scores=[a,b], maxima=[m,n])
    return decisions


def require(condition, label):
    if not condition:
        raise RuntimeError(label)


def run(compose=False):
    with ThreadPoolExecutor(COUNT) as pool:
        futures = [pool.submit(dispatch, k, compose) for k in range(COUNT)]
        events = [f.result() for f in futures]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)/"ledger.db"
        # Kill a dedicated writer before commit and after commit before its reply.
        outcomes = []
        for key, point, code, expected in [(0,"before",71,"insert"),(1,"after",72,"lookup")]:
            child = subprocess.run([sys.executable, "trial.py", "--inject", point, str(path)],
                                   cwd=ROOT, input=json.dumps(events[key]), text=True, timeout=30)
            require(child.returncode == code, "unexpected crash boundary")
            db = connect(path)
            try:
                status = accept(db, events[key])
                require(status == expected, "recovery mismatch")
                outcomes.append([point, child.returncode, status])
            finally:
                db.close()
        db = connect(path)
        try:
            for key in [3, 2, 1, 0]:
                require(accept(db,events[key]) == ("insert" if key >= 2 else "lookup"), "retry")
            decisions = reduce_all(db)
            frozen = json.loads((CONTROL/"expected.json").read_text())
            require(decisions == frozen["decisions"], "baseline divergence")
            return dict(mode="compose" if compose else "local", manifest=fingerprint(),
                        receipts=db.execute("SELECT COUNT(*) FROM receipts").fetchone()[0],
                        faults=outcomes, policies_matched=sorted(decisions),
                        eligible_by_partition=[len(e["scores"]["1"]) for e in events])
        finally:
            db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--compose", action="store_true")
    parser.add_argument("--inject", nargs=2, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.inject:
        point, target = args.inject
        accept(connect(target), json.load(sys.stdin), point)
    else:
        print(json.dumps(run(args.compose), sort_keys=True, indent=2))
