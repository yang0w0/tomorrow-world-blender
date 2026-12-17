from pathlib import Path
import bpy as b,json
D=Path(__file__).resolve().parent.parent;P=D/'stage'
(D/'build').mkdir(exist_ok=True)
s=b.context.scene
assert b.app.background and Path(b.data.filepath).name=='广州跨年-过山车09.blend'
b.data.batch_remove(ids=list(b.data.objects)+list(b.data.collections))
b.data.orphans_purge(do_recursive=True)
manifest=json.loads((P/'装配.json').read_text('utf8'))
for name,joins,count,frame in manifest:
 with b.data.libraries.load(str((D/'coaster'/'parts' if name[:2] in ['15','16','17'] else P/'parts')/(name+'.blend')),link=False) as (src,dst):
  assert name in src.collections,name
  dst.collections=[name]
 col=dst.collections[0];s.collection.children.link(col)
 assert len(col.objects)>=count,name
 for a,parent in joins.items():
  assert a in col.objects,(a,name)
  col.objects[a].parent=b.data.objects[parent]
s.name='广州跨年 · 过山车09 独立装配'
s.camera=b.data.objects['高位看台']
from mathutils import Vector
b.context.preferences.edit.keyframe_new_interpolation_type='CONSTANT'
for i,offset in enumerate([(2,-3,4),(-3,2,3)]):
 d=b.data.lights.new('车厢切光','SPOT');d.spot_size=.91;d.spot_blend=.82;d.shadow_soft_size=.63
 d.color=(1,.79,.57) if not i else (.72,.8,1)
 o=b.data.objects.new('车厢切光 '+str(i+1),d);s.collection.objects.link(o)
 for f in range(1,56):
  s.frame_set(f);d.energy=(860 if not i else 1150) if f in (27,48) else 0;d.keyframe_insert(data_path='energy',frame=f)
  if f in (27,48):
   target=b.data.objects['车辆'].matrix_world.translation+Vector((0,0,.99))
   o.location=target+Vector(offset);o.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()
   for key in ('location','rotation_euler'):o.keyframe_insert(data_path=key,frame=f)
s.frame_set(27)
b.context.view_layer.update()
b.data.orphans_purge(do_recursive=True);assert not any(o.library for o in s.objects)
b.context.preferences.filepaths.save_version=1
s.cycles.samples=12;s.cycles.max_bounces=2;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;b.ops.wm.save_as_mainfile(filepath=str(D/'build'/'广州跨年-过山车09.blend'))
