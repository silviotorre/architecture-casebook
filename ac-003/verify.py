"""Audit recorded observations offline. Use -v to identify the failing invariant."""
import json
from pathlib import Path
import unittest

root = Path(__file__).parent / "runtime"
data = json.loads((root / "observed.json").read_text())
rows = data["rows"]


class Observations(unittest.TestCase):
    def test_progress(self):
        phases = ["baseline"] * 6 + ["stall"] * 12 + ["recovery"] * 12
        self.assertEqual([r[0] for r in rows], phases)
        for i, (_, sent, seen, _, _) in enumerate(rows, 1):
            self.assertEqual((sent, seen), (i, i))

    def test_recovery(self):
        for phase, batch, _, count, _ in rows:
            self.assertEqual(count, None if phase == "stall" else batch * 20)
        self.assertEqual(rows[18][4], 0.741)
        self.assertEqual((data["missing"], data["unexpected"], data["duplicates"]), ([], [], 0))
        self.assertEqual(data["trace_batches"], list(range(1, 31)))
        self.assertEqual((root / "retries.log").read_text().count("Will retry"), 22)

    def test_resource_totals(self):
        expected = [("baseline", 728.42, 0.25), ("stall", 754.30, 0.34), ("recovery", 784.72, 0.75)]
        for (phase, start, end), (label, rss, cpu) in zip(data["samples"], expected, strict=True):
            self.assertEqual(phase, label)
            self.assertEqual(len(end), 5)
            self.assertAlmostEqual(sum(v[0] for v in end.values()), rss)
            self.assertAlmostEqual(sum(end[n][1] - start[n][1] for n in end), cpu)


if __name__ == "__main__":
    unittest.main()
