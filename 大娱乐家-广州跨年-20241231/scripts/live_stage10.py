import bpy as b, math,sys
from pathlib import Path
from mathutils import Vector
s=b.context.scene;O=s.objects
out=Path(__file__).resolve().parents[1]/'stage'
(out/'Lighting').mkdir(exist_ok=True)
s.frame_set(27)
rig=b.data.collections.new('主舞台 · 屏顶灯列与轨道染色')
for sc in b.data.scenes:sc.collection.children.link(rig)
def obj(name,data):
 o=b.data.objects.new(name,data);rig.objects.link(o);return o
deck=obj('地台 · 宽深校正',None);deck.parent=O['全台基准'];deck.scale=(35.6/24,27.8/15,1);deck.location.z=-.32
for o in list(O['全台基准'].children):
 if o.name.startswith(('台口','底盘','升降','阶梯')):o.parent=deck
for n in ['心形灯带','转杯','扭蛋机','跷跷板','装饰排灯']:
 O[n].delta_location.z-=.32
for o in O:
 if o.name.startswith('扇形光束'):o.hide_render=True;o.hide_viewport=True
 if o.type=='LIGHT' and o.name.startswith(('反射条光','心台切光','轨面洗光')):
  o.data.color=(1,.045,.028);o.data.energy*=.32
 if o.type=='LIGHT' and o.name.startswith('灯区'):
  for f in [23,24,25,26,27,28,47,48,49]:
   s.frame_set(f);o.data.color=(1,.025,.014) if f not in (26,28) else (1,.018,.16)
   o.data.keyframe_insert('color',frame=f)
s.frame_set(27)
def mat(name,c,e):
 m=b.data.materials.new(name);p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=e
 return m
red=mat('地台 · 暗红描边',(1,.016,.022),1.65)
for f in range(1,56):
 color=(1,.012,.015,1) if f in [24,25,27,47,48,49] else (1,.08,.23,1)
 p=next(x for x in red.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
 p.inputs['Emission Color'].default_value=color;p.inputs['Emission Color'].keyframe_insert('default_value',frame=f)
for o in O:
 if o.name.startswith(('台块轮廓','舞台 · 节拍灯','舞台 · 金属嵌条','灯列 · 透镜')):o.data.materials[0]=red
for m in b.data.materials:
 if not m.name.startswith(('心场 · 心台','心场 · 冰粉','心场 · 桃白','心场 · 覆盆','心场 · 细嵌','心场 · 地屏')):continue
 p=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
 if not p:continue
 e=p.inputs['Emission Strength'];power=e.default_value
 for f in [22,23,24,25,26,27,28,29,46,47,48,49,50]:
  e.default_value=power*(.065 if f in (24,25,27,47,48,49) else .43 if f in (23,26,28) else 1)
  e.keyframe_insert('default_value',frame=f)
warm=mat('屏顶 · 暖白光源',(1,.72,.56),10)
case=mat('屏顶 · 黑色灯座',(.015,.012,.018),0)
def cylinder(n,r,z,h,m):
 v=[(r*math.cos(i*math.pi/12),r*math.sin(i*math.pi/12),a) for a in (z,z+h) for i in range(24)]
 faces=[(i,(i+1)%24,(i+1)%24+24,i+24) for i in range(24)]+[tuple(range(24,48))]
 d=b.data.meshes.new(n);d.from_pydata(v,[],faces);d.materials.append(m);return d
body=cylinder('灯座',.137,-.19,.23,case);lens=cylinder('镜头',.092,.04,.04,warm)
for sign in [-1,1]:
 for side in [0,1]:
  for i in range(-10,11):
   v=Vector((sign*17.64,i*.9,16.12) if side else (i*1.16,sign*13.82,16.12))
   a=Vector((sign,0,.06) if side else (0,sign,.06))
   for d in (body,lens):
    o=obj('屏顶 · '+d.name,d);o.location=v;o.rotation_euler=a.to_track_quat('Z','Y').to_euler()
 for x in [-1,1]:
  for k in [0,1]:
   d=b.data.lights.new('斜切光','AREA');d.shape='RECTANGLE';d.size=4;d.size_y=.6;d.use_shadow=False
   d.energy=890 if k else 330;d.color=(1,.015,.008) if k else (1,.72,.52)
   d.use_custom_distance=True;d.cutoff_distance=14
   o=obj('轨道 · 红色侧光' if k else '台面 · 暖白切光',d)
   o.location=(x*(15 if k else 9),sign*9,7 if k else 10)
   o.rotation_euler=(Vector((x*(9 if k else 4),sign*5,2 if k else 0))-o.location).to_track_quat('-Z','Y').to_euler()
for o in O:
 if o.name.startswith(('顶棚','场地','看台层')):
  o.data.materials[0]=mat('暗场 · 消光',(.004,.002,.004),.02)
 if o.name.startswith(('看台层','包厢挡板','层间灯带','观众灯海','顶棚','场地','封闭上层看台')):
  o.scale.x*=1.38;o.scale.y*=1.40
 if o.name.startswith('观众灯海'):
  i=int(o.name[-1]);m=o.active_material.copy();o.data.materials[0]=m
  p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  c=[(1,.045,.06),(1,.15,.22),(1,.7,.56),(1,.04,.18),(1,.4,.33)][i-1]
  for key in ['Emission Color','Base Color']:
   u=p.inputs[key];u.default_value=(*c,1)
  p.inputs['Emission Strength'].default_value=.36 if i!=3 else .58
cam=obj('舞台 · 全景看台',b.data.cameras.new('看台全景'))
cam.location=(1,-44,14);target=Vector((0,0,8));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=25.8
for sc in b.data.scenes:sc.frame_set(27);sc.camera=cam;sc['主舞台版本']='V10 · 台面与灯光修订'
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;sp.camera=cam;sp.lens=45;r=sp.region_3d;r.view_rotation=cam.rotation_euler.to_quaternion();r.view_distance=(target-cam.location).length;r.view_location=target
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'Lighting'/'台面与灯光.blend'),compress=True)
s.eevee.taa_render_samples=28
if 'test' in sys.argv:s.render.resolution_percentage=42;s.eevee.taa_render_samples=6
for f,n in [(27,'红轨'),(3,'吊牌'),(48,'对侧')]:
 s.frame_set(f);s.render.filepath=str(out/'Lighting'/(n+'.png'));b.ops.render.render(write_still=True)
