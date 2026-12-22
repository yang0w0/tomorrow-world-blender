import bpy as b, math, json,hashlib
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
src=P/'Welcome-R02.blend';out=P/'Welcome-R02b.blend'
b.ops.wm.open_mainfile(filepath=str(src))
D=b.data.objects
def meshboot(n,loc,scale,material):
 b.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,location=loc);o=b.context.object;o.name=n;o.scale=scale;b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for v in o.data.vertices:
  if v.co.z<-.105:v.co.z=-.105
 for p in o.data.polygons:p.use_smooth=True
 o.data.materials.append(material)
 return o
boot=b.data.materials['Welcome | orangey golden boot plush']
white=b.data.materials['Welcome | ivory white cuff and toe']
for s in (-1,1):
 x=s*.42
 b.data.objects.remove(D[f'Welcome | white tip of shoe {s:+d}'],do_unlink=True)
 meshboot(f'Welcome | rounded forward orange boot foot {s:+d}',(x,-.20,.12),(.32,.45,.14),boot)
 meshboot(f'Welcome | visible white shoe toe tip {s:+d}',(x,-.60,.075),(.23,.10,.065),white)
 # hand slightly wider and longer while maintaining wrist link
 ctr=Vector((s*1.08,-.10,1.48))
 for o in list(b.data.objects):
  if any(o.name.startswith(k) for k in ('Welcome | ivory palm','Welcome | white glove finger','Welcome | white glove thumb')) and f'{s:+d}' in o.name:
   M=o.matrix_world;I=M.inverted()
   for v in o.data.vertices:
    p=M@v.co; v.co=I@(ctr+(p-ctr)*1.17)
   o.data.update()
for o in D:
 if o.type=='CAMERA':
  o.location.z=1.72
  o.rotation_euler=(Vector((0,0,1.72))-o.location).to_track_quat('-Z','Y').to_euler()
  o.data.ortho_scale=4.05
s=b.context.scene;s.camera=D['Front']
b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
b.ops.wm.open_mainfile(filepath=str(out))
q=json.loads((P/'Welcome-R02-QA.json').read_text());q.update({'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'objects':len(b.data.objects),'reopened':True,'image_datablocks':[i.name for i in b.data.images],'foot_tip_and_floor_correction':True,'external_libraries':len(b.data.libraries)})
(P/'Welcome-R02b-QA.json').write_text(json.dumps(q,indent=2))
s=b.context.scene;s.render.resolution_percentage=85;s.cycles.samples=8;s.cycles.use_denoising=True
for angle in ['Front','Side','Back']:
 s.camera=b.data.objects[angle];s.render.filepath=str(P/f'Welcome-R02b-{angle}.png');b.ops.render.render(write_still=True)
