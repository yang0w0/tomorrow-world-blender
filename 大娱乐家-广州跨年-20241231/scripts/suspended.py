"""Run with stage/Romance-ring/广州跨年-像素心与环屏.blend, Blender 5.2."""
import bpy as b, math, sys
from mathutils import Vector
from pathlib import Path
s=b.context.scene;s.frame_set(3)
out=Path(__file__).resolve().parents[1]/'stage'/'Suspended'
out.mkdir(exist_ok=True)
O=s.objects
heart=O['心形立牌'];lift=O['轨道总升降']
def link(name,data,parent):
    o=b.data.objects.new(name,data);parent.users_collection[0].objects.link(o);o.parent=parent
    if not data:o.empty_display_size=.19
    return o
def mat(name,c,metal):
    m=b.data.materials.new(name);m.diffuse_color=(*c,1)
    sh=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    sh.inputs['Base Color'].default_value=(*c,1);sh.inputs['Metallic'].default_value=metal
    sh.inputs['Roughness'].default_value=.32
    return m
shell=mat('吊屏 · 炭黑背板',(.006,.004,.009),.18)
steel=mat('吊屏 · 镍钢',(.24,.19,.155),.8)
def box(name,parent,loc,dims,m,bev=.008):
    d=b.data.meshes.new(name)
    v=[(x*dims[0]/2,y*dims[1]/2,z*dims[2]/2) for z in (-1,1) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    d.from_pydata(v,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    d.update();d.materials.append(m);o=link(name,d,parent);o.location=loc
    if bev:
        mod=o.modifiers.new('倒角','BEVEL');mod.width=bev;mod.segments=3
    return o
def rope(name,parent,a,c,r):
    d=b.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=3;d.use_fill_caps=True
    sp=d.splines.new('POLY');sp.points.add(1);sp.points[0].co=(*a,1);sp.points[1].co=(*c,1)
    d.materials.append(steel);return link(name,d,parent)
def key(o,f,attr,value):
    setattr(o,attr,value);o.keyframe_insert(data_path=attr,frame=f)
def linear(o):
    for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
# A half-turn, never a negative scale. The two visible faces use linked data.
for n in ('心标底脚','心标支座','RP · 背面横梁','RP · 字托背部连接'):
    b.data.objects.remove(O[n],do_unlink=True)
src=list(heart.children)
heart.animation_data_clear()
heart.name='双面像素心 · 悬挂总控'
heart.location=(0,0,7.35)
heart['说明']='两面共享字形与灯点。位置控制吊牌中心。第 3、55 帧出现。'
for f in [1,2,3,4,54,55,56]:
    key(heart,f,'scale',(1,)*3 if f in (3,55) else (0,)*3)
fa=link('正面装饰组',None,heart);fb=link('背面装饰组',None,heart)
fa.location.y=-.24;fb.location.y=.24;fb.rotation_euler.z=math.pi
for o in src:
    o.parent=fa
    dup=o.copy();dup.name='背 · '+o.name
    fb.users_collection[0].objects.link(dup);dup.parent=fb
# Stepped symmetric centre baffle hides the reverse lettering from either audience.
half=[(0,1.835),(.46,1.835),(.46,1.63),(.67,1.63),(.67,1.445),(1.16,1.445),(1.16,1.63),(1.36,1.63),(1.36,1.835),(2.095,1.835),(2.095,1.63),(2.295,1.63),(2.295,1.43),(2.50,1.43),(2.50,1.23),(2.715,1.23),(2.715,-.16),(2.51,-.16),(2.51,-.37),(2.30,-.37),(2.30,-.76),(2.72,-.76),(2.72,-1.255),(1.47,-1.255),(1.47,-1.34),(1.27,-1.34),(1.27,-1.55),(1.07,-1.55),(1.07,-1.75),(.55,-1.75),(.55,-1.55),(.35,-1.55),(.35,-1.35),(0,-1.35)]
edge=half+[(-x,z) for x,z in reversed(half[1:-1])]
d=b.data.curves.new('遮光夹层','CURVE');d.dimensions='2D';d.fill_mode='BOTH';d.extrude=.047;d.bevel_depth=.003
sp=d.splines.new('POLY');sp.use_cyclic_u=True;sp.points.add(len(edge)-1)
for pt,(x,z) in zip(sp.points,edge):pt.co=(x,z,0,1)
d.materials.append(shell)
link('双面吊牌 · 遮光夹层',d,heart).rotation_euler.x=math.pi/2
for root in (fa,fb):
    for x,z in [(-1.62,.34),(.19,.43),(1.34,.22),(1.41,-.53),(2.13,.45),(.54,-.6)]:
        box('字托隔柱',root,(x,.038,z),(.094,.35,.074),shell)
for i in (-1,1):
    x=i*1.58
    box('吊耳 · 压板',heart,(x,0,1.80),(.19,.14,.16),steel)
    rope('双面吊牌 · 拉索',heart,(x,0,1.85),(x,0,4.80),.014)
    for z in (1.94,4.69):rope('拉索 · 压套',heart,(x,0,z-.058),(x,0,z+.058),.032)
    box('双面吊牌 · 上夹座',heart,(x,0,4.73),(.24,.25,.10),steel)
# Folded presentation envelope, nonzero geometry. Return exactly to reference transforms.
lift.animation_data_clear()
lift['运动说明']='61 至 133 展开，145 至 217 回收。收纳比例为预演，展开后等于 V09。'
store=link('环屏内仓 · 总控',None,O['吊挂总控'])
for i in (-1,1):
    box('内仓 · 侧板',store,(i*5.24,0,.71),(.09,6.16,1.15),shell)
    box('内仓 · 挡边',store,(0,i*3.06,.71),(10.4,.08,1.15),shell)
box('内仓 · 顶板',store,(0,0,1.315),(10.56,6.22,.06),shell)
doors=[box('内仓 · 卷帘',store,(0,0,.10),(10.56,3.11,.08),shell) for _ in range(2)]
# Top anchorage stays at the existing truss, separate from the mobile rail.
fixed=link('固定吊梁 · 顶架',None,O['顶架'])
fixed.matrix_parent_inverse=O['顶架'].matrix_world.inverted()
for o in list(lift.children_recursive):
    if o.name.startswith(('外围吊梁','吊点横梁')):
        o.parent=fixed
walls=[o for o in store.children if o not in doors]
bill=O['旋转广告牌']
key(bill,56,'scale',(0,0,0))
# Door, drop, lateral deployment, vertical extension.
def pose(f,t):
    clamp=lambda x:max(0,min(1,x))
    gate=clamp(t*6)
    for o in walls:
        if '顶板' in o.name:
            key(o,f,'scale',(1,1-.999*gate,1))
            key(o,f,'location',(0,3.06*gate,1.315))
        else:
            key(o,f,'scale',(1,1,1-.999*gate))
            key(o,f,'location',(o.location.x,o.location.y,.71+.60*gate))
    drop=clamp((t-1/6)*3)
    spread=clamp((t-.5)*5)
    full=clamp((t-.7)/.3)
    key(lift,f,'location',(0,0,12.29-5.44*drop-6.85*full))
    key(lift,f,'scale',(.32+.68*spread,.235+.765*spread,.052+.948*full))
    for i,o in zip((-1,1),doors):
        key(o,f,'scale',(1,1-.999*gate,1))
        key(o,f,'location',(0,i*1.555*(1+.999*gate),.10))
for f in range(1,56):
    pose(f,float(23<=f<=28 or 47<=f<=49))
for j in range(73):
    t=.5-.5*math.cos(j*math.pi/72)
    pose(61+j,t);pose(217-j,t)
for o in [lift]+doors+walls:linear(o)
for f,n in [(61,'① 屏内收纳'),(92,'② 离仓'),(133,'③ 还原原台标高'),(145,'④ 开始回收'),(217,'⑤ 合仓')]:
    s.timeline_markers.new(n,frame=f)

def view(name,eye,target,lens,cam=None):
    if cam is None:
        cam=b.data.objects.new(name,b.data.cameras.new(name));s.collection.objects.link(cam)
    cam.name=name;cam.location=eye;cam.data.lens=lens;cam.data.dof.use_dof=False
    cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    return cam
front=view('吊牌 · 正面',(0,-10.25,7.35),(0,0,7.35),52,O['03 · 像素心正面'])
rear=view('吊牌 · 背面',(0,10.25,7.35),(0,0,7.35),52)
side=view('吊牌 · 斜侧',(6,-10,8.2),(0,0,7.35),52,O['03 · 像素心侧面'])
wide=view('升降 · 观众席',(3,-24,6),(0,0,7.8),18)
inside=view('内仓 · 检查',(0,-2.96,12.85),(0,1,12.64),12)
s.frame_set(3);s.camera=wide
s.name='02 · Cycles 原画出图'
s.render.preview_pixel_size='1';s.render.use_persistent_data=True
s.cycles.device='GPU'
s.render.use_motion_blur=False;s.eevee.use_taa_reprojection=False
s.render.use_simplify=False
# A linked scene has its own render engine and frame range, with the same object datablocks.
b.ops.scene.new(type='LINK_COPY')
fast=b.context.scene;fast.name='01 · 实时看台与升降'

try:fast.render.engine='BLENDER_EEVEE'
except TypeError:fast.render.engine='BLENDER_EEVEE_NEXT'
fast.eevee.use_taa_reprojection=False;fast.eevee.taa_samples=32
fast.render.use_motion_blur=False;fast.render.preview_pixel_size='1'
fast.frame_end=217;fast.camera=wide;fast.frame_set(3)
for area in b.context.screen.areas:
    if area.type!='VIEW_3D':continue
    sp=area.spaces.active;sp.overlay.show_overlays=False
    sp.shading.type='MATERIAL';sp.shading.use_scene_world=True;sp.shading.use_scene_lights=True
    sp.shading.use_scene_world_render=True;sp.shading.use_scene_lights_render=True
    sp.shading.use_dof=False
    rv=sp.region_3d;rv.view_perspective='PERSP'
    rv.view_rotation=wide.rotation_euler.to_quaternion()
    rv.view_distance=(wide.location-Vector((0,0,7.8))).length
    rv.view_location=(0,0,7.8);sp.lens=21
    sp.clip_start=.03;sp.clip_end=250
b.data.texts.new('00 · 双面吊牌与轨道').write('第 3、55 帧双面吊牌。实时场景 61–217 帧收放演示。第 133 帧原台高度。\n原逐曲第 23–28、47–49 帧展开。轨道收纳为缩放预演。\n01 为实时 EEVEE，02 为 Cycles 原画，模型共享。\n')
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'广州跨年-双面吊牌与轨道升降.blend'),compress=True)
print('SAVED',fast.render.engine,len(fast.objects),s.render.engine,len(s.objects))
