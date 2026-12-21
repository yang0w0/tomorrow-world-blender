from pathlib import Path
import sys,json,hashlib,math
import bpy as b, bmesh
from mathutils import Vector
P=Path(__file__).resolve().parent
src=P/'Brando-R04.blend'; out=P/'Brando-R05.blend'
b.ops.wm.open_mainfile(filepath=str(src))
s=b.context.scene
def ss(a,c,t):
 q=max(0,min(1,(t-a)/(c-a)));return q*q*(3-2*q)
def profile(t,keys):
 if t<=keys[0][0]:return keys[0][1]
 for (a,l),(c,r) in zip(keys,keys[1:]):
  if t<=c:return l+(r-l)*ss(a,c,t)
 return keys[-1][1]
def form(p):
 x,y,z=p; a=abs(x)
 # Lower the center of the cloth saddle, with an uninterrupted V taper to the hips.
 # Fade on the rear so the tail's insertion is not dragged.
 waist=(1-ss(.025,.41,a))*(1-.62*ss(.08,.27,y))
 dz=profile(z,((0,0),(.20,0),(.39,.043),(.61,.138),(.82,.215),(.98,.115),(1.20,0)))
 # Straighter shin exterior while preserving the sole width and the inside-leg break.
 side=ss(.135,.39,a)*profile(z,((0,0),(.12,0),(.27,.035),(.50,.056),(.72,.022),(.96,0)))
 # Shorten toe box toward the ankle, with the heel and sole levels fixed.
 tip=.095*(1-ss(.045,.40,z))*(1-ss(-.38,-.06,y))
 return Vector((x+math.copysign(side,x),y+tip,z-waist*dz))
def snap(o):
 return [tuple(o.matrix_world@v.co) for v in o.data.vertices]
body=b.data.objects['Suit | continuous torso and two tapered cloth legs']
before=snap(body)
toe=[o for o in b.data.objects if o.name.startswith('Paw claw ')]
assert len(toe)==8
fib=[o for o in b.data.objects if o.type=='CURVE' and o.name.startswith(body.name)]
assert len(fib)==1
b.context.view_layer.update()
for o in [body,*toe,*fib]:
 M=o.matrix_world.copy(); I=M.inverted()
 if o.type=='MESH':
  for v in o.data.vertices:
   a=M@v.co
   if a.z<1.20:v.co=I@form(a)
  o.data.update()
 else:
  for spl in o.data.splines:
   for pt in spl.points:
    a=M@pt.co.to_3d()
    if a.z<1.20:
     q=I@form(a);pt.co=(*q,pt.co.w)
b.context.view_layer.update()
after=snap(body)
assert all(a==c for a,c in zip(before,after) if a[2]>=1.20)
assert abs(min(v[2] for v in before)-min(v[2] for v in after))<1e-6
front_before=min(v[1] for v in before if v[2]<.18)
front_after=min(v[1] for v in after if v[2]<.18)
assert .045<front_after-front_before<.12
core=[i for i,p in enumerate(before) if abs(p[0])<.025 and .76<p[2]<.84 and p[1]<.07]
assert core, 'Center hem samples'
drop=sum(before[i][2]-after[i][2] for i in core)/len(core)
assert .15<drop<.24
bm=bmesh.new();bm.from_mesh(body.data);assert all(e.is_manifold for e in bm.edges);bm.free()
assert not b.data.libraries and not [i for i in b.data.images if i.source=='FILE']
s['Revision']='R05: continuous lower hem reshaped into a shallow V, straighter inner/outer leg profile and shorter forward toe box. R04 hood preserved. User markup drives the lower silhouette.'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
b.ops.wm.open_mainfile(filepath=str(out));s=b.context.scene
assert snap(b.data.objects['Suit | continuous torso and two tapered cloth legs'])==after
cams={k:b.data.objects[k+' | orthographic review'] for k in ('Front','Oblique','Side','Rear')}
qa=dict(reopened=True,source=src.name,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),manifold=True,sole_height_unchanged=True,toe_retraction=front_after-front_before,center_hem_drop=drop,head_and_upper_torso_protected=True,same_model_cameras=True,real_photo_camera_calibrated=False)
(P/'Brando-R05-QA.json').write_text(json.dumps(qa,indent=2),encoding='utf-8')
for n,c in cams.items():
 s.camera=c;s.render.filepath=str(P/f'Brando-R05-{n}.png');b.ops.render.render(write_still=True)

