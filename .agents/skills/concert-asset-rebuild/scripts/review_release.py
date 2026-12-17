#!/usr/bin/env python3
"""Block release until every applicable, evidenced Blender review stage passes."""
import argparse
import json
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
FLAGS = frozenset(flag for _, flag in GATES if flag)


def audit(manifest, load_multiview=None):
    flags, records = manifest["scope"], manifest["gates"]
    if set(flags) != FLAGS or any(type(flag) is not bool for flag in flags.values()):
        raise ValueError("declare all applicability flags as booleans before testing")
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
