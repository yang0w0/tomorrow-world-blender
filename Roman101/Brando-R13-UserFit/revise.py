import bpy, math, json, hashlib, pathlib, re
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=pathlib.Path(__file__).parent
baseline=root/'Brando-R12.blend'
assert hashlib.sha256(baseline.read_bytes()).hexdigest()=='088fb7024c4338414466cb660183b75f0cd471b18fea6f8d7ebd0d2cfec290f1'
assert bpy.app.version[:2]==(5,2)
parameters=dict(headWidth=86,headHeight=104,headDepth=94,faceHeight=100,eyeSpacing=90,eyeSize=100,bellySquare=0,bellyWidth=104,legJoin=113)
scene=bpy.context.scene
def category(n):
 if n.startswith(('Blue drooping eyelid','Ivory sclera','Lower dark pupil')): return 'eye'
 if n.startswith(('Pale embroidered brow mark','Pink cheek nuance')): return 'eyeTrim'
 if n.startswith(('Forehead ice pointed marking','Wide scalloped ivory grin')): return 'face'
 if n.startswith(('Head side plush point','Separate fabric hood')): return 'head'
 if n.startswith('Ice lightning horn') or (n.startswith('Tail dorsal padded crest') and int(n.rsplit(' ',1)[1])<=4): return 'headAttach'
 if n.startswith('Suit | continuous torso'): return 'suit'
 return 'static'
def ss(a,b,v):
 t=max(0,min(1,(v-a)/(b-a)));return t*t*(3-2*t)
def head(p):
 p=p.copy();w=ss(1.98,2.16,p.z)
 p.x*=1+(.86-1)*w;p.y*=1+(.94-1)*w;p.z=2.015+(p.z-2.015)*(1+.04*w)
 return p
def suit(p):
 p=p.copy();x,z=p.x,p.z
 bw=ss(.56,.92,z)*(1-ss(1.32,1.63,z))
 p.x*=1+.04*bw
 j=ss(.42,.69,z)*(1-ss(.94,1.12,z))*ss(.025,.10,abs(x))
 pivot=(1 if x>=0 else -1)*.285
 p.x=pivot+(p.x-pivot)*(1+.13*j)
 return p
def transform(p,cat,center):
 p=p.copy()
 if cat=='suit':return suit(p)
 if cat=='headAttach':return p+head(center)-center
 if cat=='eye':p.x+=(-.134 if center.x<0 else .134)*(-.10)
 if cat=='eyeTrim':p.x+=(-.134 if center.x<0 else .134)*(-.10)*.75
 return head(p) if cat in ('head','face','eye','eyeTrim') else p
def center(o):
 return sum((o.matrix_world@Vector(p) for p in o.bound_box),Vector())/8
def bvh(o):
 dg=bpy.context.evaluated_depsgraph_get()
 ev=o.evaluated_get(dg);m=ev.to_mesh()
 try:return BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons],all_triangles=False)
 finally:ev.to_mesh_clear()
def dist(p,b):
 co,no,idx,d=b.find_nearest(p);return d if d is not None else 1e9
objs=list(bpy.data.objects)
hood=next(o for o in objs if o.name.startswith('Separate fabric hood'))
torso=next(o for o in objs if o.name.startswith('Suit | continuous torso'))
trees={hood.name:bvh(hood),torso.name:bvh(torso)}
lobes={o.name.split('Sewn fabric toe lobe ')[-1]:o for o in objs if o.type=='MESH' and o.name.startswith('Sewn fabric toe lobe ')}
assert len(lobes)==6
paw={s:next(o for o in objs if o.name.startswith('Suit | seamless elbow, wrist and paw '+s)) for s in ['+1','-1']}
pawtree={k:bvh(o) for k,o in paw.items()}
lobetrees={k:bvh(o) for k,o in lobes.items()}
log={'baseline_sha256':hashlib.sha256(baseline.read_bytes()).hexdigest(),'parameters':parameters,'modified':[],'removed':[],'claw_contact':[],'fur':[]}
# Move the neutral-shape cloth mesh, keeping all existing object transforms and modifiers.
for o in objs:
 if o.type!='MESH':continue
 cat=category(o.name)
 if cat=='static':continue
 mat=o.matrix_world.copy();inv=mat.inverted();c=center(o)
 if o.data.users>1:o.data=o.data.copy()
 for v in o.data.vertices:v.co=inv@transform(mat@v.co,cat,c)
 o.data.update()
 log['modified'].append(dict(name=o.name,category=cat))
# Keep claws, discard only marked blue bulb-like intermediary geometry.
for key,lobe in lobes.items():
 claw=bpy.data.objects.get('Soft claw tip '+key)
 assert claw and claw.type=='MESH',key
 lc,cc=center(lobe),center(claw)
 axis=(cc-lc).normalized()
 mat=claw.matrix_world.copy();inv=mat.inverted()
 coords=[mat@v.co for v in claw.data.vertices]
 roots=sorted(coords,key=lambda p:(p-cc).dot(axis))[:max(3,int(len(coords)*.20))]
 base=sum(roots,Vector())/len(roots)
 tree=pawtree[key[:2]]
 hit,normal,idx,d=tree.ray_cast(base+axis*.06,-axis,0.5)
 if hit is None:hit,normal,idx,d=tree.find_nearest(base)
 assert hit is not None
 delta=hit-base-axis*.012
 assert delta.length<.25,(key,delta.length)
 if claw.data.users>1:claw.data=claw.data.copy()
 for v in claw.data.vertices:v.co=inv@(mat@v.co+delta)
 claw.data.update()
 log['claw_contact'].append(dict(name=claw.name,translation=list(delta),old_root_to_paw=dist(base,tree),new_root_to_paw=dist(base+delta,tree)))
 log['removed'].append(lobe.name)
# Dedicated per-part groom curves retain exact ownership; deform only corresponding hosts.
for o in objs:
 if o.type!='CURVE' or not o.name.endswith(' | directional pile'):continue
 host=o.name.rsplit(' | directional pile',1)[0]
 if host.startswith('Sewn fabric toe lobe '):
  log['removed'].append(o.name);bpy.data.objects.remove(o,do_unlink=True);continue
 cat=category(host)
 if cat not in ('head','suit'):continue
 if o.data.users>1:o.data=o.data.copy()
 mat=o.matrix_world.copy();inv=mat.inverted()
 for spline in o.data.splines:
  arr=spline.bezier_points if spline.type=='BEZIER' else spline.points
  for pt in arr:
   t=inv@transform(mat@Vector(pt.co[:3]),cat,Vector())
   if spline.type=='BEZIER':
    pt.handle_left=inv@transform(mat@pt.handle_left,cat,Vector())
    pt.handle_right=inv@transform(mat@pt.handle_right,cat,Vector())
    pt.co=t
   else:pt.co=(*t,pt.co[3])
 log['fur'].append(dict(name=o.name,moved=len(o.data.splines)))
for o in lobes.values(): bpy.data.objects.remove(o,do_unlink=True)
bpy.context.view_layer.update()
assert not any(o.name.startswith('Sewn fabric toe lobe ') for o in bpy.data.objects)
assert len([o for o in bpy.data.objects if o.name.startswith('Soft claw tip ')])==6
assert len([o for o in bpy.data.objects if o.name.startswith('Pink raised toe pad ')])==6
# All original sources remain outside the model file.
assert not [i.name for i in bpy.data.images if i.source in ('FILE','MOVIE','SEQUENCE') and i.filepath]
out=root/'Brando-R13-UserFit.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
log['output_sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
(root/'R13-QA.json').write_text(json.dumps(log,indent=2,ensure_ascii=False))
print('SAVED',str(out),log)
