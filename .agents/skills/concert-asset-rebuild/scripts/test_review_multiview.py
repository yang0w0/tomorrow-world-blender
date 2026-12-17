import unittest
from review_multiview import DIMENSIONS, review


def row(source, angle, stage="fit", overlay_id="evidence-1"):
    return dict(source=source, angle=angle, stage=stage, overlay_id=overlay_id,
                visibility="clear", registration="within-budget",
                checks=dict.fromkeys(DIMENSIONS, "pass"))


def fixture():
    return dict(parts={"shape": [
        row("photographer-A", "front"), row("photographer-B", "front"),
        row("photographer-C", "side", "holdout", "evidence-2")]},
        strict={"shape": {"angles": {"front": 2, "side": 1}, "conflicts": []}})


class ReviewMultiViewTest(unittest.TestCase):
    def audit(self, data):
        return review(data)["shape"]

    def test_supports_prior_reports(self):
        data=fixture()
        data.pop("strict")
        self.assertEqual(self.audit(data)["status"], "record-complete")

    def test_valid_strict_report(self):
        self.assertEqual(self.audit(fixture())["status"], "record-complete")

    def test_duplicate_crop_is_not_an_independent_source(self):
        data=fixture()
        data["parts"]["shape"][1]["source"]="photographer-A"
        self.assertIn("front: 1/2 verified independent sources", self.audit(data)["issues"])

    def test_credible_conflict_blocks_even_many_passes(self):
        data=fixture()
        data["strict"]["shape"]["conflicts"]=[{"issue":"unexplained profile", "state":"open"}]
        self.assertIn("unresolved conflict: unexplained profile", self.audit(data)["issues"])

    def test_missing_overlay_blocks_clear_angle_and_holdout(self):
        data=fixture()
        data["parts"]["shape"][-1].pop("overlay_id")
        self.assertIn("no strict overlay from an independent holdout in the required angles",
                      self.audit(data)["issues"])

    def test_same_source_fitting_and_holdout_not_independent(self):
        data=fixture()
        data["parts"]["shape"][0]["source"]="photographer-C"
        self.assertIn("no strict overlay from an independent holdout in the required angles",
                      self.audit(data)["issues"])

    def test_poorly_registered_photo_is_not_quantitative(self):
        data=fixture()
        data["parts"]["shape"][1]["registration"]="qualitative-only"
        self.assertIn("front: 1/2 verified independent sources", self.audit(data)["issues"])

    def test_conflict_needs_evidence_to_resolve(self):
        data=fixture()
        data["strict"]["shape"]["conflicts"]=[{"issue":"different posture", "state":"resolved"}]
        self.assertIn("unresolved conflict: different posture", self.audit(data)["issues"])
        data["strict"]["shape"]["conflicts"][0]["evidence"]="posture-landmarks.png"
        self.assertEqual(self.audit(data)["status"], "record-complete")


if __name__ == "__main__":
    unittest.main()
