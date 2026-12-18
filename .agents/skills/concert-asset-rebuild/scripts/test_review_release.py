import unittest
from review_release import FLAGS, GATES, audit, editable_handoff
from test_review_multiview import fixture as multi


def fixture(strict=False):
    scope = dict.fromkeys(FLAGS,False)
    scope["strict_photo_match"] = strict
    scope["photo_reference_in_scope"] = strict
    return {"candidate":"release-candidate-hash","scope":scope,
            **({"required_photo_checks":["front.region"],
                "required_photo_scopes":{"front.region":"cross-depth"},
                } if strict else {}),
            "gates":{name:({"status":"pass","evidence":["audit-01"],
                            **({"photo_checks":{"front.region":{"status":"pass","candidate":"release-candidate-hash",
                                  "method":"camera","camera_status":"locked","anchors":["a","b","c","d"],
                                  "holdout_anchors":["e","f"],"target_id":"target","occluder_ids":["overlap"],
                                  "anchor_parts":dict.fromkeys("abcdef","stable-scene"),
                                  "errors_px":dict.fromkeys("abcdef",0.8),"threshold_px":2,
                                  "identity_evidence":"id-map","frame_geometry":"crop-and-pose",
                                  "anchor_geometry":"cross-depth","threshold_basis":"pre-fit review specification",
                                  "occlusion_evidence":"visibility-order",
                                  "calibration":"corners.json","reference_outline":"board#source",
                                  "matched_render":"board#model","overlay":"board#overlay",
                                  "visibility":"visible-mask","finding":"local QA receipt"}}}
                               if strict and name == "matched_view_geometry" else {})}
                           if flag is None or scope[flag] else
                           {"status":"not-applicable","reason":"approved static geometry sample",
                            "evidence":["scope-01"]}) for name,flag in GATES}}


class ReleaseTest(unittest.TestCase):
    def test_every_gate_passes(self):
        self.assertEqual(audit(fixture())["state"],"record-complete")
    def test_one_pass_does_not_release(self):
        d=fixture()
        for gate in list(d["gates"])[1:]:
            del d["gates"][gate]
        self.assertEqual(audit(d)["blocking"],[name for name,_ in GATES[1:]])
    def test_mandatory_stage_cannot_be_waived(self):
        d=fixture()
        d["gates"]["matched_view_geometry"]={"status":"not-applicable","reason":"none","evidence":["x"]}
        self.assertEqual(audit(d)["blocking"],["matched_view_geometry"])
    def test_claim_without_receipt_is_blocked(self):
        d=fixture()
        d["gates"]["reopen_and_package"].pop("evidence")
        self.assertEqual(audit(d)["blocking"],["reopen_and_package"])
    def test_applicable_performance_requires_pass(self):
        d=fixture()
        d["scope"]["interactive_in_scope"]=True
        self.assertEqual(audit(d)["blocking"],["viewport_performance"])
    def test_missing_reason_for_na_blocks(self):
        d=fixture()
        d["gates"]["viewport_performance"].pop("reason")
        self.assertEqual(audit(d)["blocking"],["viewport_performance"])
    def test_strict_review_must_pass_separate_check(self):
        d=fixture(True)
        self.assertEqual(audit(d)["blocking"],["independent_multiview"])
        d["gates"]["independent_multiview"]["record"]="multi.json"
        self.assertFalse(audit(d, lambda _:multi())["blocking"])
        m=multi()
        m["strict"]["shape"]["conflicts"]=[{"issue":"unexplained edge"}]
        self.assertEqual(audit(d, lambda _:m)["blocking"],["independent_multiview"])
    def test_photo_before_after_without_overlay_is_blocked(self):
        d=fixture(True)
        row=d["gates"]["matched_view_geometry"]["photo_checks"]["front.region"]
        row["overlay"]=row["matched_render"]
        self.assertIn("matched_view_geometry",audit(d)["blocking"])

    def test_failed_or_stale_photo_check_cannot_pass(self):
        for field,value in (("status","unverified"),("candidate","older"),("anchors",["a","a","c","d"])):
            d=fixture(True)
            d["gates"]["matched_view_geometry"]["photo_checks"]["front.region"][field]=value
            self.assertIn("matched_view_geometry",audit(d)["blocking"])

    def test_missing_required_view_is_blocked(self):
        d=fixture(True)
        d["required_photo_checks"].append("side.region")
        self.assertIn("matched_view_geometry",audit(d)["blocking"])

    def test_strict_photo_scope_cannot_be_waived(self):
        d=fixture(True)
        d["scope"]["photo_reference_in_scope"]=False
        with self.assertRaises(ValueError):
            audit(d)

    def test_unknown_checkbox_cannot_replace_gates(self):
        d=fixture()
        d["gates"]["global_score"]={"status":"pass","evidence":["99%"]}
        with self.assertRaises(ValueError):
            audit(d)

    def test_missing_lock_or_wrong_depth_mode_cannot_pass(self):
        for change in ({"camera_status":None}, {"camera_status":"unlocked"}, {"method":"plane"},
                       {"holdout_anchors":["a","f"]}, {"occluder_ids":["target"]},
                       {"identity_evidence":""}, {"errors_px":dict.fromkeys("abcdef",3)},
                       {"errors_px":dict.fromkeys("abcdef",float("nan"))},
                       {"anchor_parts":dict.fromkeys("abcdef","target")}):
            d=fixture(True)
            row=d["gates"]["matched_view_geometry"]["photo_checks"]["front.region"]
            row.update(change)
            self.assertIn("matched_view_geometry",audit(d)["blocking"])


    def test_plane_lock_has_local_scope_only(self):
        d=fixture(True)
        row=d["gates"]["matched_view_geometry"]["photo_checks"]["front.region"]
        row.update(method="plane",camera_status="plane-locked",plane_id="known-face")
        d["required_photo_scopes"]["front.region"]="plane-only"
        self.assertIn("matched_view_geometry",audit(d)["blocking"])
        d["scope"]["strict_photo_match"]=False
        self.assertNotIn("matched_view_geometry",audit(d)["blocking"])

    def test_editable_estimate_does_not_launder_acceptance(self):
        d=fixture(True)
        d["gates"]["matched_view_geometry"]["photo_checks"]["front.region"]["camera_status"]="unlocked"
        result=audit(d)
        self.assertFalse(editable_handoff(d,result)["eligible"])
        d["editable_handoff"]={"status":"editable-estimate","candidate":d["candidate"],
            "artifact":"candidate.blend","authorization":"owner message","assumptions":"order inferred",
            "uncertainty":"spacing unconfirmed","edit_control":"reversible local transform"}
        delivery=editable_handoff(d,result)
        self.assertTrue(delivery["eligible"])
        self.assertEqual(delivery["acceptance_state"],"hold")
        self.assertIn("matched_view_geometry",delivery["blocking"])
        d["gates"]["reopen_and_package"].pop("evidence")
        self.assertFalse(editable_handoff(d,audit(d))["eligible"])
