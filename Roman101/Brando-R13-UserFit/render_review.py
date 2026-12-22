import bpy,math,pathlib,sys
from mathutils import Vector
root=pathlib.Path(__file__).parent
scene=bpy.context.scene
print('CAMERAS',[(o.name,tuple(o.location)) for o in bpy.data.objects if o.type=='CAMERA'])
# Use same original scene and exact virtual camera poses for before/after.
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.render.resolution_x=720
scene.render.resolution_y=900
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
cam=bpy.data.objects.new('Review camera temporary',bpy.data.cameras.new('Review camera temporary'))
scene.collection.objects.link(cam);scene.camera=cam
cam.data.type='ORTHO';cam.data.ortho_scale=3.75
target=Vector((0,0,1.60))
for name,az in [('front',0),('oblique',-37.7074),('side',90),('rear',180)]:
 a=math.radians(az);cam.location=target+Vector((math.sin(a)*7,-math.cos(a)*7,.086))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=str(root/(pathlib.Path(bpy.data.filepath).stem+'-'+name+'.png'))
 bpy.ops.render.render(write_still=True)
