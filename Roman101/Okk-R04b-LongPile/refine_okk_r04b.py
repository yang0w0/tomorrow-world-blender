import bpy,json,hashlib,struct,statistics,random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
P=Path.cwd();baseline=P/'Okk-R03b.blend';output=P/'Okk-R04b-LongPile.blend'
assert hashlib.sha256(baseline.read_bytes()).hexdigest()=='89cd9cbbe019d88cdf21af632fb6fc83d56dd7f39e17f8ddcea4d0e0ba4c2359'
def bb(objs):
 pts=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box];return [min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]
def digest(o):
 h=hashlib.sha256();h.update(struct.pack('16f',*[x for r in o.matrix_world for x in r]))
 for v in o.data.vertices:h.update(struct.pack('3f',*v.co))
 for f in o.data.polygons:h.update(struct.pack(f'{len(f.vertices)}I',*f.vertices))
 h.update(str([m.name for m in o.data.materials]).encode());return h.hexdigest()
def meshes():return sorted([o for o in bpy.data.objects if o.type=='MESH'],key=lambda x:x.name)
def character_meshes():return [o for o in meshes() if o.name.startswith('Okk |')]
def ratios():
 lo,hi=bb(character_meshes());h=hi[2]-lo[2];out={'whole_w_h':(hi[0]-lo[0])/h,'whole_d_h':(hi[1]-lo[1])/h}
 for o in character_meshes():
  a,b=bb([o]);d=[b[i]-a[i] for i in range(3)];out[o.name]={'w':d[0],'d':d[1],'h':d[2],'w_over_h':d[0]/max(d[2],1e-8),'d_over_h':d[1]/max(d[2],1e-8),'h_over_whole':d[2]/h,'center_z_over_whole':(.5*(a[2]+b[2])-lo[2])/h}
 for a,b in [('orange cushion hood','continuous terraced shag torso'),('lemon face insert','orange cushion hood'),('layered elongated soft sleeve -1','continuous terraced shag torso'),('separate long flared cloth trouser -1','continuous terraced shag torso')]:
  x,y=out['Okk | '+a],out['Okk | '+b];out['relative '+a+' / '+b]={k:x[k]/max(y[k],1e-8) for k in ('w','d','h')}
 return out
bpy.context.view_layer.update();ms=meshes();assert len(ms)==24
before_hash={o.name:digest(o) for o in ms};before=ratios();lo,hi=bb(character_meshes());H=hi[2]-lo[2];center=Vector([(lo[i]+hi[i])/2 for i in range(3)])
owners={'Okk | render-only hood shag pile':'Okk | orange cushion hood','Okk | render-only torso pile':'Okk | continuous terraced shag torso'}
for stem in ('layered elongated soft sleeve','separate long flared cloth trouser'):
 for sign in (-1,1):owners[f'Okk | {stem} {sign} | shag pile']=f'Okk | {stem} {sign}'
plan={'baseline_sha256':hashlib.sha256(baseline.read_bytes()).hexdigest(),'reference':'PDF P46 real photo shows long downward shag; uncalibrated pose does not supply exact physical strand length. User requests stronger and longer fur only.','before':before,'targets':'All 24 mesh hashes and naked proportions identical; six pile groups lengthened, misplaced roots reattached, preserve face, horns, fingers, shoes.','whole_height':H}
(P/'Okk-R04b-Plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2))
def bvh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();b=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear();return b
protect=[o for o in ms if any(s in o.name for s in ('face insert','frown opening','tooth','tongue','finger','lightning horn','overshoe','applique'))]+[bpy.data.objects[n] for n in ('Eye Left','Eye Right')]
boxes=[bb([o]) for o in protect];down=Vector((0,0,-1))
def blocked(q):return any(all(a[i]-.003<=q[i]<=b[i]+.003 for i in range(3)) for a,b in boxes)
def pathlen(a):return sum((q-p).length for p,q in zip(a[:-1],a[1:]))
rows=[];rng=random.Random(34077)
for name,owner in owners.items():
 o=bpy.data.objects[name];tree=bvh(bpy.data.objects[owner]);mat=o.matrix_world.copy();inv=mat.inverted();oldlens=[];newlens=[];br=[];ar=[];tip=[];reattached=0;guarded=0;scale=1.43 if 'hood' in name or 'torso' in name else 1.50;flip=-1 if 'sleeve' in name or 'trouser' in name else 1
 for s in o.data.splines:
  assert s.type=='POLY' and len(s.points)==3
  pts=s.points;old=[mat@Vector(p.co[:3]) for p in pts];r=old[0];nearest,n,_,d=tree.find_nearest(r);n*=flip;signed=(r-nearest).dot(n);br.append(abs(signed));L=pathlen(old);oldlens.append(L)
  root=r if abs(signed+.001)<.002 else nearest-.001*n;reattached+=int((r-root).length>1e-6)
  v=old[-1]-r;tangent=v-n*v.dot(n);g=down-n*down.dot(n)
  if tangent.length<1e-6:tangent=g
  if tangent.length<1e-6:tangent=n.cross(Vector((1,0,0)))
  if tangent.length<1e-6:tangent=n.cross(Vector((0,1,0)))
  tangent.normalize()
  if g.length>1e-6:tangent=(.55*tangent+.45*g.normalized()).normalized()
  length=min(L*scale*rng.uniform(.94,1.06),H*.042);a=root+length*(.53*n+.16*tangent);end=root+length*(.72*n+.56*tangent);proposed=[root,a,end]
  if blocked(a) or blocked(end):
   guarded+=1;proposed=[root]+[root+(q-r) for q in old[1:]];nearest2,n2,_,_=tree.find_nearest(proposed[-1])
   if (proposed[-1]-nearest2).dot(n2)*flip<.005:proposed=[root,root+n*L*.45,root+n*L*.85]
  for p,q in zip(pts,proposed):p.co=(*(inv@q),p.co.w)
  actual=[mat@Vector(p.co[:3]) for p in pts];newlens.append(pathlen(actual));nn,normal,_,dist=tree.find_nearest(actual[0]);ar.append(dist);tloc,tn,_,_=tree.find_nearest(actual[-1]);tip.append((actual[-1]-tloc).dot(tn)*flip)
 o.data.bevel_depth*=1.15;o.hide_render=False
 row={'curve':name,'owner':owner,'normal_orientation_correction':flip,'strands':len(oldlens),'median_before':statistics.median(oldlens),'median_after':statistics.median(newlens),'max_root_distance_before':max(br),'max_root_distance_after':max(ar),'median_root_distance_after':statistics.median(ar),'median_visible_tip_after':statistics.median(tip),'reattached':reattached,'guarded':guarded,'tip_inside_after_fraction':sum(v<=0 for v in tip)/len(tip)};rows.append(row);print(row,flush=True)
 assert row['median_after']>row['median_before']*1.08,row
 assert row['max_root_distance_after']<.003,row
assert before_hash=={o.name:digest(o) for o in meshes()};blockout=ratios();assert blockout==before
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True);bpy.ops.wm.open_mainfile(filepath=str(output));bpy.context.view_layer.update()
assert before_hash=={o.name:digest(o) for o in meshes()};reopened=ratios();assert reopened==before
assert sum(len(bpy.data.objects[n].data.splines) for n in owners)==sum(r['strands'] for r in rows)
assert not bpy.data.libraries and not [i for i in bpy.data.images if i.source in ('FILE','MOVIE','SEQUENCE','TILED') or i.packed_file]
qa={'baseline':baseline.name,'baseline_sha256':plan['baseline_sha256'],'candidate':output.name,'sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'status':'editable review candidate; physical photograph not calibrated','reopened':True,'all_mesh_geometry_hashes_identical':True,'protected_mesh_count':24,'before_ratios':before,'blockout_ratios':blockout,'reopened_ratios':reopened,'curves':rows,'reference_images':0,'linked_libraries':0,'privacy':'No original sources embedded.','notes':'User-directed material envelope change only. No calibrated physical-photo acceptance.'}
(P/'Okk-R04b-QA.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2));print('REOPEN QA OK',flush=True)
def setup():
 sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True;sc.render.resolution_x=650;sc.render.resolution_y=740;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.threads_mode='FIXED';sc.render.threads=2;return sc
def render(sc,cam,name):
 sc.camera=cam;sc.render.filepath=str(P/name);bpy.ops.render.render(write_still=True)
def detail(sc,front,name):
 cam=front.copy();cam.data=front.data.copy();sc.collection.objects.link(cam);aim=Vector((center.x,center.y,lo[2]+H*.76));cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
 if cam.data.type=='ORTHO':cam.data.ortho_scale*=.54
 else:cam.data.lens*=1.8
 render(sc,cam,name)
sc=setup();front=bpy.data.objects['Front'];render(sc,front,'Okk-R04b-Front.png');detail(sc,front,'Okk-R04b-Detail.png');render(sc,bpy.data.objects['Side'],'Okk-R04b-Side.png');render(sc,bpy.data.objects['Back'],'Okk-R04b-Rear.png')
bpy.ops.wm.open_mainfile(filepath=str(baseline));sc=setup();front=bpy.data.objects['Front'];render(sc,front,'Okk-R03b-Review-Front.png');detail(sc,front,'Okk-R03b-Review-Detail.png')
