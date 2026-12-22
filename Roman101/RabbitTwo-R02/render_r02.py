import bpy,pathlib
p=pathlib.Path(__file__).resolve().parent
s=bpy.context.scene;s.render.resolution_percentage=84;s.cycles.samples=8;s.cycles.use_denoising=True
for view in ("Front","Side","Rear"):
 s.camera=bpy.data.objects[view];s.render.filepath=str(p/("RabbitTwo-R02-"+view+".png"));bpy.ops.render.render(write_still=True)
