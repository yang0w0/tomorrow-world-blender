import bpy,sys,os
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:]
sc=bpy.data.scenes['4K 成片 - Cycles']
bpy.context.window.scene=sc
sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True
sc.render.resolution_x=1100;sc.render.resolution_y=618;sc.render.resolution_percentage=100
sc.render.film_transparent=False
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='8'
sc.render.use_persistent_data=True
shots=[('LF · 观众左侧看全大屏',165,'Main'),('LF · 斜看舞台与 FOH',165,'Venue'),('LF · 中控台及三组纵列',165,'FOH'),('LF · 观众左侧看全大屏',40,'Early')]
for camera,frame,name in shots:
 if len(a)>1 and name not in a[1:]:continue
 sc.camera=bpy.data.objects[camera]
 sc.frame_set(frame)
 sc.render.filepath=str(Path(a[0])/f'Beijing-Lightning-R02-{name}.png')
 bpy.ops.render.render(write_still=True)
