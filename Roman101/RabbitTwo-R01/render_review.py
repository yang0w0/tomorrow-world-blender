import bpy,pathlib
p=pathlib.Path(__file__).resolve().parent
s=bpy.context.scene
s.cycles.samples=7
s.render.resolution_percentage=73
for cam in ("Front","Three quarter","Side","Rear"):
 s.camera=bpy.data.objects[cam]
 s.render.filepath=str(p/(cam.replace(" ","-")+".png"))
 bpy.ops.render.render(write_still=True)
