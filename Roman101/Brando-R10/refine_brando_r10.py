from pathlib import Path
import bpy as b, bmesh, sys, math, json, hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
src=P/'Brando-R09.blend';out=P/'Brando-R10.blend'
def ss(a,c,t):
 q=min(1,max(0,(t-a)/(c-a)));return q*q*(3-2*q)
def snap(o):return [o.matrix_world@v.co for v in o.data.vertices]
def deform(o,f):
 M=o.matrix_world.copy();I=M.inverted()
 if o.type=='MESH':
  for v in o.data.vertices:v.co=I@f(M@v.co)
  o.data.update()
 else:
  for spl in o.data.splines:
   for pt in spl.points:pt.co=(*(I@f(M@pt.co.to_3d())),pt.co.w)
def do_pile(o,f):
 deform(o,f);p=b.data.objects.get(o.name+' | directional pile')
 if p:deform(p,f)
def bvh(o):
 dg=b.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);M=e.matrix_world
 m=e.to_mesh()
 tree=BVHTree.FromPolygons([M@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons])
 e.to_mesh_clear();return tree
def signed(tree,p):
 q,n,_,d=tree.find_nearest(p)
 return (p-q).dot(n),q,n
def ray(tree,x,z):
 p,_,_,_=tree.ray_cast(Vector((x,-4,z)),Vector((0,1,0)))
 return p.y if p is not None else None
def extent(v,i):
 a=[q[i] for q in v];return max(a)-min(a)
if 'render' in sys.argv:
 b.ops.wm.open_mainfile(filepath=str(out))
 s=b.context.scene;s.render.resolution_percentage=78;s.cycles.samples=min(9,s.cycles.samples);s.cycles.use_denoising=True
 for view in ('Front','Side','Oblique'):
  if view not in sys.argv:continue
  s.camera=b.data.objects[view+' | orthographic review'];s.render.filepath=str(P/f'Brando-R10-{view}.png')
  b.ops.render.render(write_still=True)
 sys.exit(0)
b.ops.wm.open_mainfile(filepath=str(src))
D=b.data.objects;hood=D['Separate fabric hood | scalloped fringe'];suit=D['Suit | continuous torso and two tapered cloth legs'];mark=D['Chest ice lightning fabric applique'];tail=D['Tapered curved tail | flexible plush']
hood_before=snap(hood);suit_before=snap(suit);mark0=snap(mark);face=bvh(hood);before=bvh(suit)
# Replace the R09 double bulge with a single continuous lower block. Pull both outer corners in, rather than adding material.
def torso(p):
 x,y,z=p
 w=ss(.66,.86,z)*(1-ss(1.20,1.52,z))
 wt=ss(.23,.46,abs(x))*w
 # broad vertical flank; confines the pull to the widest parts
 return Vector((x-math.copysign(.091*wt,x),y,z))
do_pile(suit,torso);b.context.view_layer.update()
body=bvh(suit)
m_inv=mark.matrix_world.inverted()
for v,q in zip(mark.data.vertices,mark0):
 y0,y1=ray(before,q.x,q.z),ray(body,q.x,q.z);assert y0 is not None and y1 is not None
 v.co=m_inv@Vector((q.x,q.y+y1-y0,q.z))
mark.data.update()
# Make the visible smile scallops read as separate semicircles without changing head or mouth position.
smile=D['Wide scalloped ivory grin']; old=snap(smile); xl=min(v.x for v in old); xr=max(v.x for v in old)
M=smile.matrix_world.inverted()
verts=[];n=141
for j in range(n):
 t=j/(n-1);xx=xl+(xr-xl)*(.003+.994*t)
 near=sorted(old,key=lambda p:abs(p.x-xx))[:10]
 bot,top=min(p.z for p in near),max(p.z for p in near)
 anchor=min(near,key=lambda p:p.y)
 f=1-(2*t-1)**2
 midtop=max(top,bot+.007)
 upper=midtop
 phase=(t*7)%1
 scallop=(max(0,1-(2*phase-1)**2)**.5)*.026*f
 lower=upper-(.006+.026*f+scallop)
 for z,depth in [(upper,-.011),(lower,-.011),(upper,.005),(lower,.005)]:
  yy=ray(face,xx,z)
  verts.append(tuple(M@Vector((xx,(anchor.y if yy is None else yy)+depth,z))))
faces=[]
for j in range(n-1):
 a=4*j;h=a+4
 faces.extend([(a,h,h+1,a+1),(a+2,a+3,h+3,h+2),(a,a+2,h+2,h),(a+1,h+1,h+3,a+3)])
faces += [(0,1,3,2),tuple(4*(n-1)+i for i in (0,2,3,1))]
mat=smile.data.materials[0]
m=b.data.meshes.new('Continuous ivory smile | seven rounded scallops');m.from_pydata(verts,[],faces);m.update()
bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(m);bm.free()
smile.data=m;m.materials.append(mat)
for p in m.polygons:p.use_smooth=True
for md in smile.modifiers:
 if md.type=='BEVEL':md.width=min(md.width,.0018)
# Erase the blue protruding edge on the raised hand by flattening the outboard sewn fabric lobe into the palm.
# White claws and pink pads are independent and untouched.
lobe=D['Sewn fabric toe lobe -1.1']; old_lobe=snap(lobe)
xcut=min(q.x for q in old_lobe)+.023
zmid=sum(q.z for q in old_lobe)/len(old_lobe)
def paw(p):
 x,y,z=p
 strength=1-ss(xcut-.030,xcut+.035,x)
 upper=ss(zmid-.024,zmid+.040,z)
 return Vector((x+.039*strength,y,z-.025*upper*strength))
do_pile(lobe,paw)
# Seat the tail root gradually into the back while keeping its free end unchanged.
tail0=snap(tail)
def tailroot(p):
 x,y,z=p;k=1-ss(.20,.82,y)
 return Vector((x,y-.075*k,z+.012*k))
do_pile(tail,tailroot);b.context.view_layer.update();tailgeom=bvh(tail)
# Fit each existing crest by burying its base into the correct host while keeping the exposed tip.
crests=sorted([o for o in D if o.name.startswith('Tail dorsal padded crest ')],key=lambda o:o.name)
assert len(crests)==13
stats=[]
for j,o in enumerate(crests,1):
 points=snap(o)
 host=face if j<=3 else body if j<=7 else tailgeom
 if j in (3,4,7,8):
  choices=(face,body) if j<=4 else (body,tailgeom)
  host=min(choices,key=lambda t:sorted(abs(signed(t,p)[0]) for p in points)[3])
 nearest=sorted((signed(host,p)[0],i) for i,p in enumerate(points))
 # Move the lower root vertices only where they fail to intersect the host, so no floating segments remain.
 roots=nearest[:6]; idx={v:i for i,(dist,v) in enumerate(roots)}
 it=o.matrix_world.inverted()
 for k,v in enumerate(o.data.vertices):
  if k not in idx:continue
  d,q,n=signed(host,points[k])
  if d>-.018:
   v.co=it@(q-n*.021)
 o.data.update()
 result=snap(o)
 inside=sum(signed(host,p)[0]<-.011 for p in result)
 assert inside>=6,(o.name,inside)
 stats.append([o.name,inside,round(nearest[5][0],5)])
b.context.view_layer.update()
assert snap(hood)==hood_before
assert all((p-q).length<1e-7 for p,q in zip(suit_before,snap(suit)) if p.z<.66)
assert all((p-q).length<1e-7 for p,q in zip(tail0,snap(tail)) if p.y>.83)
assert sum(signed(body,p)[0]<-.008 for p in snap(tail))>=8
b.context.scene['Revision']='R10: recontoured lower torso from user markup; preserved head; rounded tooth scallops; reduced raised paw blue protrusion; seated tail and dorsal crests.'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
b.ops.wm.open_mainfile(filepath=str(out));assert len(b.data.objects)>0
qa={'source':src.name,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'reopened':True,'head_unchanged':True,'soles_unchanged':True,'tail_tip_unchanged':True,'crest_roots_inside':stats,'photo_calibrated':False}
(P/'Brando-R10-QA.json').write_text(json.dumps(qa,indent=2),encoding='utf8')
