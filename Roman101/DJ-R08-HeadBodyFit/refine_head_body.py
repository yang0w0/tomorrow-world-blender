import bpy, hashlib,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent
src=root/'DJ-R07-SlimArms.blend';out=root/'DJ-R08-HeadBodyFit.blend'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='d10cfd780be07180979c4aac426e7628a9f70731427cd6bcb61b03ea38794d98'
assert bpy.app.version[:2]==(5,2)
D=bpy.data.objects
def verts(o):return [o.matrix_world@v.co for v in o.data.vertices]
def bbox(o):
 ps=verts(o);return Vector([min(v[k] for v in ps) for k in range(3)]),Vector([max(v[k] for v in ps) for k in range(3)])
def center(o):
 mn,mx=bbox(o);return (mn+mx)/2
def dimensions(o):
 mn,mx=bbox(o);return mx-mn
def digest(o):
 h=hashlib.sha256();h.update(str(tuple(tuple(v) for v in o.matrix_world)).encode())
 for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
 for p in o.data.polygons:h.update(str(tuple(p.vertices)).encode())
 return h.hexdigest()
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh()
 try:return BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons])
 finally:ev.to_mesh_clear()
def overlap(a,b):return len(tree(a).overlap(tree(b)))
def transform(o,fn):
 M=o.matrix_world.copy();inv=M.inverted()
 if o.data.users>1:o.data=o.data.copy()
 for v in o.data.vertices:v.co=inv@fn(M@v.co)
 o.data.update()
 for g in D:
  if g.type!='CURVE' or g.get('surface_owner')!=o.name:continue
  M=g.matrix_world.copy();inv=M.inverted()
  for sp in g.data.splines:
   pp=[M@Vector(v.co[:3]) for v in sp.points]
   if not pp:continue
   start=pp[0];new=fn(start)
   for pt,p in zip(sp.points,pp):
    delta=fn(p)-new;old=(p-start).length
    if delta.length>1e-9:delta=delta.normalized()*old
    pt.co=(*(inv@(new+delta)),pt.co.w)
body=D['Body • sewn radio cabinet'];head=D['Head • continuous radio case, sewn two-tone panel']
bm,bx=bbox(body);hm,hx=bbox(head);bc=center(body);hc=center(head)
bwidth=.95;bheight=1.11;hwidth=.92;hheight=1.06
dz=(bx.z-bm.z)*(bheight-1)
def bodyF(p):
 return Vector((bc.x+(p.x-bc.x)*bwidth,p.y,bm.z+(p.z-bm.z)*bheight))
def headF(p):
 return Vector((hc.x+(p.x-hc.x)*hwidth,p.y,hm.z+dz+(p.z-hm.z)*hheight))
def groupfn(source,anchor,scale=1):
 new=source(anchor)
 return lambda p:Vector((new.x+(p.x-anchor.x)*scale,p.y,new.z+(p.z-anchor.z)*scale))
def transfn(source,anchor):
 shift=source(anchor)-anchor
 return lambda q:q+shift
# Freeze all original mesh checksums and owner dimensions before editing.
meshes=[o for o in D if o.type=='MESH']
oldhash={o.name:digest(o) for o in meshes}
arm_dims={n:tuple(dimensions(D[n])) for n in ['Outer sleeve -1','Outer sleeve 1','Yellow fabric mitten -1','Yellow fabric mitten 1']}
old_head=dimensions(head);old_body=dimensions(body)
old_contact={n:overlap(D[n],body) for n in ['Outer sleeve -1','Outer sleeve 1','Lilac lower pile leg -1','Lilac lower pile leg 1']}
old_neck=overlap(body,head)
# Arm sets translated by the same exact shoulder delta; R07 sleeve length, thickness and mitten shape retained.
arm_funcs={}
for side in ['-1','1']:
 arm=D['Outer sleeve '+side];ps=verts(arm)
 inside=[p for p in ps if bm.x<=p.x<=bx.x and bm.z<=p.z<=bx.z and bm.y<=p.y<=bx.y]
 assert inside,arm.name
 anchor=sum(inside,Vector())/len(inside)
 arm_funcs[side]=transfn(bodyF,anchor)
# Two eye modules each operate as a group, preserving round dials and their decorations.
eye_groups={prefix:groupfn(headF,center(D[prefix+' • outer padded bezel']),.96) for prefix in ['Large','Small']}
cassette_fn=groupfn(headF,center(D['Lilac cassette strip']),.96)
antenna_funcs={}
for side in ['-1','1']:
 st=D['Antenna loop stem '+side];mn,mx=bbox(st);c=center(st);anchor=Vector((c.x,c.y,mn.z))
 antenna_funcs[side]=transfn(headF,anchor)
changed=[]
for o in meshes:
 n=o.name;fn=None
 if o==body:fn=bodyF
 elif o==head:fn=headF
 elif n.startswith(('Outer sleeve ','Yellow fabric mitten ')):fn=arm_funcs[n.rsplit(' ',1)[-1]]
 elif n.startswith(('Left raised button','Rear understated')):fn=transfn(bodyF,center(o))
 elif n.startswith(('Large •','Large dial','Large hub')):fn=eye_groups['Large']
 elif n.startswith(('Small •','Small dial','Small hub')):fn=eye_groups['Small']
 elif n.startswith(('Lilac cassette strip','Cassette indicator')):fn=cassette_fn
 elif n.startswith(('Cassette corner embroidery','Short soft sage')):fn=transfn(headF,center(o))
 elif n.startswith(('Antenna loop stem','Left antenna','Right antenna','Soft padded antenna')):fn=antenna_funcs['-1' if center(o).x<0 else '1']
 if fn:transform(o,fn);changed.append(n)
bpy.context.view_layer.update()
assert all(oldhash[n]==digest(D[n]) for n in oldhash if n not in changed)
for n,dim in arm_dims.items():assert max(abs(a-b) for a,b in zip(dim,dimensions(D[n])))<.00001
new_contact={n:overlap(D[n],body) for n in old_contact}
new_neck=overlap(body,head)
print('CONTACT',old_contact,new_contact,old_neck,new_neck)
# Shoulders and existing leg contact must persist. Neck may be touching without crossing if original was.
assert all(new_contact[n]>0 for n in old_contact if old_contact[n]>0)
assert new_neck>0 or old_neck==0
for s in ['-1','1']:assert overlap(D['Outer sleeve '+s],D['Yellow fabric mitten '+s])>0
assert not list(bpy.data.images) and not list(bpy.data.libraries)
assert sum(len(o.data.splines) for o in D if o.name.startswith('R06 short pile |'))==94841
new_head=dimensions(head);new_body=dimensions(body)
qa=dict(baseline=src.name,baseline_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),source='P46 physical photo qualitative projected ratios: head width/height 174/126, torso width/height 120/144, head/torso width 174/120. Photo is oblique/posed, not a calibrated camera; drawing supplementary.',
 old_head_width_height=old_head.x/old_head.z,new_head_width_height=new_head.x/new_head.z,old_torso_width_height=old_body.x/old_body.z,new_torso_width_height=new_body.x/new_body.z,old_head_torso_width=old_head.x/old_body.x,new_head_torso_width=new_head.x/new_body.x,old_head_torso_height=old_head.z/old_body.z,new_head_torso_height=new_head.z/new_body.z,
 scales=dict(head_width=hwidth,head_height=hheight,torso_width=bwidth,torso_height=bheight,depth=1.0),changed_meshes=changed,protected_meshes=len(oldhash)-len(changed),old_contact=old_contact,new_contact=new_contact,old_neck=old_neck,new_neck=new_neck,arm_dimensions_preserved=True,short_pile_strands=94841,private_images_embedded=0,calibrated_real_photo=False,status='review candidate')
bpy.context.scene['Revision']='DJ R08: head and torso proportion refined using P46 physical projection; R07 arm geometry, materials and textile pile retained.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
qa['sha256']=hashlib.sha256(out.read_bytes()).hexdigest();(root/'DJ-R08-QA.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False));print(json.dumps(qa,indent=2))
