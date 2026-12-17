"""Read-only inventory and optional handoff gates for Blender scenes."""
import argparse
import json
import sys

import bpy

cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument("--standalone", action="store_true",
                 help="fail on external images, sounds, clips, fonts, volumes or linked Blender libraries")
cli.add_argument("--no-media", action="store_true",
                 help="reject imported media, including packed photos, textures, clips and sounds")
cli.add_argument("--require-camera", action="store_true", help="require an active camera in the current scene")
cli.add_argument("--require-single-scene", action="store_true", help="require exactly one scene")
cli.add_argument("--forbid-name", action="append", default=[], help="optional object name substring to reject; repeatable")
args = cli.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
scene = bpy.context.scene
bpy.context.view_layer.update()
meshes = [o for o in scene.objects if o.type == "MESH"]
editable = [o for o in scene.objects if o.type in
            {"MESH", "CURVE", "CURVES", "SURFACE", "META", "FONT", "POINTCLOUD", "VOLUME",
             "GREASEPENCIL"}]
images = [i for i in bpy.data.images if i.source not in {"GENERATED", "VIEWER"}]
libraries = [i.name for i in bpy.data.libraries]
sounds = list(bpy.data.sounds)
clips = list(bpy.data.movieclips)

def packed(block):
    return bool(getattr(block, "packed_file", None) or getattr(block, "packed_files", None))

external_images = [i.name for i in images if i.filepath and not packed(i)]
external_sounds = [s.name for s in sounds if s.filepath and not packed(s)]
external_clips = [m.name for m in clips if m.filepath]
external_fonts = [f.name for f in bpy.data.fonts if f.filepath not in ("", "<builtin>") and not packed(f)]
external_volumes = [v.name for v in bpy.data.volumes if v.filepath]
audit = {
    "scene_count": len(bpy.data.scenes),
    "camera_count": sum(o.type == "CAMERA" for o in scene.objects),
    "meshes": len(meshes),
    "editable_geometry": len(editable),
    "visible_base_triangles": sum(sum(len(p.vertices)-2 for p in o.data.polygons)
                                  for o in meshes if o.visible_get()),
    "groom": [{"curves": len(o.data.curves), "visible_in_active_view": o.visible_get(),
               "render_hidden": o.hide_render} for o in scene.objects if o.type == "CURVES"],
    "source_images": [i.name for i in images], "external_images": external_images,
    "linked_libraries": libraries, "movie_clips": len(clips), "sounds": len(sounds),
    "external_sounds": external_sounds, "external_clips": external_clips,
    "external_fonts": external_fonts, "external_volumes": external_volumes,
}
print(json.dumps(audit, ensure_ascii=False), flush=True)
if not editable and not any(o.instance_collection for o in scene.objects):
    raise RuntimeError("No editable geometry or collection instances found in the current scene")
if args.require_camera and not scene.camera:
    raise RuntimeError("No active camera in current scene")
if args.require_single_scene and len(bpy.data.scenes) != 1:
    raise RuntimeError("Expected exactly one scene")
if args.standalone and any((libraries, external_images, external_sounds, external_clips,
                            external_fonts, external_volumes)):
    raise RuntimeError("External dependency found; inspect JSON inventory")
if args.no_media and any((images, clips, sounds)):
    raise RuntimeError("Media was found despite --no-media")
forbidden = [o.name for o in scene.objects if any(x in o.name for x in args.forbid_name)]
if forbidden:
    raise RuntimeError("Excluded object names found: " + ", ".join(forbidden))
