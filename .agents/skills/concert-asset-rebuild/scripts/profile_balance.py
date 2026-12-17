"""Report signed center drift and inner/outer widths of same-axis profile sections."""
import argparse
import csv
import json
import math
from pathlib import Path


def inspect_profile(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if set(reader.fieldnames or ()) != {"section", "axis", "inside", "outside"}:
            raise ValueError("expected section,axis,inside,outside columns")
        out = []
        for row in reader:
            name = row["section"].strip()
            axis, inner, outer = (float(row[k]) for k in ("axis", "inside", "outside"))
            if not name or not all(map(math.isfinite, (axis, inner, outer))) or not inner < axis < outer:
                raise ValueError(f"{name or '?'}: need finite inside < axis < outside")
            a, b = axis - inner, outer - axis
            out.append(dict(section=name, inner_half_width=round(a, 6), outer_half_width=round(b, 6),
                            midpoint_offset_outward=round((b-a)/2, 6),
                            offset_over_full_width=round((b-a)/(2*(b+a)), 6),
                            inner_to_outer=round(a/b, 6)))
    if len(out) < 2 or len({x["section"] for x in out}) != len(out):
        raise ValueError("at least two uniquely named sections are required")
    centers = [r["midpoint_offset_outward"] for r in out]
    return dict(sections=out, midpoint_offset_span=round(max(centers)-min(centers), 6),
                first_to_last_offset_change=round(centers[-1]-centers[0], 6))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", help="CSV: section,axis,inside,outside; coordinates increase outward")
    a = p.parse_args()
    try:
        print(json.dumps(inspect_profile(a.file), ensure_ascii=False, indent=2))
    except (OSError, ValueError, AttributeError, TypeError) as err:
        p.error(str(err))
