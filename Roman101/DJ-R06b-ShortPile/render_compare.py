import bpy
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent
def render(src, label, views):
 bpy.ops.wm.open_mainfile(filepath=str(p/src))
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.image_settings.file_format='PNG'
 s.render.resolution_x=810;s.render.resolution_y=894;s.render.resolution_percentage=100
 for view in views:
  cam=bpy.data.objects.get('Front' if view=='detail' else view)
  assert cam,view;s.camera=cam
  if view=='detail':
   # Identical close-up of head and torso for material review.
   orig=cam.location.copy();scale=cam.data.ortho_scale
   cam.location+=cam.matrix_world.to_quaternion()@Vector((0,.48,0))
   cam.data.ortho_scale=scale*.49
   s.render.resolution_x=s.render.resolution_y=900
  s.render.filepath=str(p/f'{label}-{view}.png');bpy.ops.render.render(write_still=True)
  if view=='detail':cam.location=orig;cam.data.ortho_scale=scale
  s.render.resolution_x=810;s.render.resolution_y=894
render('DJ-R06b-ShortPile.blend','R06b',['Front','detail','Side','Rear'])
render('DJ-R05b-PDF-Editable.blend','R05b',['Front','detail'])
