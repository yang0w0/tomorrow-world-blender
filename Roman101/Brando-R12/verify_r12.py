import bpy as b,hashlib,struct,json, pathlib
P=pathlib.Path(__file__).resolve().parent
def capture(f):
 b.ops.wm.open_mainfile(filepath=str(P/f))
 out={}
 for o in b.data.objects:
  if o.type=='MESH':
   h=hashlib.sha256()
   for v in o.data.vertices:
    p=o.matrix_world@v.co;h.update(struct.pack('ddd',*p))
   out[o.name]=h.hexdigest()
  elif o.type=='CURVE':
   h=hashlib.sha256()
   for spline in o.data.splines:
    for pt in spline.points:
     p=o.matrix_world@pt.co.to_3d();h.update(struct.pack('ddd',*p))
   out[o.name]=h.hexdigest()
 return out
a=capture('Brando-R11b.blend');c=capture('Brando-R12.blend')
changed=[k for k in a if k not in c or a[k]!=c[k]]
print("CHANGED",changed)
print("IMAGES",[(i.name,i.source,bool(i.packed_file)) for i in b.data.images])
print("LIBRARIES",len(b.data.libraries))
assert all(n.startswith(('Suit |','Chest ice lightning','Tail dorsal padded crest')) for n in changed),changed
assert set(a)==set(c)
assert len(b.data.libraries)==0
q=json.loads((P/'Brando-R12-QA.json').read_text());q['changed_mesh_or_curve_objects_vs_R11b']=changed;q['nonbody_protected_geometry_unchanged']=True;q['external_linked_libraries']=0;q['image_datablocks']=[i.name for i in b.data.images];(P/'Brando-R12-QA.json').write_text(json.dumps(q,indent=2))
