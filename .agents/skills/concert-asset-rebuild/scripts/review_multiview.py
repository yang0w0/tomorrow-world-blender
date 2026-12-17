#!/usr/bin/env python3
"""Read-only completeness gate for manually annotated multi-view evidence (not a vision model)."""
import argparse
import json
from pathlib import Path

DIMENSIONS = ("shape", "proportion", "position", "material")

def review(document):
    result = {}
    policies = document.get("strict", {})
    if not isinstance(policies, dict) or set(policies) - set(document["parts"]):
        raise ValueError("strict policies must name recorded parts")
    for part, rows in document["parts"].items():
        fit = set()
        held = set()
        angles = set()
        observed = {d: set() for d in DIMENSIONS}
        blockers = []
        for row in rows:
            source = str(row["source"]).strip()
            angle = str(row["angle"]).strip()
            stage = row["stage"]
            if not source or not angle or stage not in ("fit", "holdout"):
                raise ValueError(f"{part}: source, angle and fit/holdout required")
            (fit if stage == "fit" else held).add(source)
            if row.get("visibility") != "clear":
                continue
            angles.add(angle)
            for d, mark in row["checks"].items():
                if d not in observed:
                    raise ValueError(f"{part}: invalid check {d}")
                if mark not in ("pass", "fail", "unknown"):
                    raise ValueError(f"{part}: invalid mark {mark}")
                if mark == "pass":
                    observed[d].add(angle)
                if mark == "fail":
                    blockers.append(f"{source}/{angle}: {d}")
        for d, covered in observed.items():
            if len(covered) < 2:
                blockers.append(f"{d}: only {len(covered)} verified angle groups")
        if len(angles) < 2:
            blockers.append("fewer than two readable angles")
        qualified_holdout = any(
            row["source"].strip() in held - fit
            and row.get("visibility") == "clear"
            and row.get("stage") == "holdout"
            and all(row["checks"].get(d) == "pass" for d in DIMENSIONS)
            for row in rows
        )
        if not qualified_holdout:
            blockers.append("no readable, independent holdout covering all four checks")
        if part in policies:
            policy = policies[part]
            required = policy["angles"]
            if not isinstance(required, dict) or len(required) < 2:
                raise ValueError(f"{part}: strict mode needs at least two named angle groups")
            conflicts = policy["conflicts"]
            if not isinstance(conflicts, list):
                raise ValueError(f"{part}: conflicts must be a reviewed list, empty only if none found")
            for c in conflicts:
                if not isinstance(c, dict) or not str(c.get("issue", "")).strip():
                    raise ValueError(f"{part}: each conflict needs an issue")
                if c.get("state") != "resolved" or not str(c.get("evidence", "")).strip():
                    blockers.append(f"unresolved conflict: {c['issue']}")
            strict_held = set()
            for angle, minimum in required.items():
                if not isinstance(angle, str) or not angle.strip() or type(minimum) is not int or minimum < 1:
                    raise ValueError(f"{part}: each angle needs a positive independent-source count")
                verified_sources = set()
                for row in rows:
                    if row["angle"].strip() != angle or row.get("visibility") != "clear":
                        continue
                    source = row["source"].strip()
                    proof = row.get("overlay_id")
                    if not isinstance(proof, str) or not proof.strip():
                        blockers.append(f"{source}/{angle}: missing rendered overlay ID")
                        continue
                    if row.get("registration") != "within-budget":
                        blockers.append(f"{source}/{angle}: registration not within budget")
                        continue
                    if not all(row["checks"].get(d) == "pass" for d in DIMENSIONS):
                        blockers.append(f"{source}/{angle}: incomplete or failing check")
                        continue
                    verified_sources.add(source)
                    if row["stage"] == "holdout" and source not in fit:
                        strict_held.add(source)
                if len(verified_sources) < minimum:
                    blockers.append(f"{angle}: {len(verified_sources)}/{minimum} verified independent sources")
            if not strict_held:
                blockers.append("no strict overlay from an independent holdout in the required angles")
        result[part] = {"status": "record-complete" if not blockers else "needs-evidence-or-revision",
                        "verified_angle_groups": {d: sorted(a) for d, a in observed.items()},
                        "issues": blockers}
    if not result:
        raise ValueError("no parts in evidence record")
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("record", type=Path)
    ns = p.parse_args()
    try:
        r = review(json.loads(ns.record.read_text(encoding="utf-8")))
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        p.error(str(exc))
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return 0 if all(x["status"] == "record-complete" for x in r.values()) else 1

if __name__ == "__main__":
    raise SystemExit(main())
