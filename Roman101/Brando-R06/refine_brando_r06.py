"""Refine fitted head/body proportions. Run with Blender 5.2 in background."""
from pathlib import Path
import bpy as b, bmesh, json, hashlib
from mathutils import Vector
P=Path(__file__).resolve().parent
src=P/'Brando-R05.blend'; out=P/'Brando-R06.blend'
b.ops.wm.open_mainfile(filepath=str(src))
s=b.context.scene
def ss(t):
 t=max(0.,min(1.,t));return t*t*(3.-2.*t)
def torso(a):
 x,y,z=a
 w=ss((z-.94)/.49)
 side=.11*w*(1-.26*ss((z-1.54)/.47))
 return Vector((x*(1-side),y,z-.105*ss((z-.98)/.98)))
def head(a):
 x,y,z=a
 return Vector((x,y,1.962-.105+1.15*(z-1.962)))
def horn(a):
 x,y,z=a
 # Move the entire horn from its mount; don't lengthen the ornament.
 return Vector((x,y,z+(-.105+.15*(2.696-1.962))))
def arm(a):
 x,y,z=a
 # Translate the sleeve inward; transfer the shoulder drop smoothly.
 return Vector((x-(.039 if x>0 else -.039),y,z-.065-.037*ss((z-1.40)/.64)))
def crest(a):
 q=torso(a);h=head(a)
 return q.lerp(h,ss((a.z-1.95)/.38))
def snap(o):
 return [tuple(o.matrix_world@v.co) for v in o.data.vertices]
hood=b.data.objects['Separate fabric hood | scalloped fringe']
suit=b.data.objects['Suit | continuous torso and two tapered cloth legs']
base=snap(suit); old_h=snap(hood)
protected={o.name:snap(o) for o in b.data.objects if o.type=='MESH' and (o.name.startswith('Paw claw ') or o.name.startswith('Tapered curved tail'))}
groups={}
headpref=('Separate fabric hood','Head side plush point','Forehead ice pointed','Blue drooping eyelid','Ivory sclera','Lower dark pupil','Pale embroidered brow','Pink cheek nuance','Wide scalloped ivory grin')
armpref=('Suit | seamless elbow','Pink raised','Sewn fabric toe lobe','Soft claw tip')
cams={k:b.data.objects[k+' | orthographic review'] for k in ('Front','Oblique','Side','Rear')}
def renders(label,views):
 s=b.context.scene
 s.render.resolution_percentage=85
 s.cycles.samples=min(20,s.cycles.samples)
 s.cycles.use_denoising=True
 for n in views:
  s.camera=b.data.objects[n+' | orthographic review']; s.render.filepath=str(P/f'{label}-{n}.png'); b.ops.render.render(write_still=True)
if '--' in __import__('sys').argv and 'baseline' in __import__('sys').argv:
 renders('Before',('Front','Side'))
else:
 for o in b.data.objects:
  n=o.name
  f=(head if n.startswith(headpref) else horn if n.startswith('Ice lightning horn') else arm if n.startswith(armpref) else torso if n.startswith(suit.name) or n.startswith('Chest ice') else crest if n.startswith('Tail dorsal padded crest') and int(n.split()[-1])<=8 else None)
  if f is None: continue
  groups[n]=f.__name__
  assert o.data.users==1
  M=o.matrix_world.copy(); I=M.inverted()
  if o.type=='MESH':
   for v in o.data.vertices:
    q=M@v.co; w=f(q)
    if (w-q).length>1e-8:v.co=I@w
   o.data.update()
  else:
   assert o.type=='CURVE'
   for sp in o.data.splines:
    for t in sp.points:
     q=M@t.co.to_3d(); w=f(q)
     if (w-q).length>1e-8:t.co=(*(I@w),t.co.w)
 new=snap(suit); new_h=snap(hood)
 assert all(a==c for a,c in zip(base,new) if a[2]<=.94)
 for name,vv in protected.items():assert vv==snap(b.data.objects[name])
 for mesh in (hood,suit):
  bm=bmesh.new();bm.from_mesh(mesh.data);assert all(e.is_manifold for e in bm.edges);bm.free()
 def span(v,i):return max(q[i] for q in v)-min(q[i] for q in v)
 def upper_width(v,sel):return span([v[i] for i,a in enumerate(base) if sel(a)],0)
 sel=lambda a:1.25<a[2]<1.61
 qa=dict(reference='Physical front and oblique photographs, customer PDF pp. 36–37; photos not metrically camera matched',hood_height_before=span(old_h,2),hood_height_after=span(new_h,2),torso_mid_width_before=upper_width(base,sel),torso_mid_width_after=upper_width(new,sel),maximum_shoulder_drop=.105,below_hem_protected=True,neck_overlap_before=max(p[2] for p in base)-min(p[2] for p in old_h),neck_overlap_after=max(p[2] for p in new)-min(p[2] for p in new_h),manifold=True,objects=groups)
 assert qa['neck_overlap_after']>.14
 assert not b.data.libraries and not [i for i in b.data.images if i.source=='FILE' and not i.packed_file]
 s['Revision']='R06: taller hood, shorter and narrower trunk, protected R05 lower silhouette and feet. Physical photo proportions used qualitatively.'
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
 b.ops.wm.open_mainfile(filepath=str(out))
 assert snap(b.data.objects['Separate fabric hood | scalloped fringe'])==new_h
 assert snap(b.data.objects['Suit | continuous torso and two tapered cloth legs'])==new
 qa.update(reopened=True,source=src.name,sha256=hashlib.sha256(out.read_bytes()).hexdigest())
 (P/'Brando-R06-QA.json').write_text(json.dumps(qa,indent=2),encoding='utf-8')
 renders('Brando-R06',('Front','Side','Oblique','Rear'))
