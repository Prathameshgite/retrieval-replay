import json
import unittest
from replay import compare, score


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(id="q", relevant=["x", "y"], before=["x"], after=["a", "x", "y"])

    def test_duplicate_slots(self):
        self.assertEqual(score({"x", "y"}, ["x", "x", "y"], 2), (0.5, 1))

    def test_outside_cutoff(self):
        self.assertEqual(score({"x"}, ["a", "x"], 1), (0, 0))

    def test_tradeoff(self):
        metrics, drops = compare([json.dumps(self.row)], 3)
        self.assertEqual(metrics, [0.5, 1, 1, 0.5])
        self.assertEqual(drops, ["q"])

    def test_recall_only_drop(self):
        self.row.update(before=["x", "y"], after=["x"])
        self.assertEqual(compare([json.dumps(self.row)], 2)[1], ["q"])

    def test_macro_average(self):
        second = dict(id="b", relevant=["z"], before=[], after=["z"])
        self.assertEqual(compare(map(json.dumps, [self.row, second]), 3)[0],
                         [0.25, 0.5, 1, 0.75])

    def test_duplicate_queries(self):
        with self.assertRaisesRegex(ValueError, "Line 2"):
            compare([json.dumps(self.row)] * 2, 1)

    def test_invalid_records(self):
        for patch in [dict(id=""), dict(after="x"), dict(before=[1]), dict(relevant=[])]:
            with self.assertRaises(ValueError):
                compare([json.dumps(self.row | patch)], 2)

    def test_empty_or_malformed(self):
        for lines, k in [([], 1), (["{"], 1), (["{}"], 1), ([json.dumps(self.row)], 0)]:
            with self.assertRaises(ValueError):
                compare(lines, k)
