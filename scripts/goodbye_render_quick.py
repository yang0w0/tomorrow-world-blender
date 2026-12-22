import bpy
from pathlib import Path
p=Path(__file__).resolve().parent
s=bpy.context.scene;s.render.resolution_percentage=65;s.cycles.samples=4;s.cycles.use_denoising=True
for view in ('Front','Side','Rear'):
 s.camera=bpy.data.objects[view];s.render.filepath=str(p/f'Goodbye-R05-{view}.png');bpy.ops.render.render(write_still=True)
