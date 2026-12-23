"""Offline recovery and reduction checks. Run python verify.py -v."""
import copy
import json
import unittest

from trial import accept, connect, reduce_all, run, ROOT, CONTROL
from worker import partition, COUNT


class Trial(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        self.events = [json.loads(json.dumps(partition(k))) for k in range(COUNT)]

    def test_crash_recovery(self):
        self.assertEqual(run(), json.loads((ROOT/"local.json").read_text()))

    def test_all_orders(self):
        from itertools import permutations
        expected = json.loads((CONTROL/"expected.json").read_text())["decisions"]
        for order in permutations(self.events):
            self.db.execute("DELETE FROM receipts")
            for event in order:
                accept(self.db,event)
            self.assertEqual(reduce_all(self.db), expected)

    def test_missing_and_duplicate(self):
        for key in [0,1,1,3]:
            accept(self.db,self.events[key])
        with self.assertRaisesRegex(ValueError, "incomplete"):
            reduce_all(self.db)

    def test_foreign(self):
        event = self.events[0]
        event["manifest"] = "other"
        with self.assertRaisesRegex(ValueError, "foreign"):
            accept(self.db,event)

    def test_conflict_preserves_first(self):
        event = self.events[0]
        accept(self.db,event)
        other = copy.deepcopy(event)
        other["scores"]["1"][0][-1] += 1
        with self.assertRaisesRegex(ValueError, "conflicting"):
            accept(self.db,other)
        self.assertEqual(accept(self.db,event),"lookup")

        with self.assertRaisesRegex(ValueError, "quarantined"):
            reduce_all(self.db)

    def test_wrong_partition(self):
        self.events[0]["scores"]["1"][0][0] = "U001"
        for event in self.events:
            accept(self.db,event)
        with self.assertRaisesRegex(ValueError, "wrong unit"):
            reduce_all(self.db)

    def check_unselected_mutation(self, mutate):
        row = next(r for r in self.events[0]["scores"]["1"] if r[1] == "U000:trees")
        self.assertEqual(row, ["U000", "U000:trees", 4000000, 1722, 1962])
        mutate(row)
        for event in self.events:
            accept(self.db, event)
        with self.assertRaisesRegex(ValueError, "serial mismatch in partition 0, policy 1"):
            reduce_all(self.db)

    def test_unselected_score(self):
        self.check_unselected_mutation(lambda row: row.__setitem__(3, 0))

    def test_unknown_candidate_same_partition(self):
        def replace(row):
            row[:2] = ["U1000", "U1000:fake"]
        self.check_unselected_mutation(replace)

    def test_unselected_cost(self):
        self.check_unselected_mutation(lambda row: row.__setitem__(2, 5000000))

    def test_missing_policy(self):
        del self.events[0]["scores"]["4"]
        for event in self.events:
            accept(self.db,event)
        with self.assertRaisesRegex(ValueError, "mixed"):
            reduce_all(self.db)


if __name__ == "__main__":
    unittest.main()
