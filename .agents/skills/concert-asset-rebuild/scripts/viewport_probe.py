"""Read-only Blender viewport trajectory timing, one JSON record on stdout."""
import argparse
import json
import math
from pathlib import Path
import platform
from statistics import median
import sys
import time

import bpy
import gpu
from mathutils import Matrix, Quaternion, Vector


def config():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode", choices=("gui", "offscreen"), required=True)
    p.add_argument("--shading", choices=("SOLID", "MATERIAL"), default="SOLID")
    p.add_argument("--samples", type=int, default=32)
    p.add_argument("--warmup", type=int, default=8)
    p.add_argument("--width", type=int, default=1024, help="offscreen width")
    p.add_argument("--height", type=int, default=576, help="offscreen height")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if not 3 <= a.samples <= 200 or not 0 <= a.warmup <= 40:
        p.error("samples must be 3–200 and warmup 0–40 (use >=30 samples for acceptance)")
    if not 64 <= a.width <= 3840 or not 64 <= a.height <= 2160:
        p.error("unsupported offscreen dimensions")
    if bpy.app.background != (a.mode == "offscreen"):
        p.error("use -b only with --mode offscreen")
    if a.mode == "offscreen" and a.shading != "SOLID":
        p.error("offscreen probe supports SOLID only")
    return a


def summary(values):
    ordered = sorted(values)
    return dict(n=len(values), median_ms=round(median(values), 3),
                p95_ms=round(ordered[math.ceil(len(values) * .95) - 1], 3),
                max_ms=round(ordered[-1], 3),
                over_50ms=sum(x > 50 for x in values))


def trajectory(action, t, loc, rot, dist):
    delta = math.sin(2 * math.pi * t)
    if action == "orbit":
        rot = Quaternion((0, 0, 1), .55 * delta) @ rot
    elif action == "pan":
        loc = loc + rot @ Vector((.13 * dist * delta, .035 * dist * delta, 0))
    else:
        dist = dist * (1.0 + .38 * delta)
    return loc, rot, dist


def bench(a):
    screen = bpy.context.screen
    area = max((x for x in screen.areas if x.type == "VIEW_3D"),
               key=lambda x: x.width * x.height, default=None) if screen else None
    if area is None:
        raise RuntimeError("save the input with a 3D Viewport workspace and reopen it")
    region = next(r for r in area.regions if r.type == "WINDOW")
    sp = area.spaces.active
    rv = sp.region_3d
    scene, layer = bpy.context.scene, bpy.context.view_layer
    original_view = (rv.view_location.copy(), rv.view_rotation.copy(), rv.view_distance,
                     rv.view_perspective, sp.shading.type, sp.overlay.show_overlays)
    start = original_view[:3]
    if start[2] <= 0:
        raise RuntimeError("saved view distance must be positive")
    is_gui = a.mode == "gui"
    w, h = (region.width, region.height) if is_gui else (a.width, a.height)
    results = {}
    off = None
    sp.shading.type = a.shading
    sp.overlay.show_overlays = False
    try:
        rv.view_perspective = "PERSP"
        if not is_gui:
            gpu.init()
            off = gpu.types.GPUOffScreen(w, h)
            # Use a fixed perspective projection from the saved viewport lens.
            # This exercises navigation even in scenes with orthographic or no cameras.
            near, far = sp.clip_start, sp.clip_end
            fx = 2 * sp.lens / 36.0
            projection = Matrix(((fx, 0, 0, 0), (0, fx*w/h, 0, 0),
                                 (0, 0, -(far+near)/(far-near), -2*far*near/(far-near)),
                                 (0, 0, -1, 0)))
        for action in ("orbit", "pan", "zoom"):
            times = []
            for i in range(a.warmup + a.samples):
                loc, rot, dist = trajectory(action, (i-a.warmup)/a.samples, *start)
                if is_gui:
                    with bpy.context.temp_override(window=bpy.context.window,
                                                   area=area, region=region):
                        t0 = time.perf_counter()
                        rv.view_location, rv.view_rotation, rv.view_distance = loc, rot, dist
                        area.tag_redraw()
                        if "FINISHED" not in bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP",
                                                                     iterations=1):
                            raise RuntimeError("window redraw failed")
                else:
                    eye = loc + rot @ Vector((0, 0, dist))
                    view = (Matrix.Translation(eye) @ rot.to_matrix().to_4x4()).inverted()
                    t0 = time.perf_counter()
                    off.draw_view3d(scene, layer, sp, region, view, projection,
                                    do_color_management=False, draw_background=True)
                    with off.bind():
                        gpu.state.active_framebuffer_get().read_color(w//2, h//2, 1, 1,
                                                                      4, 0, "FLOAT")
                elapsed = (time.perf_counter() - t0) * 1000
                if i >= a.warmup:
                    times.append(elapsed)
            results[action] = summary(times)
        return dict(file=Path(bpy.data.filepath).name, mode=a.mode, os=platform.platform(),
                    blender=bpy.app.version_string, gpu=gpu.platform.renderer_get(),
                    driver=gpu.platform.version_get(), display=[w, h],
                    frame=scene.frame_current, shading=a.shading, overlays=False,
                    view_location=list(start[0]), view_rotation=list(start[1]),
                    view_distance=start[2], lens_mm=sp.lens, projection="gui perspective" if is_gui else "fixed 36 mm reference gate",
                    warmup=a.warmup, timings=results)
    finally:
        if off is not None:
            off.free()
        (rv.view_location, rv.view_rotation, rv.view_distance, rv.view_perspective,
         sp.shading.type, sp.overlay.show_overlays) = original_view
        area.tag_redraw()


def emit(a):
    print("VIEWPORT_RESULT " + json.dumps(bench(a), ensure_ascii=False), flush=True)


def main():
    a = config()
    if a.mode == "offscreen":
        emit(a)
        return

    def timed():
        try:
            emit(a)
        except Exception as e:
            print("VIEWPORT_ERROR " + repr(e), file=sys.stderr, flush=True)
        finally:
            bpy.ops.wm.quit_blender()
        return None

    bpy.app.timers.register(timed, first_interval=3.0)


if __name__ == "__main__":
    main()
