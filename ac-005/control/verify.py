"""Run python verify.py -v. Every fixture is synthetic and offline."""
import itertools
import random
import shutil
import tempfile
import unittest
from pathlib import Path

from model import generate, projects, score, solve, read
from experiment import ROOT, replay
from evidence import Ledger, as_known, focal, tiled


def exhaustive(groups, cap, robust):
    plans = []
    for choices in itertools.product(*[[None] + group for group in groups]):
        chosen = [p for p in choices if p]
        cost = sum(p[2] for p in chosen)
        if cost <= cap:
            plans.append((cost, tuple(sorted(p[1] for p in chosen)),
                          sum(p[3] for p in chosen), sum(p[4] for p in chosen)))
    m, n = max(p[2] for p in plans), max(p[3] for p in plans)
    ranked = [(max(m-a,n-b) if robust else -(a+b), c, ids, a, b) for c, ids, a, b in plans]
    result = min(ranked)
    return (abs(result[0]), *result[1:], m, n)


class Decisions(unittest.TestCase):
    def test_seed_and_frozen_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"units.csv"
            generate(p)
            self.assertEqual(p.read_bytes(), (ROOT/p.name).read_bytes())
        self.assertTrue(replay(ROOT))

    def test_clean_copy_missing_and_modified(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            for name in ("model.py", "experiment.py", "units.csv", "expected.json"):
                shutil.copy(ROOT/name, dest)
            self.assertTrue(replay(dest))
            (dest/"units.csv").write_bytes(b"changed")
            self.assertFalse(replay(dest))
            shutil.copy(ROOT/"units.csv", dest)
            (dest/"model.py").unlink()
            self.assertFalse(replay(dest))

    def test_full_constraints_and_order(self):
        rows = read(ROOT/"units.csv")
        self.assertEqual(len(rows), 300)
        for policy in range(1,6):
            options, clips = projects(rows, policy)
            self.assertEqual((len(options), clips), (244, []))
            result = solve(options, policy == 4)
            self.assertEqual(result, solve(reversed(options), policy == 4))
            _, cost, ids, *_ = result
            selected = [p for p in options if p[1] in ids]
            self.assertEqual(len({p[0] for p in selected}), len(ids))
            self.assertEqual(sum(p[2] for p in selected), cost)
            self.assertLessEqual(cost, 10_000_000)

    def test_small_exhaustive(self):
        rng = random.Random(21)
        for case in range(100):
            groups = [[(str(i), f"{i}:{j}", rng.randint(1,4), rng.randrange(6), rng.randrange(6))
                       for j in range(3)] for i in range(4)]
            for robust in [False, True]:
                with self.subTest(case=case, robust=robust):
                    self.assertEqual(solve(sum(groups, []), robust, 6), exhaustive(groups,6,robust))

    def test_tie_and_eligibility(self):
        a,b = ("A","A:1",6,51,49), ("B","B:1",6,49,51)
        self.assertEqual(solve([a,b],True,10)[:3], (2,6,("A:1",)))
        self.assertEqual(solve([b],True,10)[:3], (0,6,("B:1",)))
        rows = [("A","1",6,90,90,80,80,90,True,False)]
        self.assertEqual(projects(rows,4)[0], [])
        self.assertEqual(solve([],True,10)[:3], (0,0,()))

    def test_policy_points(self):
        clips = []
        self.assertEqual(score(100,50,79,100,3,clips),0)
        self.assertEqual(score(100,50,80,100,3,clips),8000)
        self.assertEqual(score(100,50,80,100,5,clips),6800)
        self.assertEqual(score(1,100,5,10,1,clips),1)
        self.assertEqual(score(110,0,100,100,1,clips),10000)
        self.assertEqual(clips,[110])
        with self.assertRaises(ValueError):
            score(None,0,0,0,1,clips)

    def test_eight_contrasts(self):
        from contrasts import contrasts, serialize
        runs = contrasts()
        self.assertEqual(serialize(runs).encode("utf-8"), (ROOT/"contrasts.txt").read_bytes())
        self.assertEqual(set(runs[2,2,1])-set(runs[1,2,1]), {"U038:shade"})
        self.assertEqual(set(runs[1,2,1])-set(runs[2,2,1]), {"U011:trees"})
        self.assertEqual(len(runs),8)
        self.assertEqual([len(x) for x in runs.values()],[9,9,9,8,10,10,9,8])
        self.assertEqual(set(runs[2,1,1])-set(runs[1,1,1]),{"U058:depave","U062:shade"})
        self.assertEqual(set(runs[1,1,1])-set(runs[2,1,1]),{"U011:trees"})

    def test_expansion(self):
        a,b = ("A","A:1",6,51,51), ("B","B:1",6,52,52)
        self.assertEqual([solve(o,False,10)[2] for o in ([a],[a,b],[a])],
                         [("A:1",),("B:1",),("A:1",)])

    def test_temporal_overlay(self):
        t1,t2 = (100,1),(100,2)
        history = [(1,12,t1,"old"),(6,7,t2,"new")]
        self.assertEqual([as_known(history,m,t) for t in (t1,t2) for m in (2,6,7)],
                         ["old","old","old","old","new","old"])
        self.assertIsNone(as_known(history,12,t2))

    def test_ambiguous_overlay(self):
        stamp = (100, 1)
        rows = [(1,12,stamp,"old"), (6,7,stamp,"new")]
        for history in (rows, rows[::-1]):
            with self.assertRaisesRegex(ValueError, "ambiguous"):
                as_known(history, 6, stamp)
            self.assertEqual(as_known(history, 7, stamp), "old")
        self.assertEqual(as_known(rows[:1]*2, 6, stamp), "old")

    def test_chained_halo(self):
        impulse = [0,0,0,0,0,1,0,0]
        self.assertNotEqual(tiled(impulse,4,1), focal(impulse,2))
        for cut in range(1,len(impulse)):
            self.assertEqual(tiled(impulse,cut,2), focal(impulse,2))


class Lifecycle(unittest.TestCase):
    def setUp(self):
        self.db = Ledger({"tile"})
        self.db.stage("old","A")
        self.db.stage("retry","A")
        self.db.stage("different","B")

    def sealed(self):
        self.assertEqual(self.db.accept("tile","old",1),"accepted")
        self.assertTrue(self.db.seal())

    def test_reclaim_first(self):
        db = self.db
        self.assertTrue(db.reclaim("old"))
        self.assertEqual(db.accept("tile","old",1),"reject")
        self.assertEqual(db.accept("tile","retry",1),"accepted")
        db.delete("old")
        db.delete("old")
        self.assertEqual(db.objects["retry"],("live","A"))
        with self.assertRaises(ValueError):
            db.stage("old","A")

    def test_admit_first_lost_ack(self):
        self.sealed()
        db = self.db
        self.assertFalse(db.reclaim("old"))
        self.assertEqual(db.accept("tile","retry",0),"lookup")
        self.assertEqual(db.receipts,{"tile":"old"})
        self.assertEqual(db.accept("other","retry",1),"reject")

    def test_stale_and_conflict_before_seal(self):
        db = self.db
        self.assertEqual(db.accept("tile","old",0),"reject")
        self.assertFalse(db.seal())
        db.accept("tile","old",1)
        self.assertEqual(db.accept("tile","different",1),"quarantine")
        self.assertFalse(db.seal())

    def test_quarantine_retention(self):
        self.sealed()
        db = self.db
        db.stage("copy", "B")
        for version in ("different", "copy"):
            self.assertEqual(db.accept("tile",version,1), "quarantine")
            self.assertFalse(db.reclaim(version))
            with self.assertRaises(ValueError):
                db.delete(version)
        with self.assertRaises(ValueError):
            db.release("tile","different"," ")
        db.release("tile","different","retention expired")
        self.assertTrue(db.reclaim("different"))
        db.delete("different")
        self.assertFalse(db.reclaim("copy"))
        self.assertFalse(db.reclaim("old"))
        self.assertTrue(db.conflicts)

    def test_late_conflict(self):
        self.sealed()
        db = self.db
        self.assertEqual(db.accept("tile","different",0,False),"reject")
        for _ in range(2):
            self.assertEqual(db.accept("tile","different",0),"quarantine")
        self.assertEqual(db.epoch,1)
        self.assertTrue(db.sealed)
        self.assertEqual(db.receipts,{"tile":"old"})
        self.assertFalse(db.approve(1))

    def test_correction_before_approval(self):
        self.sealed()
        db = self.db
        db.change()
        self.assertFalse(db.approve(0))
        db.change()
        db.review(1,True)
        self.assertFalse(db.approve(2))
        db.review(2,True)
        self.assertFalse(db.approve(0))
        self.assertFalse(db.approve(2,False))
        self.assertTrue(db.approve(2))

    def test_approval_first(self):
        self.sealed()
        db = self.db
        self.assertTrue(db.approve(0))
        db.change()
        self.assertFalse(db.current())
        db.review(1,False)
        self.assertFalse(db.current())
        self.assertEqual(db.approved,[0])


if __name__ == "__main__":
    unittest.main()
