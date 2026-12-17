import unittest
from review_release import audit
from test_review_release import fixture

class TestDepth(unittest.TestCase):
    def state(self, ids=None, **changes):
        d = fixture()
        d["depth_ids"] = ["A"] if ids is None else ids
        row = dict(relation="coplanar", evidence="E1", target=0, tolerance=.02,
                   angle=.1, angle_limit=.2, distances=[0, .01, -.01, 0])
        row.update(changes)
        d["gates"]["component_and_junction_geometry"]["depth_checks"] = {"A":row}
        return audit(d)["state"]

    def test_same_plane(self):
        self.assertEqual(self.state(), "record-complete")

    def test_offset_with_sign(self):
        self.assertEqual(self.state(relation="offset", target=-1, distances=[-1,-1.01]), "record-complete")
        self.assertEqual(self.state(relation="offset", target=-1, distances=[1]), "hold")

    def test_no_averaging_or_missing_evidence(self):
        for change in [dict(distances=[-.1,.1]), dict(angle=.3), dict(relation="unknown"),
                       dict(ids=["A","B"]), dict(evidence=""),dict(distances=[float("nan")]),
                       dict(relation="gap", target=.01), dict(relation="contact",target=.01)]:
            with self.subTest(change=change):
                self.assertEqual(self.state(**change),"hold")

if __name__ == "__main__":
    unittest.main()
