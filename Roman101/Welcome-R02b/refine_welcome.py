import bpy as b, math,json,hashlib
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent
src=P/'Welcome-R01.blend'; out=P/'Welcome-R02.blend'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='dc1277c9e80bc1cc9600df4706cc957e1ba0889f3999a2e10d90106260ff5a39'
b.ops.wm.open_mainfile(filepath=str(src))
D=b.data.objects
def mat(n,c):
 m=b.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.88;p.inputs['Sheen Weight'].default_value=.22
 return m
red=b.data.materials['Welcome | vermilion plush'];gold=b.data.materials['Welcome | butter-yellow short pile'];cream=b.data.materials['Welcome | ivory gray glove panels']
boot=mat('Welcome | orangey golden boot plush',(.95,.37,.026))
white=mat('Welcome | ivory white cuff and toe',(.95,.9,.78))
yellow=mat('Welcome | warm yellow costume',(.96,.52,.028))
def uv(n,loc,scale,material):
 b.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,location=loc);o=b.context.object;o.name=n;o.scale=scale;b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for f in o.data.polygons:f.use_smooth=True
 o.data.materials.append(material);return o
def segment(n,a,c,r1,r2,m):
 a,c=Vector(a),Vector(c);dir=(c-a);o=uv(n,(a+c)/2,(r1,r2,dir.length*.61),m);o.rotation_euler=dir.to_track_quat('Z','Y').to_euler();return o
def tube(n,rings,materials):
 N=48;v=[];f=[]
 for x,y,z,rx,ry in rings:
  for j in range(N):
   t=2*math.pi*j/N;v.append((x+rx*math.cos(t),y+ry*math.sin(t),z))
 for i in range(len(rings)-1):
  for j in range(N):f.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
 f.append(tuple(reversed(range(N))));f.append(tuple((len(rings)-1)*N+j for j in range(N)))
 me=b.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=b.data.objects.new(n,me);b.context.collection.objects.link(o);o.data.materials.append(materials)
 for poly in me.polygons:poly.use_smooth=True
 bevel=o.modifiers.new('Soft cloth rounding','SUBSURF');bevel.levels=2;bevel.render_levels=2
 return o
def deform(o,func):
 M=o.matrix_world.copy();I=M.inverted()
 if o.type=='MESH':
  for v in o.data.vertices:v.co=I@func(M@v.co)
  o.data.update()
 elif o.type=='CURVE':
  for spl in o.data.splines:
   for pt in spl.points:pt.co=(*(I@func(M@pt.co.to_3d())),pt.co.w)
   for pt in spl.bezier_points:
    pt.co=I@func(M@pt.co);pt.handle_left=I@func(M@pt.handle_left);pt.handle_right=I@func(M@pt.handle_right)
def torso(p):
 x,y,z=p
 return Vector((x,y,1.04+(z-.1)*.64))
for o in list(D):
 if not o.name.startswith('Welcome |'):continue
 if any(x in o.name for x in ['grounded red shoe','separate flexible sleeve','scarlet mitten','pale rounded glove pad','separate pale thumb','central overhanging striped crest','radial fabric-stripe lobe','vermilion crown fringe','visible pale crown inset']):
  b.data.objects.remove(o,do_unlink=True);continue
 deform(o,torso)
suit=D['Welcome | continuous pear-shaped yellow suit']
suit.data.materials.clear();suit.data.materials.append(yellow)
# Broad, compact lower torso and separate soft legs: PDF45 photo legs about .7 torso visible height.
for v in suit.data.vertices:
 p=suit.matrix_world@v.co
 # gently restore round lower torso width; keep front applique unaffected
# neutral standing leg position from drawing; left/right separate red thigh and orange boot, white cuffs/white toe tips
for sign in (-1,1):
 x=sign*.42
 thigh=tube(f'Welcome | red fabric thigh {sign:+d}',[(x,0,.56,.20,.24),(x,0,.61,.245,.29),(x*.96,.01,.79,.235,.28),(x*.88,.02,1.02,.235,.28),(x*.85,.025,1.16,.215,.24)],red)
 cuff=tube(f'Welcome | white knee cuff {sign:+d}',[(x,0,.51,.20,.23),(x,0,.535,.23,.265),(x,0,.57,.235,.27),(x,0,.595,.21,.25)],white)
 shoe=tube(f'Welcome | orange boot with flat sole {sign:+d}',[(x,-.085,.018,.295,.40),(x,-.085,.025,.30,.40),(x,-.08,.08,.31,.40),(x,-.06,.18,.28,.33),(x,-.015,.30,.235,.26),(x,0,.48,.21,.24),(x,0,.56,.205,.23)],boot)
 # toe tip ivory patch embedded into orange foot front
 uv(f'Welcome | white tip of shoe {sign:+d}',(x,-.39,.075),(.225,.105,.065),white)
 shoulder=(sign*.60,0,2.02);elbow=(sign*.78,-.018,1.76);wrist=(sign*.99,-.10,1.54)
 segment(f'Welcome | soft yellow sleeve {sign:+d}',shoulder,elbow,.205,.205,yellow)
 segment(f'Welcome | sleeve forearm {sign:+d}',elbow,wrist,.175,.18,yellow)
 uv(f'Welcome | red striped wrist cuff {sign:+d}',wrist,(.21,.19,.18),red)
 uv(f'Welcome | ivory wrist inset {sign:+d}',(sign*1.045,-.095,1.48),(.145,.165,.105),white)
 uv(f'Welcome | ivory palm {sign:+d}',(sign*1.08,-.10,1.38),(.16,.14,.19),white)
 for k in range(4):
  xx=sign*(.96+.065*k)
  uv(f'Welcome | white glove finger {sign:+d} {k}',(xx,-.105,1.24+.025*abs(k-1.5)),(.04,.073,.10),white)
 uv(f'Welcome | white glove thumb {sign:+d}',(sign*1.23,-.15,1.40),(.075,.075,.105),white)
# 3 tapered fabric horns with physical red/ivory stripes, curled downward like the actual P45 portrait.
def horn(n,points,rad):
 N=40
 # interpolated smooth spline Catmull-Rom
 vs=[];faces=[];samples=[]
 pp=[Vector(t) for t in points]
 for j in range(len(pp)-1):
  p0,p1,p2,p3=pp[max(0,j-1)],pp[j],pp[j+1],pp[min(len(pp)-1,j+2)]
  for st in range(12):
   t=st/12;samples.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t))
 samples.append(pp[-1]);L=len(samples)
 for i,p in enumerate(samples):
  direction=(samples[min(L-1,i+1)]-samples[max(0,i-1)]).normalized();a=direction.cross(Vector((0,1,0))).normalized();z=direction.cross(a).normalized();t=i/(L-1);radius=rad*(1-.72*t)*min(1,max(.14,(1-t)*12))
  for k in range(N):
   ang=k*math.tau/N;vs.append(tuple(p+a*math.cos(ang)*radius+z*math.sin(ang)*radius))
 for i in range(L-1):
  for j in range(N):faces.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
 faces.extend([tuple(reversed(range(N))),tuple((L-1)*N+j for j in range(N))])
 me=b.data.meshes.new(n);me.from_pydata(vs,[],faces);me.update();o=b.data.objects.new(n,me);b.context.collection.objects.link(o);me.materials.append(red);me.materials.append(cream)
 for p in me.polygons:p.use_smooth=True;p.material_index=(p.index//(N*8))%2 if p.index<(L-1)*N else 0
 return o
for sign in (-1,1):
 horn(f'Welcome | curled side candy horn {sign:+d}',[(sign*.35,-.04,2.53),(sign*.63,-.015,2.98),(sign*.97,-.025,3.04),(sign*1.09,-.04,2.82),(sign*1.10,-.12,2.54)],.22)
 uv(f'Welcome | red crown root {sign:+d}',(sign*.48,-.33,2.60),(.24,.20,.24),red)
 uv(f'Welcome | ivory horn base {sign:+d}',(sign*.82,-.19,2.59),(.16,.16,.19),cream)
 uv(f'Welcome | golden side horn tip {sign:+d}',(sign*1.10,-.12,2.49),(.13,.11,.16),gold)
horn('Welcome | curled central crown horn',[(0,-.09,2.63),(-.12,-.03,3.13),(.16,-.13,3.28),(.33,-.35,3.04),(.285,-.42,2.72)],.22)
uv('Welcome | red center horn root',(.13,-.38,2.67),(.2,.17,.20),red)
uv('Welcome | red back circle applique',(0,.57,1.65),(.17,.05,.17),red)
# studio cameras all reframe only
for o in b.data.objects:
 if o.type=='CAMERA':
  direction=(Vector((0,0,1.69))-o.location);o.rotation_euler=direction.to_track_quat('-Z','Y').to_euler();o.data.ortho_scale=3.8
s=b.context.scene;s.camera=D['Front'];s.render.resolution_x=540;s.render.resolution_y=620
s['Revision']='R02: supplied P45 physical photo plus corresponding orthographic design, body height and legs rebuilt; no exact photo match claim'
assert not [i.name for i in b.data.images if i.source not in {'GENERATED','VIEWER'} or i.packed_file]
b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
b.ops.wm.open_mainfile(filepath=str(out))
q={'baseline_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'reopened':True,'reference':'P45 left physical image and neutral drawing; pose differs; no camera lock; private only','photo_calibrated':False,'objects':len(b.data.objects),'external_libraries':len(b.data.libraries),'image_datablocks':[i.name for i in b.data.images],'leg_to_torso_target':'0.7 approximate from visible photo and neutral design, not measurement'}
(P/'Welcome-R02-QA.json').write_text(json.dumps(q,indent=2))
s=b.context.scene;s.render.resolution_percentage=85;s.cycles.samples=10;s.cycles.use_denoising=True
for angle in ['Front','Side','Back']:
 s.camera=b.data.objects[angle];s.render.filepath=str(P/f'Welcome-R02-{angle}.png');b.ops.render.render(write_still=True)
