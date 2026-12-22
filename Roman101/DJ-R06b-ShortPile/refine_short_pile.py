import bpy, math, random, hashlib, json
from mathutils import Vector
from pathlib import Path
from collections import defaultdict
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent
src=root/'DJ-R05b-PDF-Editable.blend'
out=root/'DJ-R06b-ShortPile.blend'
assert bpy.app.version[:2]==(5,2)
assert hashlib.sha256(src.read_bytes()).hexdigest()=='588dcd0dc57f7e2ca14a57de787d75e6d50b52775bb19f119641c5d43a6c1656'
rng=random.Random(6605)
scene=bpy.context.scene
objects=list(bpy.data.objects)
def digest(o):
 h=hashlib.sha256();h.update(str(tuple(tuple(v) for v in o.matrix_world)).encode())
 for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
 for p in o.data.polygons:h.update(str(tuple(p.vertices)).encode())
 return h.hexdigest()
before={o.name:digest(o) for o in objects if o.type=='MESH'}
# Cloth body surfaces: selection determined from existing explicit mesh identity, not colour guesses.
def target(o):
 if o.type!='MESH':return False
 n=o.name
 return n.startswith(('Head •','Body •','Outer sleeve','Yellow fabric mitten','Red softened DJ footwear','Soft padded antenna','Antenna loop stem','Left antenna','Right antenna'))
cloth=[o for o in objects if target(o)]
assert any(o.name.startswith('Body •') for o in cloth)
assert any(o.name.startswith('Head •') for o in cloth)
assert len(cloth)>=6
def principled(m):
 return next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m.use_nodes else None
def setv(n,key,val):
 if key in n.inputs:
  for l in list(n.inputs[key].links):n.id_data.links.remove(l)
  n.inputs[key].default_value=val
# Preserve base colors and existing patterned surfaces, change optical response only.
# Duplicate materials on targeted meshes to avoid altering unrelated hard/cassette markings.
mats={}
def soft_material(original):
 if original.name in mats:return mats[original.name]
 m=original.copy();m.name=original.name+' | matte microfiber cloth'
 if not m.use_nodes:m.use_nodes=True
 n=principled(m)
 if not n:raise RuntimeError('No editable BSDF '+original.name)
 color=tuple(n.inputs['Base Color'].default_value)
 setv(n,'Roughness',.89);setv(n,'Specular IOR Level',.17);setv(n,'Metallic',0)
 setv(n,'Coat Weight',0);setv(n,'Sheen Weight',.34);setv(n,'Sheen Roughness',.78);setv(n,'Sheen Tint',tuple(.2+.8*x for x in color[:3])+(1,))
 nodes=m.node_tree.nodes;links=m.node_tree.links
 tex=nodes.new('ShaderNodeTexCoord');tex.label='Local fabric coordinate'
 noise=nodes.new('ShaderNodeTexNoise');noise.label='Fine randomized nap';noise.inputs['Scale'].default_value=190;noise.inputs['Detail'].default_value=2.0;noise.inputs['Roughness'].default_value=.65
 links.new(tex.outputs['Generated'],noise.inputs['Vector'])
 bump=nodes.new('ShaderNodeBump');bump.label='Fine microfiber relief';bump.inputs['Strength'].default_value=.30;bump.inputs['Distance'].default_value=.009
 links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],n.inputs['Normal'])
 # Microscopic dye variation, no large colour patches or noise masking motifs.
 if not n.inputs['Base Color'].is_linked:
  ramp=nodes.new('ShaderNodeValToRGB');ramp.label='Subtle thread colour'
  for e,mult in zip(ramp.color_ramp.elements,(.86,1.10)):
   e.color=tuple(min(1,c*mult) for c in color[:3])+(1,)
  links.new(noise.outputs['Fac'],ramp.inputs['Fac']);links.new(ramp.outputs['Color'],n.inputs['Base Color'])
 mats[original.name]=m
 return m
for o in cloth:
 for i,m in enumerate(list(o.data.materials)):
  if m:o.data.materials[i]=soft_material(m)
# Existing lower-leg pile stays, but harmonize diffuse optics. Face graphic materials stay untouched.
for o in objects:
 if o.type!='MESH' or not o.name.startswith('Lilac lower pile leg'):continue
 for i,m in enumerate(list(o.data.materials)):
  if m:o.data.materials[i]=soft_material(m)
# Cloth buttons, edges and fabric face motifs get matte response only, no new geometry in front of marks.
for o in objects:
 if o.type!='MESH' or target(o) or not o.name.startswith(('Left raised button','Large •','Small •','Large dial','Small dial','Large hub','Small hub','Lilac cassette','Cassette indicator','Cassette corner','Short soft sage')):continue
 for i,m in enumerate(list(o.data.materials)):
  if not m:continue
  n=principled(m)
  if n:
   setv(n,'Roughness',.78);setv(n,'Specular IOR Level',.20);setv(n,'Coat Weight',0)
# Rayon-like short physical fibres, attached to evaluated owner surface. Independent editable curves.
collection=bpy.data.collections.new('R06 | short textile pile (render only)')
scene.collection.children.link(collection)
fiber_mats={}
def fiber(mat):
 key=mat.name
 if key in fiber_mats:return fiber_mats[key]
 m=bpy.data.materials.new(key+' | short fibre');m.use_nodes=True
 c=tuple(mat.diffuse_color)
 if len(c)!=4:c=(.5,.5,.5,1)
 p=principled(m)
 setv(p,'Base Color',tuple(min(1,v*1.08) for v in c[:3])+(1,))
 setv(p,'Roughness',.9);setv(p,'Specular IOR Level',.1);setv(p,'Sheen Weight',.32);setv(p,'Sheen Tint',tuple(.2+.8*x for x in c[:3])+(1,))
 m.diffuse_color=c;fiber_mats[key]=m;return m
dg=bpy.context.evaluated_depsgraph_get()
stats={}
for o in cloth:
 ev=o.evaluated_get(dg);mesh=ev.to_mesh();mesh.calc_loop_triangles()
 M=ev.matrix_world;N=M.to_3x3().inverted().transposed()
 bymat=defaultdict(list);areas=defaultdict(float)
 for tri in mesh.loop_triangles:
  verts=[M@mesh.vertices[i].co for i in tri.vertices]
  area=(verts[1]-verts[0]).cross(verts[2]-verts[0]).length*.5
  if area<1e-10:continue
  poly=mesh.polygons[tri.polygon_index];idx=poly.material_index
  ns=[(N@mesh.vertices[i].normal).normalized() for i in tri.vertices]
  bymat[idx].append((verts,ns,area));areas[idx]+=area
 face=o.name.startswith('Head •')
 total=0
 for idx,records in bymat.items():
  if idx>=len(o.data.materials) or not o.data.materials[idx]:continue
  density=5400 if face else 8000
  length=.006 if face else .011
  count=max(12,min(32000,round(areas[idx]*density)))
  weights=[r[2] for r in records]
  samples=rng.choices(records,weights=weights,k=count)
  cu=bpy.data.curves.new('Short pile | '+o.name+' | '+str(idx),'CURVE')
  cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=.0010;cu.bevel_resolution=0
  cu.materials.append(fiber(o.data.materials[idx]))
  for verts,ns,_ in samples:
   a,b=rng.random(),rng.random()
   if a+b>1:a,b=1-a,1-b
   c=1-a-b
   p=verts[0]*a+verts[1]*b+verts[2]*c
   n=(ns[0]*a+ns[1]*b+ns[2]*c).normalized()
   tangent=Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-1,1)))
   tangent-=n*tangent.dot(n)
   if tangent.length<1e-6:tangent=n.cross(Vector((1,0,0)))
   tangent.normalize()
   # Short, lightly bent nap. Root seated inside cloth, not floating.
   L=length*rng.uniform(.55,1.35)
   start=p-n*.0008;mid=p+n*L*.42+tangent*L*.14;end=p+n*L*.70+tangent*L*.42
   spl=cu.splines.new('POLY');spl.points.add(2)
   for q,co,rad in zip(spl.points,(start,mid,end),(1,.72,.15)):
    q.co=(*co,1);q.radius=rad
  ob=bpy.data.objects.new('R06 short pile | '+o.name+' | '+str(idx),cu);collection.objects.link(ob)
  ob.hide_set(True);ob.hide_render=False;ob['surface_owner']=o.name
  total+=count
 ev.to_mesh_clear();stats[o.name]=total
# Exact original structural meshes remain unmodified.
bpy.context.view_layer.update()
assert all(before[o.name]==digest(o) for o in objects if o.type=='MESH'), 'Original geometry changed'
assert not list(bpy.data.images) and len(bpy.data.libraries)==0, 'Unexpected dependency'
scene['Revision']='DJ R06: shape locked to R05b, matte microfiber with render-only short pile; no reference images embedded.'
scene['UserApprovedBase']='DJ-R05b'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
qa=dict(baseline=src.name,baseline_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),sha256=hashlib.sha256(out.read_bytes()).hexdigest(),protected_meshes=len(before),mesh_geometry_unchanged=True,short_pile_strands=sum(stats.values()),strands_by_owner=stats,material_names=list(mats),image_data=0,linked_libraries=0,physical_photo_camera_calibrated=False,source='User supplied physical photo, material judgment only; no source pixels stored',status='review candidate')
(root/'DJ-R06b-QA.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False))
print(json.dumps(qa,indent=2))
