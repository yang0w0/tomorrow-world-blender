import bpy, math, hashlib, json, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
P=Path.cwd();D=bpy.data.objects;src=P/'Goodbye-R05-PDF.blend';dst=P/'Goodbye-R06-ProportionHands.blend'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='ee04dad63b681e58ba9b00c99672b428b841c085ba7301f335ebac1b0b48dac7'
def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def zf(z):return z+.20*smooth(.30,1.40,z)+.04*smooth(1.40,1.65,z)
def globalf(p):return Vector((p.x,p.y,zf(p.z)))
def legf(p,s,shoe=False):return Vector((p.x+s*.085*(1 if shoe else (1-smooth(.55,1.20,p.z))),p.y,zf(p.z)))
def pts(o):return [o.matrix_world@v.co for v in o.data.vertices]
def bbox(points):return [(min(p[i] for p in points),max(p[i] for p in points)) for i in range(3)]
def sizes(bb):return [hi-lo for lo,hi in bb]
def surf(o):return BVHTree.FromPolygons(pts(o),[tuple(p.vertices) for p in o.data.polygons])
def boundary(o):
 bm=bmesh.new();bm.from_mesh(o.data);n=sum(e.is_boundary for e in bm.edges);bm.free();return n
body='Yellow plush • continuous face and torso';cap='Broad soft mushroom canopy'
arms=[f'Elongated furry mitten sleeve {s}' for s in (-1,1)]
legs=[f'Yellow leg {s}' for s in (-1,1)]
feet=[f'Goodbye warm dark foot {s}' for s in (-1,1)]
meshes=[o.name for o in D if o.type=='MESH' and not o.name.startswith('Optional render floor')]
forest=[o.name for o in D if o.type=='CURVE' and len(o.data.splines)>100]
def measure():
 b={n:bbox(pts(D[n])) for n in meshes};a=bbox([v for n in meshes for v in pts(D[n])]);w,d,h=sizes(a);bw,bd,bh=sizes(b[body]);cw,cd,ch=sizes(b[cap])
 return {'bounds':b,'extent':a,'width_height':w/h,'depth_height':d/h,'torso_width_height':bw/bh,'cap_width_height':cw/ch,'cap_width_total_height':cw/h,'torso_height_total_height':bh/h,'cap_width_torso_width':cw/bw,'foot_gap':b[feet[1]][0][0]-b[feet[0]][0][1],'leg_widths':[sizes(b[n])[0] for n in legs],'leg_height_ratios':[sizes(b[n])[2]/h for n in legs],'arm_width_ratios':[sizes(b[n])[0]/bw for n in arms]}
def contacts():return {f'{a}|{b}':len(surf(D[a]).overlap(surf(D[b]))) for a,b in [(body,cap),*((body,n) for n in arms+legs),*zip(legs,feet)]}
old=measure();oldcontact=contacts();oldtop={n:boundary(D[n]) for n in meshes};oldforest={n:len(D[n].data.splines) for n in forest};oldmats={n:[m.name for m in D[n].data.materials] for n in meshes}
plan={'reference':'Private PDF P47 physical photo was inspected; oblique pose not camera calibrated. Neutral design drawing supplements hands only. Targets represent user-directed proportion corrections, not photogrammetry.','baseline_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'scope':'Moderate standing height increase, leg spacing and subtle soft hand shaping. Preserve cap, patches, palette, pile length, sole contact.','targets':{'width_height':[.83,.90],'torso_width_height':[.83,.94],'foot_gap':[.12,.25],'cap_width_total_height':[.66,.74]},'baseline':old}
(P/'R06-PLAN.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2))
sc=bpy.context.scene;sc.render.resolution_x=540;sc.render.resolution_y=600;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.cycles.samples=min(9,sc.cycles.samples);sc.cycles.use_denoising=True
sc.camera=D['Front'];sc.render.filepath=str(P/'R05-SameCamera-Front.png');bpy.ops.render.render(write_still=True)
trans={n:globalf for n in meshes}; ad={}
for i,s in enumerate((-1,1)):
 trans[legs[i]]=lambda p,s=s:legf(p,s)
 trans[feet[i]]=lambda p,s=s:legf(p,s,True)
 n=arms[i];arr=np.array([tuple(v) for v in pts(D[n])]);C=Vector(arr.mean(0));_,_,V=np.linalg.svd(arr-arr.mean(0),full_matrices=False);A=Vector(V[0]);A*=1 if A.x*s>0 else -1;A.normalize();proj=[(v-C).dot(A) for v in pts(D[n])];lo,hi=min(proj),max(proj);ad[n]=(C,A,lo,hi)
 def armf(p,C=C,A=A,lo=lo,hi=hi):
  q=p-C;s=q.dot(A);t=(s-lo)/(hi-lo);rad=q-A*s;gain=1+.15*smooth(.57,.78,t)*(1-smooth(.86,1.01,t));return globalf(C+A*(s-.025*smooth(.87,1,t))+rad*gain)
 trans[n]=armf
surfaces={n:surf(D[n]) for n in [body,cap,*arms,*legs,*feet]}
for n in forest:
 o=D[n];M=o.matrix_world.copy();I=M.inverted()
 for sp in o.data.splines:
  if not len(sp.points):continue
  pp=[M@p.co.to_3d() for p in sp.points];r=pp[0];ds=[]
  for k,ss in surfaces.items():
   q=ss.find_nearest(r)
   if q[0] is not None:ds.append((q[3],k))
  f=trans[min(ds)[1] if ds else body];prev=f(r);new=[prev]
  for j in range(1,len(pp)):
   v=f(pp[j])-f(pp[j-1]);l=(pp[j]-pp[j-1]).length;prev=prev+(v.normalized()*l if v.length>1e-8 else pp[j]-pp[j-1]);new.append(prev)
  for p,v in zip(sp.points,new):q=I@v;p.co=(*q,p.co.w)
 o.data.update_tag()
for n in meshes:
 o=D[n];M=o.matrix_world.copy();I=M.inverted();f=trans[n]
 for v in o.data.vertices:v.co=I@f(M@v.co)
 o.data.update()
for o in list(D):
 if o.type!='CURVE' or o.name in forest:continue
 M=o.matrix_world.copy();I=M.inverted()
 for sp in o.data.splines:
  for p in sp.points:q=I@globalf(M@p.co.to_3d());p.co=(*q,p.co.w)
  for p in sp.bezier_points:p.handle_left=I@globalf(M@p.handle_left);p.handle_right=I@globalf(M@p.handle_right);p.co=I@globalf(M@p.co)
 o.data.update_tag()
bpy.context.view_layer.update();coarse=measure();cc=contacts()
mat=bpy.data.materials.new('Subtle tone-on-tone hand stitching');mat.diffuse_color=(.76,.46,.035,1);mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=mat.diffuse_color;bs.inputs['Roughness'].default_value=.94
seams=[]
for n in arms:
 o=D[n];ss=surf(o);C,A,lo,hi=ad[n];perp=Vector((-A.z,0,A.x)).normalized()
 for j,off in enumerate((-.034,.034),1):
  points=[]
  for t in np.linspace(.785,.91,9):
   p=globalf(C+A*(lo+(hi-lo)*float(t))+perp*(off+.006*math.sin(float(t)*30)));hit,normal,_,dist=ss.ray_cast(Vector((p.x,-4,p.z)),Vector((0,1,0)),8)
   if hit is not None:points.append(hit+normal*.002)
  if len(points)<6:continue
  cu=bpy.data.curves.new(f'Hand fabric seam {n} {j}','CURVE');cu.dimensions='3D';cu.resolution_u=2;cu.bevel_depth=.0038;cu.bevel_resolution=2;sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
  for pt,p in zip(sp.points,points):pt.co=(*p,1)
  ob=bpy.data.objects.new(cu.name,cu);o.users_collection[0].objects.link(ob);cu.materials.append(mat);seams.append(ob.name)
sc['Revision']='R06 editable user-directed proportions, stance and soft mitten detail; not calibrated physical acceptance.'
assert not bpy.data.libraries;assert not [i.name for i in bpy.data.images if i.source not in {'GENERATED','VIEWER'} or i.packed_file]
bpy.context.preferences.filepaths.save_version=0;sc.camera=D['Front'];bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dst));D=bpy.data.objects;sc=bpy.context.scene;final=measure();fc=contacts();ft={n:boundary(D[n]) for n in meshes};ff={n:len(D[n].data.splines) for n in forest}
assert oldtop==ft and oldforest==ff;assert oldmats=={n:[m.name for m in D[n].data.materials] for n in meshes};assert all(not oldcontact[k] or fc[k] for k in oldcontact)
qa={'status':'review candidate; not calibrated photo acceptance','sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'baseline_sha256':plan['baseline_sha256'],'reference':plan['reference'],'scope':plan['scope'],'frozen_targets':plan['targets'],'before':old,'blockout':coarse,'reopened_final':final,'measurement_status':{k:plan['targets'][k][0]<=final[k]<=plan['targets'][k][1] for k in plan['targets']},'contact_before':oldcontact,'contact_blockout':cc,'contact_reopened':fc,'topology_preserved':oldtop==ft,'groom_strands':ff,'new_hand_seam_curves':seams,'private_images_embedded':len(bpy.data.images),'links':len(bpy.data.libraries),'reopened':True}
(P/'Goodbye-R06-QA.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2));print('R06 summary', {k:(old[k],final[k]) for k in plan['targets']},qa['measurement_status'],oldcontact,fc,seams,flush=True)
for view in ('Front','Side','Rear'):
 sc.camera=D[view];sc.render.filepath=str(P/f'Goodbye-R06-{view}.png');bpy.ops.render.render(write_still=True)
