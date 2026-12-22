import bpy
from pathlib import Path
p=Path(__file__).resolve().parent
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.image_settings.file_format='PNG'
s.render.resolution_x=810;s.render.resolution_y=894;s.render.resolution_percentage=100
for view in ['Front','Side','Rear']:
 cam=bpy.data.objects.get(view);assert cam,view;s.camera=cam
 s.render.filepath=str(p/f'R08-{view}.png');bpy.ops.render.render(write_still=True)
