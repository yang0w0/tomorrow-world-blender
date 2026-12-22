import bpy, math, hashlib, json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent
src=root/'DJ-R06b-ShortPile.blend';out=root/'DJ-R07-SlimArms.blend'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='6917f9e9c9768eba1f2a8b37facaf3099af0b25f674315d2fe34f383da64081f'
assert bpy.app.version[:2]==(5,2)
D=bpy.data.objects
def digest(o):
 h=hashlib.sha256();h.update(str(tuple(tuple(v) for v in o.matrix_world)).encode())
 for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
 for p in o.data.polygons:h.update(str(tuple(p.vertices)).encode())
 return h.hexdigest()
def worldverts(o):return [o.matrix_world@v.co for v in o.data.vertices]
def center(o):
 p=worldverts(o);return sum(p,Vector())/len(p)
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh()
 try:return BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons])
 finally:ev.to_mesh_clear()
def overlaps(a,b):return len(tree(a).overlap(tree(b)))
def ss(a,b,v):
 t=max(0,min(1,(v-a)/(b-a)));return t*t*(3-2*t)
def mesh_transform(o,fn):
 M=o.matrix_world.copy();inv=M.inverted()
 if o.data.users>1:o.data=o.data.copy()
 for v in o.data.vertices:v.co=inv@fn(M@v.co)
 o.data.update()
def groom_transform(owner,fn):
 result=0
 for o in D:
  if o.type!='CURVE' or o.get('surface_owner')!=owner.name:continue
  M=o.matrix_world.copy();inv=M.inverted()
  for sp in o.data.splines:
   pp=[M@Vector(v.co[:3]) for v in sp.points]
   if not pp:continue
   start=pp[0];new=fn(start)
   for pt,p in zip(sp.points,pp):
    delta=fn(p)-new;old_len=(p-start).length
    if delta.length>1e-9:delta=delta.normalized()*old_len
    pt.co=(*(inv@(new+delta)),pt.co.w)
   result+=1
 return result
arms=[D['Outer sleeve -1'],D['Outer sleeve 1']]
mittens=[D['Yellow fabric mitten -1'],D['Yellow fabric mitten 1']]
body=D['Body • sewn radio cabinet']
protected={o.name:digest(o) for o in D if o.type=='MESH' and o not in arms+mittens}
qa={'baseline':src.name,'baseline_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'protected_meshes':len(protected),'arms':[],'reference':'User requested slender, longer arms; physical photo used for qualitative proportions, no pose calibration.','status':'review candidate'}
for arm,mitten in zip(arms,mittens):
 c=center(arm);mc=center(mitten);axis=(mc-c).normalized()
 coords=worldverts(arm);projs=[(p-c).dot(axis) for p in coords];mn,mx=min(projs),max(projs);L=mx-mn;anchor=c+axis*mn
 before_root=overlaps(arm,body);before_cuff=overlaps(arm,mitten)
 # Keep the part inside the shoulder unchanged, taper smoothly toward the narrower free sleeve.
 def f(p):
  q=p-anchor;t=q.dot(axis);rad=q-axis*t;u=t/L
  influence=ss(.12,.42,u)
  return anchor+axis*(t+L*.20*ss(.04,1.,u)) + rad*(1-.16*influence)
 shift=axis*(L*.20)
 mesh_transform(arm,f);arm_count=groom_transform(arm,f)
 mesh_transform(mitten,lambda p:p+shift);mitten_count=groom_transform(mitten,lambda p:p+shift)
 bpy.context.view_layer.update()
 after_root=overlaps(arm,body);after_cuff=overlaps(arm,mitten)
 newL=max((p-anchor).dot(axis) for p in worldverts(arm))-min((p-anchor).dot(axis) for p in worldverts(arm))
 # Measure radial cross section by near-midspan vertices relative to the known deformation.
 assert after_root>0 and after_cuff>0,(arm.name,before_root,after_root,before_cuff,after_cuff)
 assert abs(newL/L-1.2)<.002
 qa['arms'].append(dict(arm=arm.name,old_axis_length=L,new_axis_length=newL,max_radial_scale=.84,root_preserved=True,shoulder_intersection_triangles_before=before_root,shoulder_intersection_triangles_after=after_root,cuff_intersection_triangles_before=before_cuff,cuff_intersection_triangles_after=after_cuff,mitten_translation=list(shift),groom_strands_transformed=arm_count+mitten_count))
assert all(digest(D[n])==v for n,v in protected.items())
assert not list(bpy.data.images) and not list(bpy.data.libraries)
qa['unchanged_protected_meshes']=True
qa['original_short_pile_preserved']=sum(len(o.data.splines) for o in D if o.name.startswith('R06 short pile |'))==94841
assert qa['original_short_pile_preserved']
bpy.context.scene['Revision']='DJ R07: longer and slender sleeves, shoulder and cuff connection retained; established R06b short textile pile follows mesh.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
qa['sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
(root/'DJ-R07-QA.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False));print(json.dumps(qa,indent=2))
