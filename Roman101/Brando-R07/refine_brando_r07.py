from pathlib import Path
import bpy as b, bmesh, json, hashlib, sys
from mathutils import Vector
P=Path(__file__).resolve().parent
src=P/'Brando-R06.blend'; out=P/'Brando-R07.blend'
b.ops.wm.open_mainfile(filepath=str(src))
s=b.context.scene
def clamp(t):return max(0.,min(1.,t))
def ss(t):
 t=clamp(t);return t*t*(3.-2.*t)
def leg_offset(z):return .145*ss((z-.12)/.66)
def body(a):
 x,y,z=a;return Vector((x,y,z+leg_offset(z)))
def bonnet(a):
 x,y,z=a
 level=clamp((z-1.857)/.952)
 width=.965-.14*level
 return body(Vector((x*width,y*.95,1.857+.91*(z-1.857)+.017)))
headpref=('Separate fabric hood','Head side plush point','Forehead ice pointed','Blue drooping eyelid','Ivory sclera','Lower dark pupil','Pale embroidered brow','Pink cheek nuance','Wide scalloped ivory grin')
def crest(a):return body(a).lerp(bonnet(a),ss((a.z-1.91)/.51))
hood=b.data.objects['Separate fabric hood | scalloped fringe']
suit=b.data.objects['Suit | continuous torso and two tapered cloth legs']
mark=b.data.objects['Chest ice lightning fabric applique']
def snap(o):return [tuple(o.matrix_world@v.co) for v in o.data.vertices]
def extent(v,i):
 return max(a[i] for a in v)-min(a[i] for a in v)
def widthzone(v,lo,hi):
 bot=min(a[2] for a in v);h=extent(v,2)
 return extent([a for a in v if lo<(a[2]-bot)/h<hi],0)
old_hood=snap(hood);old_suit=snap(suit);old_mark=snap(mark)
def renders(label, views):
 sc=b.context.scene
 sc.render.resolution_percentage=85
 sc.cycles.samples=min(18,sc.cycles.samples)
 sc.cycles.use_denoising=True
 for n in views:
  sc.camera=b.data.objects[n+' | orthographic review']
  sc.render.filepath=str(P/f'{label}-{n}.png')
  b.ops.render.render(write_still=True)
if 'baseline' in sys.argv:
 renders('Before',('Front','Side'));sys.exit(0)
# Keep pre-edit surface available while fitting the fabric applique to the belly.
dg=b.context.evaluated_depsgraph_get()
ev=suit.evaluated_get(dg); M=ev.matrix_world.copy(); I=M.inverted()
def front(x,z):
 hit,v,_,_=ev.ray_cast(I@Vector((x,-2,z)),(I.to_3x3()@Vector((0,1,0))).normalized())
 return (M@v).y if hit else None
mark_center=(min(v[2] for v in old_mark)+max(v[2] for v in old_mark))/2
mark_x=(min(v[0] for v in old_mark)+max(v[0] for v in old_mark))/2
fitted=[]
MM=mark.matrix_world.copy();MI=MM.inverted()
for v in mark.data.vertices:
 a=MM@v.co
 x=mark_x+1.15*(a.x-mark_x)
 z=mark_center+.86*(a.z-mark_center)-.015
 ya,yb=front(a.x,a.z),front(x,z)
 assert ya is not None and yb is not None, (a,x,z)
 fitted.append(MI@body(Vector((x,a.y+yb-ya,z))))
for v,q in zip(mark.data.vertices,fitted):v.co=q
mark.data.update()
for o in b.data.objects:
 if o==mark or o.type not in {'MESH','CURVE'}:continue
 n=o.name;mw=o.matrix_world.copy();inv=mw.inverted()
 if n.startswith('Ice lightning horn'):
  # Keep each horn's shape; shift from its attachment point.
  coords=snap(o); zmin=min(q[2] for q in coords)
  mount=[q for q in coords if q[2]-zmin<.04]
  a=Vector(tuple(sum(q[i] for q in mount)/len(mount) for i in range(3)))
  delta=bonnet(a)-a
  def fn(q):return q+delta
 elif n.startswith(headpref):fn=bonnet
 elif n.startswith('Tail dorsal padded crest') and int(n.split()[-1])<=5:fn=crest
 else:fn=body
 if o.type=='MESH':
  assert o.data.users==1
  for v in o.data.vertices:
   q=mw@v.co;r=fn(q)
   if (r-q).length>1e-8:v.co=inv@r
  o.data.update()
 else:
  assert o.data.users==1
  for spl in o.data.splines:
   for pt in spl.points:
    q=mw@pt.co.to_3d();r=fn(q)
    if (r-q).length>1e-8:pt.co=(*(inv@r),pt.co.w)
new_hood=snap(hood);new_mark=snap(mark);new_suit=snap(suit)
for mesh in (suit,hood):
 bm=bmesh.new();bm.from_mesh(mesh.data);assert all(e.is_manifold for e in bm.edges);bm.free()
assert all(a==c for a,c in zip(old_suit,new_suit) if a[2]<=.12)
assert abs(min(x[2] for x in old_suit)-min(x[2] for x in new_suit))<1e-6
assert max(x[2] for x in new_suit)-min(x[2] for x in new_hood)>.15
assert not b.data.libraries and not [i for i in b.data.images if i.source=='FILE' and not i.packed_file]
s['Revision']='R07: narrower-top trapezoid hood, shorter/wider fitted lightning applique, and extended lower leg. Physical photos qualitative only.'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
b.ops.wm.open_mainfile(filepath=str(out))
assert snap(b.data.objects['Chest ice lightning fabric applique'])==new_mark
assert snap(b.data.objects['Separate fabric hood | scalloped fringe'])==new_hood
qa=dict(source=src.name,reopened=True,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),hood_height_factor=extent(new_hood,2)/extent(old_hood,2),hood_upper_width_factor=widthzone(new_hood,.65,.85)/widthzone(old_hood,.65,.85),hood_lower_width_factor=widthzone(new_hood,.20,.45)/widthzone(old_hood,.20,.45),applique_width_before=extent(old_mark,0),applique_width_after=extent(new_mark,0),applique_height_before=extent(old_mark,2),applique_height_after=extent(new_mark,2),leg_extension_max=.145,sole_protected=True,manifold=True,matched_camera_model_comparison=True,photo_calibrated=False)
(P/'Brando-R07-QA.json').write_text(json.dumps(qa,indent=2),encoding='utf-8')
renders('Brando-R07',('Front','Side','Oblique','Rear'))
