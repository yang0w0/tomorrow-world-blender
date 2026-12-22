import bpy as b, math, hashlib, json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
src=P/'DJ-R04-Editable.blend';out=P/'DJ-R05b-PDF-Editable.blend'
b.ops.wm.open_mainfile(filepath=str(src))
D=b.data.objects
legs=[D['Lilac lower pile leg -1'],D['Lilac lower pile leg 1']]
pile=D['Independent directional yarn pile']
delta=.43
# Subject image P46 left top, physical photo, not drawings: exposed pink trousers and red footwear
# span about 150 px; red torso spans about 151px. Keep footwear planted, increase leg length.
# No estimated photographic camera lock, preserve neutral head, arms, face and torso geometry.
def adjust(p):
 x,y,z=p;return Vector((x,y,z+delta*min(1,max(0,(z-.15)/(.775-.15)))))
def deform(o,f):
 M=o.matrix_world.copy();inv=M.inverted()
 if o.type=='MESH':
  for v in o.data.vertices:v.co=inv@f(M@v.co)
  o.data.update()
 else:
  for spl in o.data.splines:
   for pt in spl.points:pt.co=(*(inv@f(M@pt.co.to_3d())),pt.co.w)
for o in legs+[pile]:deform(o,adjust)
protected=['Red softened DJ footwear','Optional render floor']
for o in list(D):
 if o in legs or o==pile or any(o.name.startswith(p) for p in protected):continue
 if o.type=='MESH':o.location.z+=delta
# Camera framing only, equal scale front/side/rear.
for o in D:
 if o.type=='CAMERA':
  o.location.z+=delta/2
  o.data.ortho_scale+=delta*.7
# Pink textile (source physical light is uncontrolled; approximate pink-magenta, not measured color).
m=b.data.materials['Lilac leg pile'];m.diffuse_color=(.56,.245,.44,1)
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=m.diffuse_color
b.context.view_layer.update()
# P46 photo has visible broken charcoal horizontal cuff joins, both trousers.
# Trace evaluated surface radially. Use separate editable short seam curves, not texture/reference pixels.
def tree(o):
 dg=b.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);M=e.matrix_world;mesh=e.to_mesh()
 t=BVHTree.FromPolygons([M@v.co for v in mesh.vertices],[tuple(p.vertices) for p in mesh.polygons]);e.to_mesh_clear();return t
seammat=b.data.materials['Graphite short brushed fabric']
for k,o in enumerate(legs):
 t=tree(o);cx=(-1 if k==0 else 1)*.279;cy=-.065
 for j,z in enumerate((.30,.445)):
  curve=b.data.curves.new(f'Editable cuff stitch geometry {k} {j}','CURVE');curve.dimensions='3D';curve.bevel_depth=.009;curve.bevel_resolution=2
  spl=curve.splines.new('POLY');spl.points.add(55);spl.use_cyclic_u=True
  for a,pt in enumerate(spl.points):
   angle=2*math.pi*a/56;v=Vector((math.cos(angle),math.sin(angle),0))
   zz=z+.013*math.sin(a*math.pi*.72)+.007*math.cos(a*.6)
   p,n,_,_=t.ray_cast(Vector((cx,cy,zz))+v*1.5,-v)
   if p is None:raise RuntimeError('cuff surface not found')
   pt.co=(*(p+n*.008),1)
  ob=b.data.objects.new(f'Charcoal irregular cuff stitch {k}-{j}',curve);b.context.collection.objects.link(ob);curve.materials.append(seammat)
# P46 physical photograph and neutral front drawing agree on narrower cabinet than R04.
# Narrow overall transverse envelopes; preserve circular dial/button geometry and sleeve section.
for o in list(b.data.objects):
 n=o.name
 if o.type not in {'MESH','CURVE'} or n.startswith('Optional render floor'):continue
 if n.startswith(('Lilac lower','Independent directional','Red softened','Charcoal irregular')):
  deform(o,lambda p:Vector((p.x*.85,p.y,p.z)))
 elif n.startswith(('Outer sleeve','Yellow fabric mitten')):
  o.location.x-=math.copysign(.14,o.location.x)
 elif n.startswith('Body •') or n.startswith('Rear understated'):
  deform(o,lambda p:Vector((p.x*.78,p.y,p.z)))
 elif n.startswith('Left raised button'):
  o.location.x*=.78
 elif n.startswith(('Large •','Large dial','Large hub')):
  o.location.x+=.369*.15
 elif n.startswith(('Small •','Small dial','Small hub')):
  o.location.x-=.395*.15
 elif n.startswith(('Head •','Antenna loop stem','Left antenna','Right antenna','Soft padded antenna','Lilac cassette strip','Cassette indicator','Cassette corner','Short soft sage')):
  deform(o,lambda p:Vector((p.x*.85,p.y,p.z)))
b.context.view_layer.update()
assert not list(b.data.images)
assert len(b.data.libraries)==0
b.context.scene['Revision']='DJ R05b: physically photographed trousers proportion from private P46; depth and exact camera unverified; no source image stored.'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
b.ops.wm.open_mainfile(filepath=str(out))
assert not list(b.data.images)
qa={'baseline_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'reopened':True,'image_data':len(b.data.images),'linked_libraries':len(b.data.libraries),'source':'User PDF P46 physical photo (private), drawings for neutral posture only','photo_calibrated':False,'body_height':1.01,'baseline_hem_to_ground':.55-.029,'revised_hem_to_ground':.98-.029,'old_ratio':(.55-.029)/1.01,'new_ratio':(.98-.029)/1.01,'physical_photo_ratio_approx':150/151,'upper_parts_rigidly_translated_z':delta,'foot_z_contact_preserved':True,'head_width_scale':.85,'torso_width_scale':.78,'leg_stance_and_foot_width_scale':.85,'head_width_height_after':1.72*.85/.899,'torso_width_height_after':1.27*.78/1.01,'editable_cuff_stitches':4,'material_note':'approximate warm pink from photo; lighting uncalibrated'}
(P/'DJ-R05b-QA.json').write_text(json.dumps(qa,indent=2))
s=b.context.scene;s.render.resolution_percentage=80;s.cycles.samples=6;s.cycles.use_denoising=True
for v in ['Front','Side','Rear']:
 s.camera=b.data.objects[v];s.render.filepath=str(P/f'DJ-R05b-{v}.png');b.ops.render.render(write_still=True)
