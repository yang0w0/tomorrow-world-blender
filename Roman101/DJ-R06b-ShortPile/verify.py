import bpy,hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parent
def digest(src):
 bpy.ops.wm.open_mainfile(filepath=str(p/src));bpy.context.view_layer.update()
 def d(o):
  h=hashlib.sha256();h.update(str(tuple(tuple(v) for v in o.matrix_world)).encode())
  for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
  for f in o.data.polygons:h.update(str(tuple(f.vertices)).encode())
  return h.hexdigest()
 return {o.name:d(o) for o in bpy.data.objects if o.type=='MESH'}
old=digest('DJ-R05b-PDF-Editable.blend');new=digest('DJ-R06b-ShortPile.blend')
assert old==new,len(old)
fibers=[o for o in bpy.data.objects if o.name.startswith('R06 short pile |')]
assert sum(len(o.data.splines) for o in fibers)==94841
assert all(o.hide_get() and not o.hide_render for o in fibers)
assert not list(bpy.data.images) and not list(bpy.data.libraries)
q=p/'DJ-R06b-QA.json';a=json.loads(q.read_text());a.update(reopened=True,reopened_original_mesh_hashes_identical=True,new_fiber_objects=len(fibers),render_only=True,rendered_views=['Front','Detail','Side','Rear'],same_virtual_camera_before_after=['Front','Detail'])
q.write_text(json.dumps(a,indent=2,ensure_ascii=False));print('PASS',len(old),len(fibers))
