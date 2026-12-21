from pathlib import Path
from mathutils import Vector
import bpy
s=bpy.context.scene
s.render.engine='BLENDER_WORKBENCH'
s.display.shading.light='FLAT'
s.display.shading.color_type='MATERIAL'
s.display.shading.background_type='VIEWPORT'
s.display.shading.background_color=(0.012,0.020,0.052)
s.render.resolution_percentage=100
s.render.resolution_x=640
s.render.resolution_y=360
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.camera.rotation_euler=(Vector((0,1,16))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.ortho_scale=65
folder=Path(bpy.data.filepath).resolve().parent/'video_frames'
for i,f in enumerate(range(73,361,3)):
 s.frame_set(f);s.render.filepath=str(folder/f'f{i:04}.png');bpy.ops.render.render(write_still=True)
