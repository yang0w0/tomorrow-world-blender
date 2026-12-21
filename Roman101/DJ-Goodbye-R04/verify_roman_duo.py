import bpy,bmesh,json,sys,hashlib,math
from pathlib import Path
from mathutils import Vector
p=Path(bpy.data.filepath)
assert p.suffix=='.blend'
cs=[c for c in bpy.data.collections if c.name.endswith('editable costume')];assert len(cs)==1
oo=list(cs[0].objects); assert len(oo)>=18
cams=[o for o in bpy.data.objects if o.type=='CAMERA']
assert set(o.name for o in cams)=={'Front','Oblique','Side','Rear'}
assert not bpy.data.libraries
assert not [im.filepath for im in bpy.data.images if im.source=='FILE' and im.filepath]
dg=bpy.context.evaluated_depsgraph_get()
meshstat=[]
for o in oo:
 if o.type!='MESH':continue
 e=o.evaluated_get(dg); mesh=e.to_mesh();bm=bmesh.new();bm.from_mesh(mesh)
 assert len(bm.faces)>0,o.name
 nonm=sum(not f.is_manifold for f in bm.edges)
 assert nonm==0,(o.name,nonm)
 assert all(math.isfinite(v) for q in bm.verts for v in q.co),(o.name,'nonfinite vertex')
 meshstat.append(dict(name=o.name, vertices=len(bm.verts),faces=len(bm.faces), boundary_edges=nonm))
 bm.free(); e.to_mesh_clear()
geo=[o.matrix_world@Vector(v) for o in oo if o.type=='MESH' for v in o.bound_box]
ranges=[(min(v[a] for v in geo),max(v[a] for v in geo)) for a in range(3)]
assert 2.4<ranges[2][1]<3.3 and 0<=ranges[2][0]<.10,ranges
report={'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'producer':bpy.app.version_string,'reopened':True,'source_images_embedded':False,'library_links':0,'cameras':sorted(o.name for o in cams),'editable_objects':len(oo),'costume_ranges_xyz':ranges,'manifold_mesh_checks':meshstat,'groom_strands':bpy.context.scene.get('render_pile_strands',0),'scope':'Stand-alone, external-photo, front-guided digital costumes only. Real camera lock, real-life scale and independent physical rear/side not verified.'}
(p.parent/(p.name.split('-Editable')[0]+'-QA.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
print('QA OK',p.name,len(oo),len(meshstat),ranges,report['groom_strands'])

