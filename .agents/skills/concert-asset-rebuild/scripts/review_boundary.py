#!/usr/bin/env python3
"""Compare a labeled two-material seam in a locked photograph/render canvas."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageChops, ImageFilter
from review_images import count, mask, read


def seam(a, b, ignore):
    if count(ImageChops.darker(a, b)):
        raise ValueError("adjacent labels overlap; trace mutually exclusive surface ownership")
    safe = ImageChops.invert(ignore.filter(ImageFilter.MaxFilter(3)))
    # Trace from A toward B only; background edges do not count.
    return ImageChops.darker(ImageChops.darker(a, b.filter(ImageFilter.MaxFilter(3))), safe)


def disk_expand(img, radius):
    w, h = img.size
    result = Image.new("L", img.size)
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            if dx * dx + dy * dy > radius * radius:
                continue
            left, top, right, bottom = max(-dx, 0), max(-dy, 0), min(w, w-dx), min(h, h-dy)
            if left < right and top < bottom:
                shifted = Image.new("L", img.size)
                shifted.paste(img.crop((left, top, right, bottom)), (left+dx, top+dy))
                result = ImageChops.lighter(result, shifted)
    return result


def compare(photo, ref_a, ref_b, model_a, model_b, ignore, radius):
    if type(radius) is not int or not 0 <= radius <= 12:
        raise ValueError("choose a predeclared tolerance of 0–12 px at this canvas size")
    a, b = seam(ref_a, ref_b, ignore), seam(model_a, model_b, ignore)
    if not count(a) or not count(b):
        raise ValueError("no visible shared boundaries in one or both mask pairs")
    from_ref = ImageChops.darker(a,disk_expand(b,radius))
    from_model = ImageChops.darker(b,disk_expand(a,radius))
    im = Image.blend(photo, Image.new("RGB", photo.size, "#202632"), .35)
    im.paste("#ffb648", mask=a)
    im.paste("#57d9ff", mask=b)
    im.paste("#dff8d5", mask=ImageChops.darker(a,b))
    return im, {
        "canvas_px": list(photo.size), "chosen_budget_px": radius,
        "reference_seam_pixels": count(a), "model_seam_pixels": count(b),
        "exact_overlap_px": count(ImageChops.darker(a,b)),
        "reference_seam_within_budget": round(count(from_ref)/count(a),6),
        "model_seam_within_budget": round(count(from_model)/count(b),6),
        "ignored_pixels": count(ignore),
        "note": "Visible A-B boundary only; this is not a color match or a calibrated camera fit."
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("photo","render","photo_a","photo_b","render_a","render_b","out"):
        p.add_argument(key, type=Path)
    p.add_argument("--ignore", type=Path)
    p.add_argument("--budget-px", type=int, required=True)
    a = p.parse_args()
    try:
        im = read(a.photo,"RGB")
        if read(a.render,"RGB").size != im.size:
            raise ValueError("render and reference canvases differ; match framing without stretching")
        masks = [mask(path, im.size) for path in (a.photo_a,a.photo_b,a.render_a,a.render_b)]
        ignore = mask(a.ignore, im.size) if a.ignore else Image.new("L", im.size)
        overlay, report = compare(im,*masks,ignore,a.budget_px)
        a.out.mkdir(parents=True,exist_ok=True)
        overlay.save(a.out/"boundary.png")
        (a.out/"boundary.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    except (OSError, ValueError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
