import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
assert 'Stage_R01_audit' not in s
c=bpy.data.collections['外观 · 鸟巢钢网与入口']
ext=[next(o for o in c.objects if o.name.startswith(f'{i:02} ·')) for i in (1,2,3,10,11)]
assert [len(o.data.vertices) for o in ext]==[1632,4588,3072,4224,576]
def ease(t):
 t=min(1,max(t,0));return t*t*t*(10+t*(-15+6*t))
def shoulder(p):
 x,y,z=p
 u,w=x/150,(y+39)/168
 rho=math.hypot(u,w); a=math.atan2(w,u)
 edge=44.7+24*math.cos(a)**2
 g=ease((rho-.865)/.14)*ease((z-edge+15)/12)
 shift=ease((rho-.895)/.11)*ease((z-edge+16)/12)
 return Vector((x*(1-.014*shift),-39+(y+39)*(1-.014*shift),z-4.4*g))
venue={}
for o in ext:
 assert o.matrix_world.is_identity and o.data.users==1
 n=0;delta=0
 for v in o.data.vertices:
  q=shoulder(v.co); d=(q-v.co).length
  assert d<5.5
  if d>1e-6: v.co=q;n+=1;delta=max(d,delta)
 o.data.update();venue[o.name]={'moved':n,'max':round(delta,3)}
assert all(v['moved'] for v in venue.values())
def tris(mesh):return sum(max(0,len(p.vertices)-2) for p in mesh.polygons)
layer=bpy.context.view_layer
def visible():
 return sum(tris(o.data) for o in layer.objects if o.type=='MESH' and o.visible_get(view_layer=layer))
before=visible()
def dynamic_parent(o):
 a=o.parent
 while a:
  if a.animation_data or len(a.constraints):return True
  a=a.parent
 return False
targets=[]
for o in list(layer.objects):
 if o.type!='MESH' or not o.visible_get(view_layer=layer) or o.hide_render or dynamic_parent(o) or o.animation_data or len(o.modifiers) or o.data.shape_keys or len(o.constraints):continue
 if not any(c.name.startswith(('03 ','06 ','10 ')) for c in o.users_collection):continue
 if len(o.data.polygons)<3000 or any(x in o.name for x in ('灯','护栏','幕','步道')):continue
 targets.append(o)
# Original geometry remains intact for final render. Preview collections are independently switchable.
preview=bpy.data.collections.new('R01 · 仅视口轻量显示 / Preview Only');s.collection.children.link(preview);preview.hide_render=True
done=[]
for o in targets:
 old=tris(o.data)
 proxy=bpy.data.objects.new(o.name+' · 预览',o.data);preview.objects.link(proxy)
 proxy.parent=o.parent;proxy.matrix_parent_inverse=o.matrix_parent_inverse;proxy.matrix_world=o.matrix_world;proxy.hide_render=True
 mod=proxy.modifiers.new('静态预览面数', 'DECIMATE');mod.ratio=.36
 layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 mesh=bpy.data.meshes.new_from_object(proxy.evaluated_get(dg),depsgraph=dg)
 new=tris(mesh)
 if new>=old*.78 or new<10:
  bpy.data.objects.remove(proxy,do_unlink=True);bpy.data.meshes.remove(mesh);continue
 orig=[v.co for v in o.data.vertices];simp=[v.co for v in mesh.vertices]
 orig_bb=[a(v[j] for v in orig) for j in range(3) for a in (min,max)]
 simp_bb=[a(v[j] for v in simp) for j in range(3) for a in (min,max)]
 extent=max(o.dimensions)
 if max(abs(a-b) for a,b in zip(orig_bb,simp_bb))>max(.18,extent*.015):
  bpy.data.objects.remove(proxy,do_unlink=True);bpy.data.meshes.remove(mesh);continue
 proxy.modifiers.clear();proxy.data=mesh
 o.hide_set(True,view_layer=layer)
 proxy['full_resolution_source']=o.name
 done.append({'object':o.name,'before':old,'preview':new})
layer.update()
after=visible()
print('PROXY_CHECK',len(targets),len(done),before,after,flush=True)
assert len(done)>=6 and after<before*.92
# Solid preview only; do not change render engine, camera, samples, dimensions or light rigs.
for sc in bpy.data.screens:
 for a in sc.areas:
  if a.type=='VIEW_3D':
   sp=a.spaces.active
   if sp.shading.type not in ('SOLID','WIREFRAME'):sp.shading.type='SOLID'
audit={'venue':venue,'viewport_before_raw_mesh_triangles':before,'viewport_after_raw_mesh_triangles':after,'proxy_objects':done,'viewport_test':'Blender visible source mesh audit only; Windows interactive orbit not tested.','scope':'FOH R03b preserved; shoulder steel/membrane coordinated; responsive preview only; no full-scene integration of R43 before photo QA.'}
s['Stage_R01_audit']=json.dumps(audit,ensure_ascii=False)
doc=bpy.data.texts.new('R01 · 评审说明与视口切换')
doc.write('默认是轻量视口，不影响最终渲染。要编辑原件：在大纲隐藏 R01 仅视口轻量显示集合，再用 Alt+H 或仅恢复指定源对象的眼睛图标。Alt+H 也会显示此前隐藏的人群，可能降低交互速度。不要修改渲染图标。\n'+json.dumps(audit,ensure_ascii=False,indent=2))
out=Path(sys.argv[sys.argv.index('--')+1]);out.with_suffix('.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
print('STAGE_R01_QA',before,after,len(done),venue)
