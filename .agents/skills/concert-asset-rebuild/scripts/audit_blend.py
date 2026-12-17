"""Run from Blender with --python-exit-code 1. Prints one JSON record; never saves."""
import argparse
import json
import sys

import bpy

cli = argparse.ArgumentParser()
cli.add_argument("--standalone", action="store_true")
args = cli.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
scene = bpy.context.scene
bpy.context.view_layer.update()
meshes = [o for o in scene.objects if o.type == "MESH"]
images = [i.name for i in bpy.data.images if i.source not in {"GENERATED", "VIEWER"}]
libraries = [i.name for i in bpy.data.libraries]
missing = [
    i.name for i in bpy.data.images
    if i.source == "FILE" and i.filepath and not i.packed_file
]
audit = {
    "scene_count": len(bpy.data.scenes),
    "camera_count": sum(o.type == "CAMERA" for o in scene.objects),
    "meshes": len(meshes),
    "visible_base_triangles": sum(
        sum(len(p.vertices)-2 for p in o.data.polygons)
        for o in meshes if o.visible_get()
    ),
    "groom": [
        {"curves": len(o.data.curves), "visible_in_active_view": o.visible_get(),
         "render_hidden": o.hide_render}
        for o in scene.objects if o.type == "CURVES"
    ],
    "source_images": images, "external_images": missing, "linked_libraries": libraries,
    "movie_clips": len(bpy.data.movieclips), "sounds": len(bpy.data.sounds),
}
print(json.dumps(audit, ensure_ascii=False), flush=True)
if not meshes or not scene.camera:
    raise RuntimeError("Model requires editable geometry and an active comparison camera")
if args.standalone:
    if (audit["scene_count"] != 1 or libraries or images or audit["movie_clips"] or audit["sounds"]):
        raise RuntimeError("Standalone asset must be one scene without linked or embedded source media")
    if any(any(k in o.name for k in ("主舞台","鸟巢钢网","观众分区","中控台","彩带海","信号塔")) for o in scene.objects):
        raise RuntimeError("Standalone asset contains concert stage-only objects")
