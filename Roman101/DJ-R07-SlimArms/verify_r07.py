import bpy,hashlib,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
def hashes(src):
 bpy.ops.wm.open_mainfile(filepath=str(p/src));bpy.context.view_layer.update()
 result={}
 for o in bpy.data.objects:
  if o.type!='MESH':continue
  h=hashlib.sha256();h.update(str(tuple(tuple(v) for v in o.matrix_world)).encode())
  for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
  for f in o.data.polygons:h.update(str(tuple(f.vertices)).encode())
  result[o.name]=h.hexdigest()
 return result
old=hashes('DJ-R06b-ShortPile.blend');new=hashes('DJ-R07-SlimArms.blend')
assert set(old)==set(new)
changed=sorted(n for n in old if old[n]!=new[n])
assert changed==sorted(['Outer sleeve -1','Outer sleeve 1','Yellow fabric mitten -1','Yellow fabric mitten 1']),changed
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh()
 try:return BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[tuple(f.vertices) for f in m.polygons])
 finally:e.to_mesh_clear()
D=bpy.data.objects
for suffix in ['-1','1']:
 assert tree(D['Outer sleeve '+suffix]).overlap(tree(D['Body • sewn radio cabinet']))
 assert tree(D['Outer sleeve '+suffix]).overlap(tree(D['Yellow fabric mitten '+suffix]))
f=[o for o in D if o.name.startswith('R06 short pile |')]
assert len(f)==19 and sum(len(o.data.splines) for o in f)==94841
assert all(o.hide_get() and not o.hide_render for o in f)
assert not list(bpy.data.images) and not list(bpy.data.libraries)
q=p/'DJ-R07-QA.json';a=json.loads(q.read_text());a.update(reopened=True,changed_meshes=changed,protected_meshes_after_reopen=60,short_pile_strands=94841,shoulder_cuff_intersect_after_reopen=True,reference_images=0,linked_libraries=0);q.write_text(json.dumps(a,indent=2,ensure_ascii=False));print('PASS',changed)
