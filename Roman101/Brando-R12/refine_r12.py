from pathlib import Path
import bpy as b, math, json, hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
src=P/'Brando-R10.blend';out=P/'Brando-R12.blend'
b.ops.wm.open_mainfile(filepath=str(src))
D=b.data.objects
hood=D['Separate fabric hood | scalloped fringe'];suit=D['Suit | continuous torso and two tapered cloth legs'];mark=D['Chest ice lightning fabric applique']
def ss(a,c,t):
 q=min(1,max(0,(t-a)/(c-a)));return q*q*(3-2*q)
def snap(o):return [o.matrix_world@v.co for v in o.data.vertices]
def deform(o,f):
 M=o.matrix_world.copy();I=M.inverted()
 if o.type=='MESH':
  for v in o.data.vertices:v.co=I@f(M@v.co)
  o.data.update()
 elif o.type=='CURVE':
  for spl in o.data.splines:
   for pt in spl.points:pt.co=(*(I@f(M@pt.co.to_3d())),pt.co.w)
def do_pile(o,f):
 deform(o,f);p=D.get(o.name+' | directional pile')
 if p:deform(p,f)
def bvh(o):
 dg=b.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);M=e.matrix_world;m=e.to_mesh()
 t=BVHTree.FromPolygons([M@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);e.to_mesh_clear();return t
def ray(t,x,z):
 p,_,_,_=t.ray_cast(Vector((x,-4,z)),Vector((0,1,0)))
 return p.y if p is not None else None
def signed(tree,p):
 q,n,_,d=tree.find_nearest(p);return (p-q).dot(n),q,n
before=snap(suit);oldbvh=bvh(suit);mark0=snap(mark)
# R12: preserve R10 world-X and Y coordinates; change only lower belly height.
# User corrected the previous narrowing: restore the full abdominal width.
# Lower the broad outer hem slightly and lift the rounded central sag,
# blending to unchanged chest, legs, and posterior tail attachment.
def body(p):
 x,y,z=p;ax=abs(x)
 low=ss(.54,.74,z)*(1-ss(.92,1.18,z))
 front=1-ss(.10,.32,y)
 outer=ss(.16,.33,ax)*(1-ss(.45,.53,ax))
 center=1-ss(.07,.31,ax)
 dz=low*front*(.065*center-.075*outer)
 return Vector((x,y,z+dz))
do_pile(suit,body)
b.context.view_layer.update();newbvh=bvh(suit)
# Maintain applique surface seating where edited under its lower edge.
inv=mark.matrix_world.inverted()
for v,q in zip(mark.data.vertices,mark0):
 y0,y1=ray(oldbvh,q.x,q.z),ray(newbvh,q.x,q.z)
 if y0 is not None and y1 is not None:v.co=inv@Vector((q.x,q.y+y1-y0,q.z))
mark.data.update()
# Hood: slight wider lower face, slightly shorter silhouette, preserving neckline.
def h(p):
 x,y,z=p;t=ss(2.015,2.22,z)
 return Vector((x*(1+.075*t),y,z-.04*t*max(0,z-2.015)))
headnames=('Separate fabric hood','Head side plush point','Ice lightning horn','Forehead ice pointed marking','Ivory sclera','Blue drooping eyelid','Lower dark pupil','Pale embroidered brow mark','Pink cheek nuance','Wide scalloped ivory grin')
hood0=snap(hood)
for o in list(D):
 if o.type=='MESH' and o.name.startswith(headnames):do_pile(o,h)
for k in (1,2,3,4):
 deform(D[f'Tail dorsal padded crest {k:02}'],h)
b.context.view_layer.update()
# Subtle eye size update from the supplied thumbnail. Scale the eyelid/sclera/pupil
# together in the plane of each eye; transfer the hood depth so the patch follows curvature.
hbvh=bvh(hood)
for i in (-1,1):
 suffix=f'{i:+d}'
 eyes=[D['Ivory sclera '+suffix],D['Blue drooping eyelid '+suffix],D['Lower dark pupil '+suffix]]
 coords=snap(eyes[0]);cx=(min(p.x for p in coords)+max(p.x for p in coords))/2;cz=(min(p.z for p in coords)+max(p.z for p in coords))/2
 def eye(p):
  x=cx+(p.x-cx)*1.055;z=cz+(p.z-cz)*1.05
  y0,y1=ray(hbvh,p.x,p.z),ray(hbvh,x,z)
  return Vector((x,p.y+(y1-y0 if y0 is not None and y1 is not None else 0),z))
 for o in eyes:do_pile(o,eye)
b.context.view_layer.update()
# Verify crest bases still buried; only fix root vertices on head/body change if needed.
hb=bvh(hood);sb=bvh(suit);tb=bvh(D['Tapered curved tail | flexible plush'])
stats=[]
for j in range(1,14):
 o=D[f'Tail dorsal padded crest {j:02}'];pts=snap(o)
 candidates=[hb,sb] if j in (3,4) else [sb,tb] if j in (7,8) else [hb] if j<3 else [sb] if j<7 else [tb]
 host=min(candidates,key=lambda t:sorted(abs(signed(t,p)[0]) for p in pts)[3])
 nearest=sorted((signed(host,p)[0],i) for i,p in enumerate(pts))[:6];inv=o.matrix_world.inverted()
 for _,idx in nearest:
  dist,q,n=signed(host,pts[idx])
  if dist>-.018:o.data.vertices[idx].co=inv@(q-n*.021)
 o.data.update()
 stats.append((j,sum(signed(host,p)[0]<-.011 for p in snap(o))))
assert all(c>=6 for _,c in stats)
assert all((p-q).length<1e-7 for p,q in zip(before,snap(suit)) if p.z<.49)
# Check that no abdominal point was narrowed relative to R10.
after=snap(suit)
assert max(abs(p.x-q.x) for p,q in zip(before,after))<1e-6
assert max(abs(p.y-q.y) for p,q in zip(before,after))<1e-6
# Public candidate must not contain external or packed reference imagery.
bad=[i.name for i in b.data.images if i.source not in {'GENERATED','VIEWER'} or i.packed_file]
assert not bad,bad
b.context.scene['Revision']='R12: restore original abdominal width, soften bottom arc only; retain previous head-eye revision. User art-direction candidate; not photo-calibrated.'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
b.ops.wm.open_mainfile(filepath=str(out))
qa={'input_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'reopened':True,'leg_and_sole_vertices_below_z_0_49_preserved':True,'crest_buried_counts':stats,'evidence':'user directed abdomen width preservation and less rounded hem; previous head/eye retained','abdominal_x_y_preserved_vs_R10':True,'external_or_packed_reference_images':0,'photo_calibrated':False}
(P/'Brando-R12-QA.json').write_text(json.dumps(qa,indent=2),encoding='utf8')
s=b.context.scene;s.render.resolution_percentage=78;s.cycles.samples=min(7,s.cycles.samples);s.cycles.use_denoising=True
for view in ('Front','Side'):
 s.camera=b.data.objects[view+' | orthographic review'];s.render.filepath=str(P/f'Brando-R12-{view}.png')
 b.ops.render.render(write_still=True)

