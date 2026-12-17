"""Compare named landmarks in two registered coordinate tables."""
import argparse
import csv
from decimal import Decimal
import json
import math
from pathlib import Path


def read_points(path):
    points = {}
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream)
        if next(rows, []) != ["id", "x", "y", "z"]:
            raise ValueError(f"{path}: expected id,x,y,z")
        for row in rows:
            if len(row) != 4:
                raise ValueError(f"{path}:{rows.line_num}: expected four fields")
            name = row[0].strip()
            if not name or name in points:
                raise ValueError(f"{path}:{rows.line_num}: missing or duplicate id")
            point = {axis: float(v) for axis, v in zip("xyz", row[1:]) if v.strip()}
            if not point or not all(map(math.isfinite, point.values())):
                raise ValueError(f"{name}: need finite coordinates")
            points[name] = point
    if not points:
        raise ValueError(f"{path}: empty table")
    return points


def compare(reference, model, tol):
    if not math.isfinite(tol) or tol < 0:
        raise ValueError("expected finite nonnegative tolerance")
    targets, actual = read_points(reference), read_points(model)
    checks = []
    for name, point in targets.items():
        for axis, expected in point.items():
            value = actual.get(name, {}).get(axis)
            delta = None if value is None else float(Decimal(str(value)) - Decimal(str(expected)))
            if delta is not None and not math.isfinite(delta):
                raise ValueError(f"{name}.{axis}: difference overflow")
            status = "missing" if delta is None else (
                "ok" if abs(delta) <= tol
                else "outside")
            checks.append(dict(id=name, axis=axis, delta=delta, status=status))
    return dict(within_tolerance=all(c["status"] == "ok" for c in checks),
                tolerance=tol, extra_ids=sorted(actual.keys() - targets.keys()),
                checks=checks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference")
    parser.add_argument("model")
    parser.add_argument("--tol", type=float, required=True)
    args = parser.parse_args()
    try:
        report = compare(args.reference, args.model, args.tol)
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, allow_nan=False))
    raise SystemExit(0 if report["within_tolerance"] else 1)
