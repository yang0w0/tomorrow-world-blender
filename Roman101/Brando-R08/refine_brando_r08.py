from pathlib import Path
import bpy as b,bmesh, math, hashlib,json,sys
from mathutils import Vector
P=Path(__file__).resolve().parent
src=P/'Brando-R07.blend'; out=P/'Brando-R08.blend'
if 'render' not in sys.argv:
 b.ops.wm.open_mainfile(filepath=str(src))
 sc=b.context.scene
 def ss(a,c,t):
  q=min(1,max(0,(t-a)/(c-a))); return q*q*(3-2*q)
 def snap(o):return [o.matrix_world@v.co for v in o.data.vertices]
 def lim(q,i):return min(v[i] for v in q),max(v[i] for v in q)
 def bounds(q):return [lim(q,i) for i in range(3)]
 def width(q,i):
  l,h=lim(q,i);return h-l
 def deform(o,f):
  M=o.matrix_world.copy(); I=M.inverted()
  if o.type=='MESH':
   for v in o.data.vertices:v.co=I@f(M@v.co)
   o.data.update()
  elif o.type=='CURVE':
   for spl in o.data.splines:
    for p in spl.points:p.co=(*(I@f(M@p.co.to_3d())),p.co.w)
 def ray_of(obj,dg):
  e=obj.evaluated_get(dg); M=e.matrix_world.copy();I=M.inverted()
  def cast(x,z):
   hit,v,_,_=e.ray_cast(I@Vector((x,-3,z)),(I.to_3x3()@Vector((0,1,0))).normalized())
   return (M@v).y if hit else None
  return cast
 hood=b.data.objects['Separate fabric hood | scalloped fringe']
 suit=b.data.objects['Suit | continuous torso and two tapered cloth legs']
 mark=b.data.objects['Chest ice lightning fabric applique']
 fm=b.data.objects['Forehead ice pointed marking']
 h0=snap(hood);s0=snap(suit);m0=snap(mark);f0=snap(fm)
 _,zt=lim(h0,2)
 def head(p):
  x,y,z=p
  # Give the crown a short gently flattened plateau without making corners or flattening facial features.
  t=ss(zt-.32,zt-.055,z)
  return Vector((x*(1+.08*t),y,z-.042*ss(zt-.16,zt+.01,z)))
 def tub(p):
  x,y,z=p
  # Square off the lower flanks; preserve the tapered leg connection, sole and neck.
  w=ss(.69,1.00,z)*(1-ss(1.16,1.48,z))
  f=ss(.145,.43,abs(x)); side=1-.40*ss(.12,.42,y)
  return Vector((x+math.copysign(.054*w*f*side,x),y, z+.019*w*(1-f)*(1-ss(-.25,-.03,y))))
 b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
 suit_front=ray_of(suit,dg); hood_front=ray_of(hood,dg)
 markold=[suit_front(q.x,q.z) for q in m0]
 faceold=[hood_front(q.x,q.z) for q in f0]
 assert all(y is not None for y in markold) and all(y is not None for y in faceold)
 horns=[]
 for o in list(b.data.objects):
  n=o.name
  if o in (fm,mark) or o.type not in {'MESH','CURVE'}:continue
  if n.startswith(('Separate fabric hood','Blue drooping eyelid','Ivory sclera','Lower dark pupil','Pale embroidered brow','Pink cheek nuance','Wide scalloped ivory grin')):
   deform(o,head)
  elif n.startswith('Ice lightning horn'):
   hp=snap(o); bottom=min(q.z for q in hp)
   mount=[q for q in hp if q.z<bottom+.04];a=sum(mount,Vector())/len(mount)
   deform(o,lambda p:p+head(a)-a);horns.append(o.name)
  elif n.startswith(suit.name):
   deform(o,tub)
 # Make soft cheeks/ears rounded in front and thickness, not angular tips.
 for o in [v for v in b.data.objects if v.type=='MESH' and v.name.startswith('Head side plush point')]:
  old=snap(o); (xl,xh),(yl,yh),(zl,zh)=bounds(old)
  side=1 if xl+xh>0 else -1
  ear_center=Vector((side*(min(abs(xl),abs(xh))+.096),(yl+yh)*.5,(zl+zh)*.5+.007))
  r=Vector((.114,max(.058,.5*(yh-yl)),.111))
  oldcenter=Vector(((xl+xh)/2,(yl+yh)/2,(zl+zh)/2))
  oldr=Vector(((xh-xl)/2,(yh-yl)/2,(zh-zl)/2))
  def roundvec(p,project=False):
   q=Vector([(p[i]-oldcenter[i])/oldr[i] for i in range(3)])
   if project and q.length>1e-7:q.normalize()
   length=q.length
   if not project and length>1.33:q*=1.33/length
   return head(ear_center+Vector([q[i]*r[i] for i in range(3)]))
  M=o.matrix_world.copy(); I=M.inverted(); A=I.to_3x3()
  # Replace the pointed shell with a uniformly rounded plush lobe, preserving attachment and material.
  mat=o.data.materials[0]
  mesh=b.data.meshes.new(o.name+' | round lobe')
  bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=32,radius=1)
  for v in bm.verts:v.co=I@head(ear_center+Vector([v.co[i]*r[i] for i in range(3)]))
  bm.to_mesh(mesh);bm.free()
  o.data=mesh;mesh.materials.append(mat)
  for poly in mesh.polygons:poly.use_smooth=True
  # Seat the existing directional fibers explicitly onto the replacement surface.
  pile=b.data.objects.get(o.name+' | directional pile')
  if pile:
   PM=pile.matrix_world.copy(); PI=PM.inverted()
   for spl in pile.data.splines:
    if not spl.points:continue
    root=PM@spl.points[0].co.to_3d()
    dest=roundvec(root,True)
    for pt in spl.points:
     q=PM@pt.co.to_3d()
     pt.co=(*(PI@(dest+(q-root)*.86)),pt.co.w)
 # Round the claw tips individually without making fingers wider or mistaking loose fibers for anatomy.
 for o in [v for v in b.data.objects if v.type=='MESH' and v.name.startswith('Soft claw tip ')]:
  old=snap(o); c=sum(old,Vector())/len(old)
  deform(o,lambda q:c+Vector(((q.x-c.x)*.88,(q.y-c.y)*.90,(q.z-c.z)*.89)))
 b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
 suitnew=ray_of(suit,dg); hoodnew=ray_of(hood,dg)
 def fit(obj,old,oldy,target,cast):
  M=obj.matrix_world.copy(); I=M.inverted()
  offsets=[]
  for v,q,y in zip(obj.data.vertices,old,oldy):
   x,z=target(q)
   yn=cast(x,z);assert yn is not None,(obj.name,x,z)
   offsets.append(q.y-y)
   v.co=I@Vector((x,yn+q.y-y,z))
  obj.data.update()
  return offsets
 zl,zh=lim(m0,2); mx=sum(lim(m0,0))*.5
 # Retain the top location; drop the long point to the lower torso; recover the steeper lightning aspect.
 fit(mark,m0,markold,lambda q:(mx+.91*(q.x-mx),zh+1.32*(q.z-zh)),suitnew)
 nl,nt=lim(snap(hood),2)
 fl,ft=lim(f0,2)
 # Forehead marking spans from the original point up to the front crown, following the surface.
 # If perspective hides an upper corner, anchor the top edge to the nearest supported band instead of floating it.
 def ftarget(q):
  x=q.x; t=min(1,max(0,(q.z-fl)/(ft-fl)))
  bottom=head(q).z
  zz=bottom+max(0,nt-.008-head(Vector((0,0,ft))).z)*t
  while hoodnew(x,zz) is None and zz>bottom-.015: zz-=.001
  return x,zz
 fit(fm,f0,faceold,ftarget,hoodnew)
 b.context.view_layer.update()
 s1=snap(suit);h1=snap(hood);m1=snap(mark);f1=snap(fm)
 assert all((a-c).length<1e-7 for a,c in zip(s0,s1) if a.z<.62)
 assert width(m1,2)>1.30*width(m0,2)
 assert max(q.z for q in f1)>nt-.035
 for o in (hood,suit,*[v for v in b.data.objects if v.type=='MESH' and v.name.startswith('Head side plush point')]):
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
 assert not b.data.libraries and not [i for i in b.data.images if i.source=='FILE' and not i.packed_file]
 sc['Revision']='R08: gentle crown plateau, crown-reaching forehead applique, rounded plush ears, fuller lower flanks and elongated chest bolt. Physical reference cameras not calibrated.'
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
 qa=dict(source=src.name,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),chest_bolt_height=[width(m0,2),width(m1,2)],chest_bolt_width=[width(m0,0),width(m1,0)],forehead_top_gap=[zt-ft,nt-max(v.z for v in f1)],sole_and_lower_leg_protected=True,suit_hood_ears_manifold=True,photo_calibrated=False)
 b.ops.wm.open_mainfile(filepath=str(out))
 assert len(snap(b.data.objects['Chest ice lightning fabric applique']))==len(m1)
 qa['reopened']=True
 (P/'Brando-R08-QA.json').write_text(json.dumps(qa,indent=2),encoding='utf-8')
else:
 b.ops.wm.open_mainfile(filepath=str(out))
 sc=b.context.scene
 sc.render.resolution_percentage=72
 sc.cycles.samples=min(12,sc.cycles.samples)
 sc.cycles.use_denoising=True
 for n in [a for a in sys.argv if a in ('Front','Side','Oblique','Rear')]:
  sc.camera=b.data.objects[n+' | orthographic review']
  sc.render.filepath=str(P/f'Brando-R08-{n}.png')
  b.ops.render.render(write_still=True)
