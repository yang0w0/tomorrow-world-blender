"""Normalize projected marks with separate x/y rulers from the same image."""
import argparse
import json
import math
import sys


def numeric(value):
    if not isinstance(value, (list, tuple)) or len(value) != 2 or any(
        isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x)
        for x in value
    ):
        raise ValueError("Expected two finite image coordinates")
    return value


def normalized(doc):
    """Output fractions; deliberately do not clamp out-of-baseline landmarks."""
    result = {}
    for name, marks in doc.items():
        if not isinstance(marks, dict):
            raise ValueError(f"{name}: expected a dictionary of image marks")
        a, b = (numeric(marks[key]) for key in ("origin", "extent"))
        dx, dy = (b[i] - a[i] for i in (0, 1))
        if dx <= 0 or dy <= 0:
            raise ValueError(f"{name}: extent must be to the right of and below origin")

        def pair(v):
            x, y = numeric(v)
            return [round((x-a[0])/dx, 4), round((y-a[1])/dy, 4)]

        points = {k: pair(v) for k, v in marks.get("points", {}).items()}
        boxes = {}
        for k, box in marks.get("boxes", {}).items():
            (x0, y0), (x1, y1) = (numeric(v) for v in box)
            if x1 <= x0 or y1 <= y0:
                raise ValueError(f"{name}/{k}: inverted or empty box")
            boxes[k] = {
                "width_frac": round((x1-x0)/dx, 4),
                "height_frac": round((y1-y0)/dy, 4),
                "center_frac": pair(((x0+x1)*.5, (y0+y1)*.5)),
            }
        result[name] = {"points": points, "boxes": boxes}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("json", type=argparse.FileType("r"), nargs="?", default=sys.stdin)
    args = parser.parse_args()
    json.dump(normalized(json.load(args.json)), sys.stdout, ensure_ascii=False, indent=2)
    print()
