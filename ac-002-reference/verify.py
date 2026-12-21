"""Transactional inbox and monotonic projection for synthetic archive snapshots.

Run python verify.py -v. For a trace, enable db.set_trace_callback(print)
inside publish. Only use the disposable databases created by these tests.
"""
import itertools
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import threading
import unittest


def publish(path, archive, revision, manifest, *, fail=None):
    """Both adapters submit the same immutable manifest ID per revision."""
    # Validate before SQLite can coerce identifiers or overflow an INTEGER.
    if (type(revision) is not int or not 1 <= revision <= 2**63 - 1
            or any(type(x) is not str or not x.strip() or x != x.strip()
                   for x in (archive, manifest))):
        raise ValueError("invalid snapshot")
    with closing(sqlite3.connect(path, timeout=5)) as db:
        with db:
            db.execute("BEGIN IMMEDIATE")
            prior = db.execute(
                "SELECT manifest FROM inbox WHERE archive=? AND revision=?",
                (archive, revision),
            ).fetchone()
            if prior:
                return "duplicate" if prior[0] == manifest else "conflict"
            db.execute("INSERT INTO inbox VALUES (?, ?, ?)", (archive, revision, manifest))
            if fail == "before_pointer":
                raise RuntimeError("interrupted transaction")
            changed = db.execute(
                """INSERT INTO current VALUES (?, ?)
                   ON CONFLICT(archive) DO UPDATE SET revision=excluded.revision
                   WHERE excluded.revision > current.revision""",
                (archive, revision),
            ).rowcount
        if fail == "after_commit":
            raise TimeoutError("reply lost")
        return "advanced" if changed else "stale"


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "archive.db"
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript("""
                CREATE TABLE inbox(archive TEXT, revision INTEGER, manifest TEXT,
                                   PRIMARY KEY(archive, revision));
                CREATE TABLE current(archive TEXT PRIMARY KEY, revision INTEGER);
            """)

    def state(self, archive="sky"):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute(
                """SELECT (SELECT revision FROM current WHERE archive=?),
                          count(*) FROM inbox WHERE archive=?""",
                (archive, archive),
            ).fetchone()

    def test_orders(self):
        # Exhaust every distinct order of three snapshots and one replay.
        orders = set(itertools.permutations([1, 2, 2, 3]))
        self.assertEqual(len(orders), 12)
        for index, order in enumerate(sorted(orders)):
            key = str(index)
            seen = set()
            for rev in order:
                expected = ("duplicate" if rev in seen else
                            "advanced" if rev > max(seen, default=0) else "stale")
                self.assertEqual(publish(self.path, key, rev, str(rev)), expected)
                seen.add(rev)
                self.assertEqual(self.state(key), (max(seen), len(seen)))

    def test_interruption(self):
        with self.assertRaises(RuntimeError):
            publish(self.path, "sky", 2, "b", fail="before_pointer")
        self.assertEqual(self.state(), (None, 0))
        self.assertEqual(publish(self.path, "sky", 2, "b"), "advanced")

    def test_reply_loss(self):
        with self.assertRaises(TimeoutError):
            publish(self.path, "sky", 2, "b", fail="after_commit")
        self.assertEqual(self.state(), (2, 1))
        self.assertEqual(publish(self.path, "sky", 2, "b"), "duplicate")
        self.assertEqual(self.state(), (2, 1))

    def test_conflict_after_newer_snapshot(self):
        for rev in (1, 2):
            publish(self.path, "sky", rev, str(rev))
        self.assertEqual(publish(self.path, "sky", 1, "other"), "conflict")
        self.assertEqual(publish(self.path, "sky", 1, "1"), "duplicate")
        self.assertEqual(self.state(), (2, 2))

    def test_concurrent_replay(self):
        gate = threading.Barrier(2, timeout=5)

        def deliver(_):
            gate.wait()
            return publish(self.path, "sky", 1, "a")

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(pool.map(deliver, range(2)), ["advanced", "duplicate"])
        self.assertEqual(self.state(), (1, 1))

    def test_archive_isolation(self):
        publish(self.path, "sky", 7, "x")
        publish(self.path, "moon", 1, "y")
        self.assertEqual(self.state(), (7, 1))
        self.assertEqual(self.state("moon"), (1, 1))

    def test_invalid_revision(self):
        for rev in [0, -1, True, 1.5]:
            with self.assertRaises(ValueError):
                publish(self.path, "sky", rev, "x")
        self.assertEqual(self.state(), (None, 0))

    def test_lost_reply_with_interleaved_backfill(self):
        # Figure 02 combines an ambiguous commit with out-of-order delivery.
        with self.assertRaises(TimeoutError):
            publish(self.path, "sky", 42, "corrected", fail="after_commit")
        self.assertEqual(publish(self.path, "sky", 41, "old"), "stale")
        self.assertEqual(publish(self.path, "sky", 42, "corrected"), "duplicate")
        self.assertEqual(self.state(), (42, 2))

    def test_history_loss_counterexample(self):
        # Inject history loss only in this disposable database.
        publish(self.path, "sky", 41, "original")
        publish(self.path, "sky", 42, "current")
        self.assertEqual(publish(self.path, "sky", 41, "changed"), "conflict")
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DELETE FROM inbox WHERE archive=? AND revision=?", ("sky", 41))
        self.assertEqual(publish(self.path, "sky", 41, "changed"), "stale")
        self.assertEqual(self.state(), (42, 2))

    def test_control_last_arrival_wins(self):
        orders = set(itertools.permutations([1, 2, 2, 3]))
        self.assertEqual(sum(order[-1] != max(order) for order in orders), 9)


    def test_contract_limits(self):
        for args in [(1, 1, "m"), ("sky", 1, b"x"), (" sky", 1, "x"),
                     ("sky", 1, " "), ("sky", 2**63, "m")]:
            with self.assertRaises(ValueError):
                publish(self.path, *args)
        self.assertEqual(self.state(), (None, 0))
        self.assertEqual(publish(self.path, "sky", 2**63 - 1, "m"), "advanced")

    def test_concurrent_revisions(self):
        # Both lock orders are legal. Only the newer submission must advance.
        gate = threading.Barrier(2, timeout=5)

        def deliver(revision):
            gate.wait()
            return publish(self.path, "sky", revision, str(revision))

        with ThreadPoolExecutor(max_workers=2) as pool:
            older, newer = pool.map(deliver, [41, 42])
        self.assertIn(older, ("advanced", "stale"))
        self.assertEqual(newer, "advanced")
        self.assertEqual(self.state(), (42, 2))

    def test_competing_manifests(self):
        # Deterministic rejection of the loser cannot establish scientific truth.
        gate = threading.Barrier(2, timeout=5)

        def deliver(name):
            gate.wait()
            return publish(self.path, "sky", 42, name)

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(deliver, ["a", "b"]))
        self.assertCountEqual(results, ["advanced", "conflict"])
        for name, result in zip(["a", "b"], results):
            self.assertEqual(publish(self.path, "sky", 42, name),
                             "duplicate" if result == "advanced" else "conflict")
        self.assertEqual(self.state(), (42, 1))

    def test_transient_regression(self):
        # A fresh final state can conceal an earlier regression.
        orders = set(itertools.permutations([1, 2, 2, 3]))
        regressed = {o for o in orders if any(a > b for a, b in zip(o, o[1:]))}
        self.assertEqual(len(regressed), 11)
        self.assertEqual(sum(o[-1] == 3 for o in regressed), 2)


if __name__ == "__main__":
    unittest.main()
