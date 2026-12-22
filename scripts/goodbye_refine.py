import bpy,math,hashlib,json
from mathutils import Vector
from pathlib import Path
P=Path(__file__).parent
src=P/'Goodbye-R04-Editable.blend';dst=P/'Goodbye-R05-PDF.blend'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='8fc46f607866e7f0554b78288996d19ca63b0f2996b5f9085cf10bdb72e91768'
D=bpy.data.objects
def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def bounds(o):
 pts=[o.matrix_world@Vector(v) for v in o.bound_box];return [(min(p[i] for p in pts),max(p[i] for p in pts)) for i in range(3)]
def deform(o,f):
 M=o.matrix_world.copy();I=M.inverted()
 if o.type=='MESH':
  for v in o.data.vertices:v.co=I@f(M@v.co)
 elif o.type=='CURVE':
  for sp in o.data.splines:
   for pt in sp.points:
    q=I@f(M@pt.co.to_3d());pt.co=(*q,pt.co.w)
   for pt in sp.bezier_points:
    pt.handle_left=I@f(M@pt.handle_left);pt.handle_right=I@f(M@pt.handle_right);pt.co=I@f(M@pt.co)
 o.data.update_tag()
def body(p):
 x,y,z=p
 # P47 physical image: full broad lower body, rounded broad thighs. Design neutral stance only auxiliary.
 width=(1.30-.19*smooth(1.65,2.10,z))
 outer=1-smooth(.52,1.10,abs(x))
 fac=1.13+(width-1.13)*outer
 sep=.047*(1-smooth(.72,1.0,z))*math.tanh(x/.075)
 # P47 front design and real pose both show long visible thighs: lift belly hem and stretch legs, keep sole.
 dz=.33*smooth(.22,.55,z)*(1-smooth(.55,1.55,z))
 return Vector((x*fac+sep,y,z+dz))
def cap(p):
 x,y,z=p; return Vector((x,y,2.035+(z-2.035)*.86))
names=[o.name for o in D if o.type in {'MESH','CURVE'} and not o.name.startswith('Optional render floor')]
old={o.name:bounds(o) for o in D if o.type=='MESH' and not o.name.startswith('Optional render floor')}
for n in names:
 o=D[n]
 if n in {'Broad soft mushroom canopy','Left cap patch','Right cap patch','Upper cap patch','Side patch inferred','Rear patch inferred','Top orange sprout neck','Top padded heart'}:deform(o,cap)
 elif n.startswith('Goodbye warm dark foot'):
  def shoe(p):
   q=body(p);q.z=.027+(p.z-.027)*1.47;return q
  deform(o,shoe)
 else:deform(o,body)
# Physical photo red cap and shoes; muted orange heart reserved.
def mat(name,col):
 m=bpy.data.materials[name];m.diffuse_color=(*col,1)
 for n in m.node_tree.nodes:
  if n.type=='BSDF_PRINCIPLED':n.inputs['Base Color'].default_value=(*col,1)
mat('Soft golden-orange cap velour',(.80,.024,.010))
mat('Deeper orange brim band',(.72,.016,.006))
mat('Deep sunflower long-pile body',(.95,.66,.018))
mat('Warm orange chest heart cloth',(.98,.41,.055))
bpy.context.view_layer.update()
# Keep cap patch/sprout as independent editable inferred features; red upper heart per design backing.
red=bpy.data.materials['Soft golden-orange cap velour']
for k in ('Top orange sprout neck','Top padded heart','Orange soft cap-side seed -1','Orange soft cap-side seed 1','Small orange rear seam button'):
 o=D[k];o.data.materials.clear();o.data.materials.append(red)
# Slightly shorten groom length visually via preserving unchanged curve topology; no geometry hidden.
bpy.context.view_layer.update()
sc=bpy.context.scene;sc['Revision']='R05 PDF P47 photo-priority: broad lower torso, larger shoe cuff, neutral separation, red cap/feet, cap height reduced. Pose/photo calibration unresolved.'
assert not bpy.data.libraries
assert not [i.name for i in bpy.data.images if i.source not in {'GENERATED','VIEWER'} or i.packed_file]
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dst))
import bmesh
manif=[]
for o in bpy.data.objects:
 if o.type=='MESH' and not o.name.startswith('Optional render floor'):
  bm=bmesh.new();bm.from_mesh(o.data);manif.append({'name':o.name,'boundary_edges':sum(e.is_boundary for e in bm.edges)});bm.free()
print('Boundary counts',[(d['name'],d['boundary_edges']) for d in manif if d['boundary_edges']]); assert not any(d['boundary_edges'] for d in manif if d['name'] in ['Broad soft mushroom canopy','Yellow plush • continuous face and torso','Yellow leg -1','Yellow leg 1','Goodbye warm dark foot -1','Goodbye warm dark foot 1'])
qa={'model_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'baseline_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'reference':'User PDF p47 only; real photographed mascot tilted, neutral drawing for pose/depth; no calibrated camera claim','reopened':True,'images':[i.name for i in bpy.data.images],'links':len(bpy.data.libraries),'manifold':manif,'bounds_before':old,'bounds_after':{o.name:bounds(o) for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Optional render floor')}}
(P/'Goodbye-R05-QA.json').write_text(json.dumps(qa,indent=2))
sc=bpy.context.scene;sc.render.resolution_percentage=90;sc.render.image_settings.file_format='PNG';sc.cycles.samples=min(9,sc.cycles.samples);sc.cycles.use_denoising=True
for view in ('Front','Side','Rear'):
 sc.camera=bpy.data.objects[view];sc.render.filepath=str(P/f'Goodbye-R05-{view}.png');bpy.ops.render.render(write_still=True)
