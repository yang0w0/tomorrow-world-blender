#!/usr/bin/env python3
"""Create reference-review masks and honest same-canvas silhouette overlays with Pillow."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageChops, ImageColor, ImageFilter, ImageOps


def read(path, mode):
    with Image.open(path) as im:
        return ImageOps.exif_transpose(im).convert(mode)


def count(mask):
    return mask.histogram()[255]


def mask(path, size):
    m = read(path, "L")
    if m.size != size:
        raise ValueError(f"{path}: expected {size}, got {m.size}; do not stretch to fit")
    return m.point([0] * 128 + [255] * 128)


def coarse(photo, roi, groups):
    h, s, v = photo.convert("HSV").split()
    candidates = []
    for name, cfg in groups.items():
        bands = cfg["hue"]
        sat, val = cfg.get("min_saturation", .22), cfg.get("min_value", .16)
        if not bands or not all(0 <= a <= 360 and 0 <= b <= 360 for a, b in bands):
            raise ValueError(f"{name}: invalid hue ranges in degrees")
        if not (0 <= sat <= 1 and 0 <= val <= 1):
            raise ValueError(f"{name}: saturation and value floors are fractions")
        def selected(n):
            d = n * 360 / 255
            return 255 if any((a <= d <= b if a <= b else d >= a or d <= b)
                              for a, b in bands) else 0
        hue = h.point([selected(n) for n in range(256)])
        ok_s = s.point([255 if n/255 >= sat else 0 for n in range(256)])
        ok_v = v.point([255 if n/255 >= val else 0 for n in range(256)])
        candidates.append((name, ImageChops.darker(ImageChops.darker(hue, ok_s),
                                                 ImageChops.darker(ok_v, roi))))
    if not candidates:
        raise ValueError("at least one color group is required")
    im = Image.new("RGB", photo.size, "#1b222b")
    im.paste("#65707c", mask=roi)
    result = {}
    claimed = Image.new("L", photo.size, 0)
    overlap = claimed.copy()
    for _, a in candidates:
        overlap = ImageChops.lighter(overlap, ImageChops.darker(claimed, a))
        claimed = ImageChops.lighter(claimed, a)
    for name, a in candidates:
        accepted = ImageChops.subtract(a, overlap)
        display = groups[name]["display"]
        im.paste(ImageColor.getrgb(display) if isinstance(display, str) else tuple(display), mask=accepted)
        result[name] = (accepted, count(accepted))
    unknown = ImageChops.subtract(roi, ImageChops.subtract(claimed, overlap))
    return im, result, unknown


def overlay(photo, ref, model, ignore):
    visible = ImageChops.invert(ignore)
    a, b = (ImageChops.darker(x, visible) for x in (ref, model))
    union = ImageChops.lighter(a, b)
    if not count(union):
        raise ValueError("no jointly evaluable foreground; inspect the masks and the ignore region")
    intersection = ImageChops.darker(a, b)
    # Extract edges before masking so an occlusion cutoff does not become an apparent contour.
    safe = ImageChops.invert(ignore.filter(ImageFilter.MaxFilter(3)))
    edge = lambda x: ImageChops.darker(ImageChops.subtract(x, x.filter(ImageFilter.MinFilter(3))), safe)
    ea, eb = edge(ref), edge(model)
    im = Image.blend(photo, Image.new("RGB", photo.size, "#12151d"), .30)
    im.paste("#ffb648", mask=ea)
    im.paste("#57d9ff", mask=eb)
    im.paste("#dff8d5", mask=ImageChops.darker(ea, eb))
    def bounds(m):
        xy = m.getbbox()
        if xy is None:
            return None
        l, t, r, b = xy
        return dict(bbox_px=[l, t, r, b], size_px=[r-l, b-t], center_px=[(l+r-1)/2,(t+b-1)/2])
    bb_a, bb_b = bounds(a), bounds(b)
    return im, dict(canvas_px=list(im.size), ignored_px=count(ignore),
        visible_mask_iou=round(count(intersection)/count(union), 6),
        reference_only_px=count(ImageChops.subtract(a,b)), model_only_px=count(ImageChops.subtract(b,a)),
        reference=bb_a, model=bb_b,
        model_center_offset_px=([round(y-x,3) for x,y in zip(bb_a["center_px"], bb_b["center_px"])]
                                if bb_a and bb_b else None),
        note="Visible annotated 2D masks only. Camera, alignment, material and absolute scale are not validated.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    cmd = p.add_subparsers(dest="mode", required=True)
    g = cmd.add_parser("groups")
    g.add_argument("reference", type=Path)
    g.add_argument("roi", type=Path)
    g.add_argument("palette", type=Path)
    g.add_argument("output", type=Path)
    o = cmd.add_parser("overlay")
    for key in ("reference", "render", "reference_mask", "render_mask", "output"):
        o.add_argument(key, type=Path)
    o.add_argument("--ignore", type=Path)
    a = p.parse_args()
    try:
        photo = read(a.reference, "RGB")
        if a.mode == "groups":
            palette = json.loads(a.palette.read_text(encoding="utf-8"))
            picture, result, unknown = coarse(photo, mask(a.roi, photo.size), palette)
            report = {k: n for k, (_, n) in result.items()}
            report["_uncertain_or_unclassified"] = count(unknown)
        else:
            target = read(a.render, "RGB")
            if target.size != photo.size:
                raise ValueError("render and reference canvases differ; match framing in Blender, do not stretch")
            picture, report = overlay(photo, mask(a.reference_mask, photo.size), mask(a.render_mask, photo.size),
                mask(a.ignore, photo.size) if a.ignore else Image.new("L", photo.size, 0))
        a.output.mkdir(parents=True, exist_ok=True)
        if a.mode == "groups":
            for i, (k, (m, _)) in enumerate(result.items(), 1):
                m.save(a.output / f"group-{i:02d}.png")
            unknown.save(a.output / "uncertain.png")
        picture.save(a.output / ("groups.png" if a.mode == "groups" else "overlay.png"))
        (a.output / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False)+"\n",encoding="utf-8")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        p.error(str(exc))

if __name__ == "__main__":
    main()
