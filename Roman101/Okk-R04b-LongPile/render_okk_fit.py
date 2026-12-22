import bpy
from pathlib import Path
P=Path.cwd();sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=9;sc.cycles.use_denoising=True;sc.render.resolution_x=650;sc.render.resolution_y=740;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.threads_mode='FIXED';sc.render.threads=3
for camname,view in [('Side','Side'),('Back','Rear')]:
 c=bpy.data.objects[camname];c.data.ortho_scale*=1.16 if c.data.type=='ORTHO' else 1
 if c.data.type!='ORTHO':c.data.lens/=1.16
 sc.camera=c;sc.render.filepath=str(P/f'Okk-R04b-{view}-Fit.png');bpy.ops.render.render(write_still=True)
