from pathlib import Path
import bpy as b,bmesh, math, hashlib,json,sys
from mathutils import Vector
P=Path(__file__).resolve().parent
src=P/'Brando-R08.blend'; out=P/'Brando-R09.blend'
if 'render' not in sys.argv:
 b.ops.wm.open_mainfile(filepath=str(src))
 sc=b.context.scene
 def ss(a,c,t):
  q=min(1,max(0,(t-a)/(c-a))); return q*q*(3-2*q)
 def snap(o):return [o.matrix_world@v.co for v in o.data.vertices]
 def lim(q,i):return min(v[i] for v in q),max(v[i] for v in q)
 def deform(o,f):
  M=o.matrix_world.copy(); I=M.inverted()
  if o.type=='MESH':
   for v in o.data.vertices:v.co=I@f(M@v.co)
   o.data.update()
  elif o.type=='CURVE':
   for spl in o.data.splines:
    for p in spl.points:p.co=(*(I@f(M@p.co.to_3d())),p.co.w)
 def ray_of(obj,dg):
  e=obj.evaluated_get(dg);M=e.matrix_world.copy();I=M.inverted()
  def cast(x,z):
   hit,v,_,_=e.ray_cast(I@Vector((x,-3,z)),(I.to_3x3()@Vector((0,1,0))).normalized())
   return (M@v).y if hit else None
  return cast
 hood=b.data.objects['Separate fabric hood | scalloped fringe']
 suit=b.data.objects['Suit | continuous torso and two tapered cloth legs']
 mark=b.data.objects['Chest ice lightning fabric applique']
 h0=snap(hood);s0=snap(suit);m0=snap(mark)
 zb,zt=lim(h0,2); dz=zt-zb
 def head(p):
  x,y,z=p
  t=max(0,min(1,(z-zb)/dz))
  influence=ss(0,.28,t)
  wx=1-influence*(.035+.105*ss(.28,.90,t))
  return Vector((x*wx,y*(1-.030*influence),z-.053*influence*t))
 def tub(p):
  x,y,z=p
  # Fill the lower flank shoulders across front and side without inflating the belly or moving the legs.
  w=ss(.66,.83,z)*(1-ss(1.11,1.40,z))
  sx=ss(.12,.36,abs(x))
  side=1-.23*ss(.14,.42,y)
  return Vector((x+math.copysign(.057*w*sx*side,x),y,z))
 b.context.view_layer.update()
 oldray=ray_of(suit,b.context.evaluated_depsgraph_get())
 my=[oldray(q.x,q.z) for q in m0]
 assert all(y is not None for y in my)
 for o in list(b.data.objects):
  n=o.name
  if o==mark or o.type not in {'MESH','CURVE'}:continue
  if n.startswith(('Separate fabric hood','Blue drooping eyelid','Ivory sclera','Lower dark pupil','Pale embroidered brow','Pink cheek nuance','Wide scalloped ivory grin','Head side plush point','Forehead ice pointed marking')):
   deform(o,head)
  elif n.startswith('Ice lightning horn'):
   hp=snap(o); bottom=min(q.z for q in hp)
   mount=[q for q in hp if q.z<bottom+.04];a=sum(mount,Vector())/len(mount)
   deform(o,lambda p:p+head(a)-a)
  elif n.startswith(suit.name):
   deform(o,tub)
 b.context.view_layer.update()
 cast=ray_of(suit,b.context.evaluated_depsgraph_get());I=mark.matrix_world.inverted()
 for v,q,yo in zip(mark.data.vertices,m0,my):
  yn=cast(q.x,q.z);assert yn is not None
  v.co=I@Vector((q.x,yn+q.y-yo,q.z))
 mark.data.update()
 nails=[v for v in b.data.objects if v.type=='MESH' and v.name.startswith('Soft claw tip ')]
 assert len(nails)==6
 white=b.data.materials.new('Hand nails | neutral pure white')
 white.use_nodes=True
 white.diffuse_color=(1,1,1,1)
 pbs=white.node_tree.nodes.get('Principled BSDF')
 pbs.inputs['Base Color'].default_value=(1,1,1,1)
 pbs.inputs['Roughness'].default_value=.48
 pbs.inputs['Specular IOR Level'].default_value=.25
 nailqa=[]
 for o in nails:
  old=snap(o)
  c=Vector([sum(lim(old,i))*.5 for i in range(3)])
  side=1 if c.x>0 else -1
  digit=int(o.name.rsplit(".",1)[-1])
  axis=Vector(((digit-2)*.13,-.52,-.85 if side>0 else .85)).normalized()
  along=Vector((axis.x,0,axis.z)).normalized()
  arm=b.data.objects[o.name.replace('Soft claw tip','Sewn fabric toe lobe')]
  hand=ray_of(arm,b.context.evaluated_depsgraph_get())
  yy=None
  for setback in (.012,.018,.025,.034,.045,.057,.072):
   anchor=c-setback*along
   yy=hand(anchor.x,anchor.z)
   if yy is not None:break
  assert yy is not None, o.name
  anchor.y=yy+.006
  lat=axis.cross(Vector((0,-1,0))).normalized()
  normal=lat.cross(axis).normalized()
  length=.105 if side>0 else .102
  def mids(t):
   return anchor+axis*(length*t)+Vector((0,-.011*t*t,0))
  M=o.matrix_world.inverted()
  verts=[tuple(M@anchor)]
  rings=[(.09,.88),(.24,1),(.42,.86),(.63,.61),(.81,.37),(.94,.14)]
  n=20
  for t,r in rings:
   for j in range(n):
    a=2*math.pi*j/n
    verts.append(tuple(M@(mids(t)+lat*(.021*r*math.cos(a))+normal*(.014*r*math.sin(a)))))
  end=len(verts);verts.append(tuple(M@mids(1)))
  faces=[]
  for j in range(n):
   k=(j+1)%n
   faces.append((0,1+k,1+j))
   for i in range(len(rings)-1):
    a=1+i*n
    faces.append((a+j,a+k,a+n+k,a+n+j))
   a=1+(len(rings)-1)*n
   faces.append((a+j,a+k,end))
  mesh=b.data.meshes.new(o.name+' | tapered nail')
  mesh.from_pydata(verts,[],faces);mesh.update()
  bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  assert bm.calc_volume(signed=True)>0 and all(e.is_manifold for e in bm.edges)
  bm.to_mesh(mesh);bm.free()
  o.data=mesh;mesh.materials.append(white)
  for poly in mesh.polygons:poly.use_smooth=True
  nailqa.append({'name':o.name,'anchor_setback':setback,'diameter':.042,'length':length})
 b.context.view_layer.update()
 h1=snap(hood);s1=snap(suit)
 assert all((a-c).length<1e-7 for a,c in zip(s0,s1) if a.z<.66)
 assert max(q.z for q in h1)<zt
 def band_width(points,z,tol):
  local=[q.x for q in points if abs(q.z-z)<tol]
  return max(local)-min(local)
 hu=[band_width(v,zb+.73*dz,.13) for v in (h0,h1)]
 hl=[band_width(v,zb+.28*dz,.10) for v in (h0,h1)]
 torso_width=[band_width(v,1.0,.12) for v in (s0,s1)]
 assert hu[1]/hl[1]<hu[0]/hl[0] and hu[1]<hu[0], (hu,hl)
 assert torso_width[1]>torso_width[0]
 assert all(abs(q.x-v.x)<1e-7 and abs(q.z-v.z)<1e-7 for q,v in zip(m0,snap(mark)))
 assert all(v.data.materials[0].diffuse_color[:]==(1.,1.,1.,1.) for v in nails)
 for o in [hood,suit,*nails]:
  bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
 assert not b.data.libraries and not [i for i in b.data.images if i.source=='FILE' and not i.packed_file]
 sc['Revision']='R09: smaller tapered head, cat-like white nails and more squared lower torso; physical camera alignment unverified.'
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
 qa=dict(source=src.name,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),crown_height_before_after=[zt,max(q.z for q in h1)],head_upper_band_width=hu,head_lower_band_width=hl,lower_torso_band_width=torso_width,lower_legs_preserved=True,nail_count=len(nails),nails=nailqa,photo_calibrated=False)
 b.ops.wm.open_mainfile(filepath=str(out))
 assert len([v for v in b.data.objects if v.name.startswith('Soft claw tip ')])==qa['nail_count']
 qa['reopened']=True
 (P/'Brando-R09-QA.json').write_text(json.dumps(qa,indent=2),encoding='utf-8')
else:
 for rev in ('R09',):
  b.ops.wm.open_mainfile(filepath=str(P/f'Brando-{rev}.blend'))
  sc=b.context.scene
  sc.render.resolution_percentage=84
  sc.cycles.samples=min(8,sc.cycles.samples)
  sc.cycles.use_denoising=True
  for n in [a for a in sys.argv if a in ('Front','Side','Oblique')]:
   sc.camera=b.data.objects[n+' | orthographic review']
   sc.render.filepath=str(P/f'Brando-{rev}-{n}.png')
   b.ops.render.render(write_still=True)

