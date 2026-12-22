import bpy,bmesh,json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
def audit(name):
 bpy.ops.wm.open_mainfile(filepath=str(P/name));d={}
 for o in bpy.data.objects:
  if o.type=='MESH' and not o.name.startswith('Optional render floor'):
   bm=bmesh.new();bm.from_mesh(o.data);d[o.name]=[len(bm.verts),len(bm.faces),sum(e.is_boundary for e in bm.edges)];bm.free()
 return d
a=audit('Goodbye-R04-Editable.blend');b=audit('Goodbye-R05-PDF.blend')
assert a==b,(a,b)
assert len(bpy.data.libraries)==0 and not any(i.packed_file or i.source not in {'GENERATED','VIEWER'} for i in bpy.data.images)
q=json.loads((P/'Goodbye-R05-QA.json').read_text());q['all_mesh_topology_and_boundary_counts_unchanged']=True;q['mesh_count']=len(a);q['reopen_verification']='Blender 5.2.0 LTS; manual QA with unchanged topology; no photo calibrated acceptance'
(P/'Goodbye-R05-QA.json').write_text(json.dumps(q,indent=2))
print('PASS',len(a))
