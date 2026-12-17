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


def photo_check_issue(manifest, row):
    needed, checks = manifest.get("required_photo_checks"), row.get("photo_checks")
    if not distinct_ids(needed, 1) or not isinstance(checks, dict) or set(needed) != set(checks):
        return "requires complete frozen view × region photo calibration and overlay records"
    for key in needed:
        check = checks[key]
        if (not isinstance(check, dict) or check.get("status") != "pass" or
            check.get("candidate") != manifest["candidate"] or
            check.get("method") not in ("camera", "plane") or not distinct_ids(check.get("anchors"), 4)
            or not all(nonempty(check.get(field)) for field in PHOTO_RECORDS)
            or check["matched_render"] == check["overlay"]):
            return f"photo check {key} must pass with same-candidate calibration and distinct overlay evidence"
    return None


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
    a = p.parse_args()
    try:
        base=a.manifest.resolve().parent
        def read_relative(raw):
            candidate=(base / raw).resolve()
            if Path(raw).is_absolute() or not candidate.is_relative_to(base):
                raise ValueError("use an evidence record contained within the manifest folder")
            return json.loads(candidate.read_text(encoding="utf-8"))
        result=audit(json.loads(a.manifest.read_text(encoding="utf-8")),read_relative)
    except (AttributeError, KeyError, OSError, TypeError, ValueError) as err:
        p.error(str(err))
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 1 if result["blocking"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
