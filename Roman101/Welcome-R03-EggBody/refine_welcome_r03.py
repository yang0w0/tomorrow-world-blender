import bpy as b, hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;src=P/'Welcome-R02b.blend';out=P/'Welcome-R03-EggBody.blend'
BASE='5686cb62fb189a67256d503bb74de4d656a4c60d2f20ab5a8308a66e52f8b71a';assert hashlib.sha256(src.read_bytes()).hexdigest()==BASE and b.app.version[:2]==(5,2)
b.ops.wm.open_mainfile(filepath=str(src))
def meshes():return [o for o in b.data.objects if o.name.startswith('Welcome |') and o.type=='MESH']
def ev(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh();a=([e.matrix_world@v.co for v in m.vertices],[tuple(x.vertices) for x in m.edges],[tuple(x.vertices) for x in m.polygons]);e.to_mesh_clear();return a
def bbox(objs):
 pts=[p for o in objs for p in ev(o)[0]];assert pts;return Vector([min(p[i] for p in pts) for i in range(3)]),Vector([max(p[i] for p in pts) for i in range(3)])
def dims(objs):a,c=bbox(objs);return list(c-a)
def geo_hash(o):return hashlib.sha256(repr((tuple(tuple(x) for x in o.matrix_world),[tuple(v.co) for v in o.data.vertices])).encode()).hexdigest()
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def transform(o,fun):
 M=o.matrix_world.copy();I=M.inverted()
 if o.data.users>1:o.data=o.data.copy()
 for v in o.data.vertices:v.co=I@fun(M@v.co)
 o.data.update()
def category(o):
 n=o.name.lower()
 if any(k in n for k in ['thigh','knee cuff','orange boot','tip of shoe','outsole','sole','shoe','foot','ground']):return 'leg'
 if any(k in n for k in ['sleeve','wrist','palm','glove','thumb','mitten']):return 'arm'
 if any(k in n for k in ['horn','crown','crest','fringe','hat','radial fabric-stripe lobe']):return 'crown'
 return 'body'
def group(cat):return [o for o in meshes() if category(o)==cat]
def body():return b.data.objects['Welcome | continuous pear-shaped yellow suit']
def profile(o):
 pts,eds,_=ev(o);lo,hi=bbox([o]);ans={}
 for f in [.05,.10,.18,.25,.35,.45,.60,.75,.9]:
  z=lo.z+(hi.z-lo.z)*f;cut=[]
  for a,c in eds:
   p,q=pts[a],pts[c]
   if min(p.z,q.z)<=z<=max(p.z,q.z) and abs(p.z-q.z)>1e-9:cut.append(p+(q-p)*((z-p.z)/(q.z-p.z)))
  if cut:ans[str(f)]=[max(v.x for v in cut)-min(v.x for v in cut),max(v.y for v in cut)-min(v.y for v in cut)]
 return ans
def bvh(o):v,_,f=ev(o);return BVHTree.FromPolygons(v,f,all_triangles=False)
def contacts():
 B=bvh(body());return {o.name:len(B.overlap(bvh(o))) for o in meshes() if 'red fabric thigh' in o.name or 'soft yellow sleeve' in o.name}
def metrics():
 w,d,h=dims(meshes());bw,bd,bh=dims([body()]);cw,cd,ch=dims(group('crown'));lw,ld,lh=dims(group('leg'));return {'overall':[w,d,h],'body':[bw,bd,bh],'crown':[cw,cd,ch],'legs':[lw,ld,lh],'overall_w_h':w/h,'overall_d_h':d/h,'body_w_h':bw/bh,'body_d_h':bd/bh,'body_h_rel_total':bh/h,'crown_w_rel_body':cw/bw,'leg_h_rel_body':lh/bh,'lower_profile':profile(body()),'contacts':contacts()}
before=metrics();print('BEFORE',json.dumps(before),flush=True)
(P/'Welcome-R03-PLAN.json').write_text(json.dumps({'source':'Private P45 actual photo, oblique pose not calibrated. User requested egg-like lower body and leaner proportions.','baseline':before,'targets':{'body_w_h':[.78,.87],'overall_w_h':[.68,.79],'lower_05_width_ratio_to_baseline':[.60,.82]},'scope':'Shape of lower torso and overall body, retain feet and original dress/details.'},indent=2))
lo,hi=bbox([body()]);cx=(lo.x+hi.x)/2;cy=(lo.y+hi.y)/2;bot=lo.z;h=hi.z-lo.z;ws=.95;hs=max(1.10,min(1.22,ws*before['body_w_h']/.84));cs=.90
def F(p):
 x,y,z=p;t=(z-bot)/h;return Vector((cx+(x-cx)*ws*(.72+.28*smooth(t/.36)),cy+(y-cy)*(.85+.15*smooth(t/.35)),bot+(z-bot)*hs))
def Crown(p):return Vector((cx+(p.x-cx)*cs,p.y,p.z+(hs-1)*h))
protected={o.name:geo_hash(o) for o in group('leg')};shift={s:F(Vector((s*.60,0,2.02)))-Vector((s*.60,0,2.02)) for s in [-1,1]}
for o in meshes():
 cat=category(o)
 if cat=='leg':continue
 if cat=='crown':transform(o,Crown)
 elif cat=='arm':
  a,c=bbox([o]);s=1 if (a.x+c.x)/2>=0 else -1;transform(o,lambda p:p+shift[s])
 else:transform(o,F)
for o in list(b.data.objects):
 if not o.name.startswith('Welcome |') or o.type!='CURVE':continue
 M=o.matrix_world.copy();I=M.inverted()
 for spl in o.data.splines:
  for p in spl.points:p.co=(*(I@F(M@p.co.to_3d())),p.co.w)
  for p in spl.bezier_points:
   co=I@F(M@p.co);h1=I@F(M@p.handle_left);h2=I@F(M@p.handle_right);p.co=co;p.handle_left=h1;p.handle_right=h2
b.context.view_layer.update();blockout=metrics();print('BLOCKOUT',json.dumps(blockout),flush=True)
assert all(blockout['contacts'].get(n,0)>0 for n,v in before['contacts'].items() if v>0)
def frame():
 s=b.context.scene
 for o in b.data.objects:
  if o.type=='CAMERA':o.rotation_euler=(Vector((0,0,1.81))-o.location).to_track_quat('-Z','Y').to_euler();o.data.ortho_scale=4.2
 s.camera=b.data.objects['Front'];s.render.resolution_x=600;s.render.resolution_y=690;s.render.resolution_percentage=100;s.cycles.device='CPU';s.cycles.samples=12;s.cycles.use_denoising=True
frame();b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out),compress=True);b.ops.wm.open_mainfile(filepath=str(out));final=metrics()
assert all(geo_hash(b.data.objects[n])==v for n,v in protected.items());assert not b.data.libraries;assert not [i.name for i in b.data.images if i.source not in {'GENERATED','VIEWER'} or i.packed_file];assert all(final['contacts'].get(n,0)>0 for n,v in before['contacts'].items() if v>0)
(P/'Welcome-R03-QA.json').write_text(json.dumps({'baseline_sha256':BASE,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'source':'P45 physical photograph, qualitative only; no calibrated camera','before':before,'blockout':blockout,'reopened_final':final,'params':{'width':ws,'height':hs,'crown_x':cs},'photo_calibrated':False,'status':'editable review candidate','protected_leg_meshes':len(protected),'private_images_embedded':0,'linked_libraries':0},indent=2))
def render(prefix,angle):
 s=b.context.scene;s.camera=b.data.objects[angle];s.render.filepath=str(P/f'{prefix}-{angle}.png');b.ops.render.render(write_still=True)
frame()
for a in ['Front','Side','Back']:render('Welcome-R03',a)
b.ops.wm.open_mainfile(filepath=str(src));frame();render('Welcome-R02b-Matched','Front')
