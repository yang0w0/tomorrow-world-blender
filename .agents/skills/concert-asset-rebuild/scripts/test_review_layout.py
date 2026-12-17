import tempfile
import unittest
from pathlib import Path

from review_layout import compare


class LayoutTests(unittest.TestCase):
    def check(self, model, tol=0.005):
        with tempfile.TemporaryDirectory() as folder:
            a, b = Path(folder) / "ref.csv", Path(folder) / "sample.csv"
            a.write_text("id,x,y,z\npeak,0,,0.12\njoint,0,0.18,0.04\n", encoding="utf8")
            b.write_text("id,x,y,z\n" + model, encoding="utf8")
            return compare(a, b, tol)

    def test_reordered_and_unknown_axis(self):
        result = self.check("joint,0,0.18,0.045\npeak,0,9,0.12")
        self.assertTrue(result["within_tolerance"])
        self.assertEqual(len(result["checks"]), 5)

    def test_raised_joint(self):
        result = self.check("peak,0,,0.12\njoint,0,0.18,0.06")
        self.assertFalse(result["within_tolerance"])
        self.assertAlmostEqual(result["checks"][-1]["delta"], 0.02)

    def test_missing(self):
        result = self.check("joint,0,0.18,")
        self.assertFalse(result["within_tolerance"])
        self.assertEqual(sum(c["status"] == "missing" for c in result["checks"]), 3)

    def test_invalid(self):
        for data in ["", "a,0,,0\na,1,,1", "a,nan,,", "a,,,", "a,0,0"]:
            with self.assertRaises(ValueError):
                self.check(data)
        with self.assertRaises(ValueError):
            self.check("a,0,,0", float("inf"))
