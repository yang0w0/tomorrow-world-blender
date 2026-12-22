#!/usr/bin/env python3
"""Block release until every applicable, evidenced Blender review stage passes."""
import argparse
import json
import math
from pathlib import Path
from review_multiview import review as review_multiview

GATES = (
    ("reference_and_scope", None),
    ("mvp_and_proportions", None),
    ("component_and_junction_geometry", None),
    ("material_and_lighting", "appearance_in_scope"),
    ("animation_and_effects", "animated_in_scope"),
    ("matched_view_geometry", None),
    ("independent_multiview", "strict_photo_match"),
    ("viewport_performance", "interactive_in_scope"),
    ("reopen_and_package", None),
)
FLAGS = frozenset(flag for _, flag in GATES if flag) | {"photo_reference_in_scope"}
PHOTO_RECORDS = ("calibration", "reference_outline", "matched_render", "overlay", "visibility", "finding")


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def distinct_ids(records, minimum):
    return (isinstance(records, list) and len(records) >= minimum and
            all(nonempty(value) for value in records) and len(set(records)) == len(records))


def bounded_px(value, limit=None):
    return (type(value) in (int, float) and 0 <= value <= 1e9 and math.isfinite(value)
            and (limit is None or value <= limit))


def proportion_issue(manifest):
    """Require measured, source-bound whole and local ratios, not a generic pass."""
    review = manifest.get("proportion_review")
    if (not isinstance(review, dict) or review.get("candidate") != manifest["candidate"]
            or review.get("workflow") not in ("build", "revision")
            or review.get("scope") not in ("assembled", "single-element")
            or not all(nonempty(review.get(k)) for k in ("scope_evidence", "frozen_plan_evidence"))):
        return "requires a frozen proportion plan and exact candidate"
    revision = review["workflow"] == "revision"
    if revision and (not nonempty(review.get("baseline_id")) or
                     review["baseline_id"] == manifest["candidate"]):
        return "revision requires a distinct baseline version"
    requirements, measurements = review.get("required"), review.get("measurements")
    if (not isinstance(requirements, dict) or not requirements
            or not isinstance(measurements, dict) or set(requirements) != set(measurements)):
        return "requires all frozen proportion measurements"
    kinds = set()
    for key, spec in requirements.items():
        if (not nonempty(key) or not isinstance(spec, dict)
                or spec.get("kind") not in ("overall", "part", "relative")
                or not all(nonempty(spec.get(k)) for k in ("basis", "source"))
                or spec.get("reference_method") not in ("locked-view", "measured-dimensions", "explicit-design")
                or not bounded_px(spec.get("min")) or not bounded_px(spec.get("max"))
                or spec["min"] > spec["max"]):
            return f"proportion {key}: need a reliable reference, common ratio basis and prefixed interval"
        kinds.add(spec["kind"])
        row = measurements[key]
        if not isinstance(row, dict) or row.get("status") != "pass":
            return f"proportion {key}: failed or unverified"
        for stage in (("before", "blockout", "final") if revision else ("blockout", "final")):
            value = row.get(stage)
            if (not bounded_px(value) or not nonempty(row.get(stage + "_evidence"))
                    or (stage != "before" and not spec["min"] <= value <= spec["max"])):
                return f"proportion {key}: {stage} measurement missing or outside the frozen interval"
        if row["blockout_evidence"] == row["final_evidence"]:
            return f"proportion {key}: final requires a fresh measurement"
    required_kinds = {"overall", "part", "relative"} if review["scope"] == "assembled" else {"overall"}
    if not required_kinds <= kinds:
        return "proportion review lacks whole, part, or cross-part coverage"
    return None


def photo_check_issue(manifest, row):
    needed, checks = manifest.get("required_photo_checks"), row.get("photo_checks")
    scopes = manifest.get("required_photo_scopes")
    if (not distinct_ids(needed, 1) or not isinstance(checks, dict) or set(needed) != set(checks)
            or not isinstance(scopes, dict) or set(scopes) != set(needed)):
        return "requires complete frozen view × region photo calibration, scope and overlay records"
    for key in needed:
        check = checks[key]
        scope = scopes[key]
        if (scope not in ("cross-depth", "plane-only") or
                (manifest["scope"]["strict_photo_match"] and scope != "cross-depth")):
            return f"photo check {key}: strict 3D matching requires cross-depth evidence"
        full = scope == "cross-depth"
        if (not isinstance(check, dict) or check.get("status") != "pass" or
            check.get("candidate") != manifest["candidate"] or
            check.get("method") != ("camera" if full else "plane") or
            check.get("camera_status") != ("locked" if full else "plane-locked") or
            not all(nonempty(check.get(field)) for field in PHOTO_RECORDS) or
            check["matched_render"] == check["overlay"] or
            not all(nonempty(check.get(field)) for field in
                    ("identity_evidence", "frame_geometry", "anchor_geometry", "threshold_basis",
                     "occlusion_evidence")) or
            (not full and not nonempty(check.get("plane_id")))):
            return f"photo check {key}: need an appropriate locked camera/plane and distinct review evidence"
        target, occluders = check.get("target_id"), check.get("occluder_ids")
        if not nonempty(target) or not distinct_ids(occluders, 0) or target in occluders:
            return f"photo check {key}: identify the target and separate occluders"
        fit, hold = check.get("anchors"), check.get("holdout_anchors")
        if (not distinct_ids(fit, 4) or not distinct_ids(hold, 2) or set(fit) & set(hold)):
            return f"photo check {key}: use independent fit and holdout landmarks"
        ids = set(fit) | set(hold)
        parts, errors, limit = (check.get(k) for k in ("anchor_parts", "errors_px", "threshold_px"))
        if (not isinstance(parts, dict) or set(parts) != ids or
            any(not nonempty(v) or v == target for v in parts.values()) or
            not isinstance(errors, dict) or set(errors) != ids or not bounded_px(limit) or limit <= 0 or
            any(not bounded_px(v, limit) for v in errors.values())):
            return f"photo check {key}: stable non-target landmarks must all meet the prior error limit"
    return None


def editable_handoff(manifest, result):
    receipt = manifest.get("editable_handoff", {})
    require = ("authorization", "artifact", "assumptions", "uncertainty", "edit_control")
    valid = (isinstance(receipt, dict) and receipt.get("status") == "editable-estimate" and
             receipt.get("candidate") == manifest["candidate"] and
             all(nonempty(receipt.get(k)) for k in require) and
             "reopen_and_package" not in result["blocking"])
    return {"state":"editable-estimate" if valid else "hold",
            "eligible":valid, "acceptance_state":result["state"],
            "blocking":result["blocking"],
            "note":"Editable, explicitly unverified handoff only; not a verified release."}


def check_depth(ids, checks):
    if (not isinstance(ids, list) or not ids or
            not all(isinstance(k, str) and k.strip() for k in ids) or
            len(set(ids)) != len(ids) or not isinstance(checks, dict) or set(ids) != set(checks)):
        return "declare a unique scope and cover every depth relation"
    for key in ids:
        item = checks[key]
        if not isinstance(item, dict):
            return f"{key}: invalid depth record"
        kind = item.get("relation")
        source = item.get("evidence")
        if not isinstance(source, str) or not source.strip() or kind not in ("coplanar", "offset", "contact", "gap"):
            return f"{key}: unresolved relation or missing evidence"
        samples = item.get("distances")
        target, tol, angle, limit = (item.get(k) for k in ("target", "tolerance", "angle", "angle_limit"))
        if (not isinstance(samples, list) or not samples or
                not all(type(v) in (float, int) and math.isfinite(v)
                        for v in (target, tol, angle, limit, *samples))):
            return f"{key}: missing or invalid measurements"
        if tol < 0 or not 0 <= angle <= limit <= 90:
            return f"{key}: invalid tolerance or orientation mismatch"
        if kind in ("contact", "coplanar"):
            if target != 0:
                return f"{key}: expected a zero target"
        elif abs(target) <= tol or (kind == "gap" and target < 0):
            return f"{key}: separation not distinguishable within tolerance"
        if any(abs(v - target) > tol for v in samples):
            return f"{key}: local depth mismatch"
    return None


def audit(manifest, load_multiview=None):
    flags, records = manifest["scope"], manifest["gates"]
    if set(flags) != FLAGS or any(type(flag) is not bool for flag in flags.values()):
        raise ValueError("declare all applicability flags as booleans before testing")
    if flags["strict_photo_match"] and not flags["photo_reference_in_scope"]:
        raise ValueError("strict photo matching requires photo calibration records")
    if not all(isinstance(records.get(name, {}), dict) for name, _ in GATES):
        raise ValueError("each gate must be an object")
    if set(records) - {name for name, _ in GATES}:
        raise ValueError("unrecognized gate; do not replace the required stages")
    if not isinstance(manifest.get("candidate"), str) or not manifest["candidate"].strip():
        raise ValueError("identify the exact release candidate")
    results, blocking = {}, []
    for name, when in GATES:
        row = records.get(name,{})
        state = row.get("status")
        reason = row.get("reason")
        evidence = row.get("evidence",[])
        has_evidence = isinstance(evidence,list) and bool(evidence) and all(
            isinstance(entry,str) and entry.strip() for entry in evidence
        )
        applicable = when is None or flags[when]
        issue = None
        if applicable:
            if state != "pass" or not has_evidence:
                issue = "must pass with review evidence"
        elif state != "not-applicable" or not isinstance(reason,str) or not reason.strip() or not has_evidence:
            issue = "record why it is out of scope and cite the scope evidence"
        if not issue and name == "mvp_and_proportions":
            issue = proportion_issue(manifest)
        if not issue and name == "matched_view_geometry" and flags["photo_reference_in_scope"]:
            issue = photo_check_issue(manifest, row)
        if (not issue and name == "component_and_junction_geometry" and
                ("depth_ids" in manifest or "depth_checks" in row)):
            issue = check_depth(manifest.get("depth_ids"), row.get("depth_checks"))
        if not issue and name == "matched_view_geometry" and flags["photo_reference_in_scope"]:
            issue = photo_check_issue(manifest, row)
        if not issue and name == "independent_multiview" and applicable:
            if load_multiview is None or not row.get("record"):
                issue = "requires the separately checked strict multiview record"
            else:
                doc = load_multiview(row["record"])
                if not doc.get("parts") or set(doc.get("strict",{})) != set(doc["parts"]):
                    issue = "the strict profile must cover every named part in the record"
                elif any(x["status"] != "record-complete" for x in review_multiview(doc).values()):
                    issue = "strict multiview record reports a missing or failing check"
        if issue:
            blocking.append(name)
        results[name] = {"state": state or "missing", "issue": issue}
    return {"candidate":manifest["candidate"],"state":"hold" if blocking else "record-complete",
            "blocking": blocking, "gates": results,
            "note":"Evidence-record gate, not image inspection or proof of physical dimensions."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", type=Path)
    p.add_argument("--editable-handoff", action="store_true", help="Check a labeled, unverified handoff only")
    a = p.parse_args()
    try:
        base=a.manifest.resolve().parent
        def read_relative(raw):
            candidate=(base / raw).resolve()
            if Path(raw).is_absolute() or not candidate.is_relative_to(base):
                raise ValueError("use an evidence record contained within the manifest folder")
            return json.loads(candidate.read_text(encoding="utf-8"))
        manifest = json.loads(a.manifest.read_text(encoding="utf-8"))
        result = audit(manifest, read_relative)
        if a.editable_handoff:
            result = editable_handoff(manifest, result)
    except (AttributeError, KeyError, OSError, TypeError, ValueError) as err:
        p.error(str(err))
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if result["state"] in ("record-complete", "editable-estimate") else 1


if __name__ == "__main__":
    raise SystemExit(main())
