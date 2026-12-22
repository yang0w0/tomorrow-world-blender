import bpy,hashlib,json,struct
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
P=Path.cwd();src=P/'Goodbye-R06-ProportionHands.blend';dst=P/'Goodbye-R06b-SoftHandSeams.blend';D=bpy.data.objects
def mesh_hashes():return {o.name:hashlib.sha256(b''.join(struct.pack('<3d',*(o.matrix_world@v.co)) for v in o.data.vertices)).hexdigest() for o in bpy.data.objects if o.type=='MESH'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=mesh_hashes();g=D['Independent directional yarn pile'];M=g.matrix_world.copy();I=M.inverted();n=len(g.data.splines)
seams=[o for o in D if o.name.startswith('Hand fabric seam')];assert len(seams)==4
points=[]
for o in seams:
 for sp in o.data.splines:
  ps=[o.matrix_world@p.co.to_3d() for p in sp.points]
  for a,b in zip(ps,ps[1:]):
   steps=max(2,int((b-a).length/.003));points.extend(a.lerp(b,i/steps) for i in range(steps+1))
kd=KDTree(len(points));[kd.insert(p,i) for i,p in enumerate(points)];kd.balance()
changed=0;min_factor=1
for sp in g.data.splines:
 if len(sp.points)<2:continue
 r=M@sp.points[0].co.to_3d();_,_,d=kd.find(r)
 if d>=.040:continue
 t=max(0,min(1,(d-.006)/.034));f=.18+.82*t*t*(3-2*t);changed+=1;min_factor=min(min_factor,f)
 for p in sp.points[1:]:
  v=M@p.co.to_3d();q=I@(r+(v-r)*f);p.co=(*q,p.co.w)
assert changed>0;g.data.update_tag();bpy.context.view_layer.update();assert old==mesh_hashes();assert not bpy.data.libraries and not [i.name for i in bpy.data.images if i.source not in {'GENERATED','VIEWER'} or i.packed_file]
sc=bpy.context.scene;sc['Revision']='R06b: local soft pile shortening along hand embroidery only; R06 original QA remains; candidate not calibrated.';sc.camera=D['Front'];bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True);bpy.ops.wm.open_mainfile(filepath=str(dst));D=bpy.data.objects;sc=bpy.context.scene;assert old==mesh_hashes();assert len(D['Independent directional yarn pile'].data.splines)==n
qa={'status':'review candidate','baseline':src.name,'baseline_sha256':sha(src),'sha256':sha(dst),'mesh_hashes_preserved':True,'groom_count':n,'localized_trim_count':changed,'trim_min_scale':min_factor,'geometry_scope':'hand seam contact zone <.04 units only','prior_R06_proportion_record':'Goodbye-R06-QA.json; original overall width target failed; qualitative P47 comparison remains uncalibrated. No geometry modified in R06b.'}
(P/'Goodbye-R06b-QA.json').write_text(json.dumps(qa,indent=2));print(qa,flush=True)
sc.cycles.samples=min(12,sc.cycles.samples);sc.render.resolution_x=540;sc.render.resolution_y=600;sc.render.resolution_percentage=100
for view in ('Front','Side','Rear'):
 sc.camera=D[view];sc.render.filepath=str(P/f'Goodbye-R06b-{view}.png');bpy.ops.render.render(write_still=True)
ss=[o for o in D if o.name.startswith('Hand fabric seam') and 'sleeve 1 ' in o.name];ps=[o.matrix_world@p.co.to_3d() for o in ss for sp in o.data.splines for p in sp.points];c=sum(ps,Vector((0,0,0)))/len(ps);front=D['Front'];cam=front.copy();cam.data=front.data.copy();bpy.context.collection.objects.link(cam);cam.location.x=c.x;cam.location.z=c.z;cam.data.ortho_scale=.65;sc.camera=cam;sc.render.resolution_x=640;sc.render.resolution_y=640;sc.cycles.samples=12;sc.render.filepath=str(P/'Goodbye-R06b-HandDetail.png');bpy.ops.render.render(write_still=True)
