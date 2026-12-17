import bpy as b,sys
from pathlib import Path
from mathutils import Vector
D=Path(__file__).parent;sys.path.insert(0,str(D))
import coaster08 as C
P=D.parent/'coaster'/'parts'
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;C.s=s
s.name='ROMANCE PARK · 轨道巡检'
for name in ['15-环场轨道','16-空中 S 轨','17-车辆']:
 with b.data.libraries.load(str(P/(name+'.blend')),link=False) as (src,dst):dst.collections=[name]
 s.collection.children.link(dst.collections[0])
b.data.orphans_purge(do_recursive=True)
def at(n):return b.data.objects[n]
for n in ['车辆','环场轨道','空中 S 轨']:
 a=at(n);a.animation_data_clear();a.scale=(1,1,1)
p=at('车辆')
wheels=[(i,k,at('轮架'+str(i)+str(k))) for i in [-1,1] for k in [-1,1]]
for i,k,a in wheels:a.animation_data_clear()
b.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
s.frame_start=1;s.frame_end=480;s.render.fps=24
previous={};angles={k.name:0 for _,_,k in wheels}
for f in range(1,482):
 C.keycar(p,wheels,f,-3.2+C.T.L*(f-1)/480)
 for _,_,k in wheels:
  point=p.location+p.rotation_quaternion@k.location
  if f>1:angles[k.name]+=(point-previous[k.name]).length/.128
  previous[k.name]=point
  hub=next(a for a in k.children if a.name.startswith('旋转辐板'))
  C.setkey(hub,'rotation_euler',f,(0,angles[k.name],0))
s.frame_set(1)
col=b.data.collections.new('摄影棚 · 检查灯与相机');s.collection.children.link(col);C.col=col;C.mats={}
s.world=b.data.worlds.new('棚景');s.world.use_nodes=True;next(v for v in s.world.node_tree.nodes if v.type=='BACKGROUND').inputs[0].default_value=(.018,.012,.028,1)
def setup(n,loc,target,lens=None,power=None,color=None,size=3):
 if lens:
  d=b.data.cameras.new(n);d.lens=lens;d.clip_start=.015;d.clip_end=300
 else:
  d=b.data.lights.new(n,'AREA');d.energy=power;d.color=color;d.size=size
 o=C.add(n,d,None,loc);o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
 return o
def follow(n,offset,t,lens):
 o=setup(n,offset,t,lens);o.parent=p;return o
s.camera=follow('01 · 车厢斜前',(4.9,-6.4,3.55),(0,0,.79),55)
follow('02 · 低位看轮组',(-2.2,-5.4,-.38),(0,0,.82),44)
follow('03 · 端面',(5.2,-.04,1.44),(0,0,.82),51)
follow('04 · 座舱',(-3.2,-4.3,5.1),(0,0,.88),49)
follow('05 · 轮架特写',(1.88,-2.53,.65),(.79,-.56,.24),68)
follow('06 · 侧视',(0,-6.6,1.18),(0,0,.85),56)
setup('10 · 正面轮廓',(0,-26.4,-.86),(0,0,7.456),365*36/690)
setup('11 · 顶部回弯',(0,0,-1.28),(0,0,6),5.6)
setup('07 · 轨道鸟瞰',(16,-35,21),(0,0,6.2),28)
follow('09 · 轨底斜视',(3.4,-2.3,-1.15),(.45,0,-.12),43)
setup('08 · 内场仰视',(-1.9,-14.7,1.35),(0,0,5.45),19)
for i,(l,c,en,w) in enumerate([((-4,-5,6),(1,.82,.67),295,4),((3,2,5),(1,.77,.46),580,3),((.3,-4,1.4),(.72,.85,1),92,3),((-3,1,1.4),(.59,.74,1),153,2),((0,0,-2.6),(1,.53,.32),65,2)]):
 a=setup('随动柔光 '+str(i),l,(0,0,.64),power=en,color=c,size=w);a.parent=p
for i in [-1,1]:setup('场灯',(11*i,0,17),(0,0,2),power=2800,color=(.86,.88,1),size=11)
C.tube('顶架对接环',None,[[(r*C.cos(i*C.pi/96),r*C.sin(i*C.pi/96),16.7) for i in range(193)] for r in (10,10.45,14,14.5)],.09,C.iron,.045)
C.box('地面',None,(0,0,-1.67),(160,160,.2),(.016,.012,.026),0)
s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=True;s.cycles.max_bounces=4
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.overlay.show_overlays=False;v.shading.color_type='MATERIAL';v.shading.show_cavity=True
  v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=14
s.camera=at('10 · 正面轮廓');s.frame_set(1);s.render.image_settings.file_format='PNG'
b.data.texts.new('使用说明').write('空格预览环场轨运行。第 1 至 480 帧为巡检循环，非真实速度。摄影棚集合中 01–06 为随车相机，07–08 为固定相机，09 随车检查轨底，10 正面，11 顶部回弯。选中相机 Ctrl+小键盘0 切换，F12 渲染。轨道与车辆为视觉模型，空中装置独立悬挂。')
import panels09
s.camera=panels09.camera(s)
(D.parent/'build').mkdir(exist_ok=True)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D.parent/'build'/'罗曼过山车09.blend'),compress=True)
