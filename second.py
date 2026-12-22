import bpy as b,numpy as np,os
from mathutils import Matrix,Vector
for ok,src,dst in [(1,'Okk-R02','Okk-R03b'),(0,'Brando-R12','Brando-R13b')]:
 b.ops.wm.open_mainfile(filepath=os.path.abspath(src+'.blend'))
 s=b.context.scene
 if ok:
  brow=next(o for o in s.objects if 'expressive M' in o.name)
  stroke=next(o for o in s.objects if 'downward brow' in o.name)
  for sign in [-1,1]:
   o=brow.copy();o.data=brow.data.copy();s.collection.objects.link(o);o.name='Eye '+('Left' if sign<0 else 'Right')
   o.data.splines.clear();o.data.bevel_depth=.023;o.data.use_fill_caps=True
   for coords in [[(.225,-.385,2.495),(.15,-.423,2.43),(.078,-.445,2.374),(.014,-.45,2.34)],[(.15,-.418,2.437),(.151,-.435,2.38),(.16,-.438,2.31)]]:
    sp=o.data.splines.new('POLY');sp.points.add(len(coords)-1)
    for a,(x,y,z) in zip(sp.points,coords):a.co=(sign*(x+.012),y,z+(.009 if sign<0 else 0),1)
  for o in [brow,stroke]:b.data.objects.remove(o,do_unlink=True)
 for o in list(s.objects):
  if o.type not in ['MESH','CURVE'] or 'floor' in o.name:continue
  if ok:
   head=any(k in o.name for k in ['hood','horn','face','frown','tongue','tooth','Eye '])
   o.matrix_world=Matrix.Translation((0,0,.09 if head else 0))@Matrix.Diagonal((.95 if head else .81,.95 if head else .91,1 if head else 1.12,1))@o.matrix_world
  else:
   m=o.matrix_world.copy();mi=m.inverted()
   def warp(a):
    x,y,z=m@Vector(a[:3]);w=min(1,max(0,(z-.12)/.73))
    fx=np.interp(z,[0,.17,.55,.83,1.1,1.6,2,2.4,2.72,2.85],[1.17,1.17,1.11,1.15,1.09,1,1.04,1.03,1.17,1.05])
    fy=np.interp(z,[0,1.85,2.15,2.48,2.74,3],[1,1,1.14,1.12,1.19,1])
    fx*=float(np.interp(z,[0,.13,.33,.8,.92,1.16,1.5,2,2.12,2.55,2.7,2.84],[1.22,1.2,1.11,1.18,1.13,1.0,1,1,1,1.13,1.19,1]))
    if z<.95:
     x=x*(1-.07*min(1,abs(x)/.32)*min(1,z/.4))
    return mi@Vector((x*fx,y*fy,z+.145*w))
   if o.type=='MESH':
    for v in o.data.vertices:v.co=warp(v.co)
    o.data.update()
   else:
    for sp in o.data.splines:
     for a in sp.points:a.co=(*warp(a.co),a.co.w)
     for a in sp.bezier_points:a.co=warp(a.co)
 b.context.view_layer.update()
 cam=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('Front'));s.camera=cam
 cam.location.z=1.57 if ok else 1.75;cam.data.ortho_scale=3.55 if ok else 3.94
 s.render.resolution_x=420;s.render.resolution_y=640;s.render.resolution_percentage=100
 s.render.filepath='//'+dst+'.png'
 out=os.path.abspath(dst+'.blend');b.ops.wm.save_as_mainfile(filepath=out,compress=True)
 b.ops.wm.open_mainfile(filepath=out);s=b.context.scene
 print('AUDIT',dst,list(b.utils.blend_paths()),[i.name for i in b.data.images if i.packed_file],flush=True)
 for o in s.objects:
  if 'floor' in o.name or 'pile' in o.name:o.hide_render=True
 s.render.engine='CYCLES';s.cycles.samples=3;s.cycles.use_denoising=True;s.cycles.device='CPU';s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
 b.ops.render.render(write_still=True)
