"""Run in Blender 5.2 on the Heart edition."""
import bpy as b, math,sys
from pathlib import Path
from mathutils import Vector
from math import pi,sin,cos
out=Path(__file__).resolve().parents[1]/'stage'/'Envelope'
out.mkdir(exist_ok=True)
s=b.context.scene;s.frame_set(3);O=s.objects
X,Y=17.8,13.9
sx,sy,sz=X/7.85,Y/7.85,1.5
z0=13.95
def add(name,parent,data=None):
    o=b.data.objects.new(name,data);parent.users_collection[0].objects.link(o)
    o.parent=parent
    if data is None:o.empty_display_size=.18
    return o
def tube(name,p,paths,rad,m):
    d=b.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=rad;d.bevel_resolution=2;d.use_fill_caps=True
    for line in paths:
        sp=d.splines.new('POLY');sp.points.add(len(line)-1)
        for pt,v in zip(sp.points,line):pt.co=(*v,1)
    d.materials.append(m);return add(name,p,d)
def iron(name,c):
    m=b.data.materials.new(name);m.diffuse_color=(*c,1)
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for k,v in [('Metallic',.66),('Base Color',(*c,1)),('Roughness',.32),('Emission Color',(*c,1)),('Emission Strength',.14)]:bs.inputs[k].default_value=v
    return m
black=iron('一体顶梁 · 枪灰',(.042,.035,.058))
nickel=iron('一体顶梁 · 拉丝钢',(.175,.142,.157))
# All 8 half-corners use the very same world ellipse. Keep loudspeakers and cameras independent.
roots=[]
for i in range(4):
    root=O['吊屏旋转 '+str(i+1)]
    u,v=(sx,sy) if i%2==0 else (sy,sx)
    group=add('屏体 · '+['前','右','后','左'][i],root)
    group.scale=(u,v,sz);group.location.z=z0-12-1.35*sz
    roots.append(group)
    speaker=O['音箱组 '+str(i+1)]
    px,py=(14.46,-11.88) if i%2==0 else (11.88,-14.46)
    susp=add('线阵 · 转角座',root)
    susp.location=(px-3.9,py+3.9,1.04)
    speaker.parent=susp
    tube('线阵 · 双吊点',root,[[(px+d,py,.18),(px+d,py,4.70)] for d in (-.24,.24)],.025,nickel)
    tube('线阵 · 连接梁',root,[[(px,py,4.67),(px,py-.93,4.67)]],.045,black)
    graphic=add('画面 · 等比校正',group)
    graphic.scale.x=sz/u
    for o in list(root.children):
        if o.name.startswith(('屏吊带','RP · 转角吊索')):
            b.data.objects.remove(o,do_unlink=True)
        elif o.name.startswith(('RP · 标题画面','屏内轨迹')):
            o.parent=graphic
        elif o.name.startswith('RP · '):o.parent=group
    # Preserve the original circular wheel designs on the longer sides.
    for o in list(group.children):
        if not o.name.startswith(('RP · 摩天轮光圈','RP · 轮缘灯','RP · 轮辐')):continue
        cent=sum(x[0] for x in o.bound_box)/8
        o.scale.x=sz/u;o.location.x=cent*(1-sz/u)
    # Extend the stage graphics into the new free space without stretching the wordmark.
    if i%2==0:
        ctrl=next(v for v in graphic.children if v.name.startswith('RP · 标题画面'))
        for sign in (-1,1):
            paths=[]
            for j,h in enumerate([.22,.42,.68,.87,.61,.44,.23]):
                x=sign*(2.69+j*.145)
                paths.append([(x,-7.878,1.35-h/2),(x,-7.878,1.35+h/2)])
            tube('侧栏 · 光栅',ctrl,paths,.024,O['RP · 像素心光带'].active_material)
    for a in [-1,1]:
        tube('吊屏 · 上缘接座',root,[[(a*x*u,-v*7.75,4.0),(a*x*u,-v*7.75,4.71)] for x in (1.89,3.50,4.96)],.044,nickel)
# Use the same contour for the structural carrier and the curved screen corners.
roof=O['顶架']
for o in list(roof.children):
    if o.name.startswith('环形吊架'):b.data.objects.remove(o,do_unlink=True)
def corner(angle,inset):
    i=int(angle/(pi/2))%4
    return ((1 if i in (0,3) else -1)*5.35*sx+(2.5*sx-inset)*cos(angle),
            (1 if i in (0,1) else -1)*5.35*sy+(2.5*sy-inset)*sin(angle))
def perimeter(inset,z):
    path=[]
    for i in range(4):
        for k in range(33):
            t=pi*(i+k/32)/2
            x=(1 if i in (0,3) else -1)*5.35*sx+(2.5*sx-inset)*cos(t)
            y=(1 if i in (0,1) else -1)*5.35*sy+(2.5*sy-inset)*sin(t)
            path.append((x,y,z))
    return path+path[:1]
tube('四面屏 · 顶部一体框架',roof,[perimeter(.20,0),perimeter(.46,.19)],.073,black)
def on_edge(t,inset=.20):
    x,y=cos(t),sin(t)
    lo,hi=0.,30.
    for _ in range(34):
        d=(lo+hi)*.5
        if (max(0,abs(x*d)-5.35*sx)/(2.5*sx-inset))**2+(max(0,abs(y*d)-5.35*sy)/(2.5*sy-inset))**2>1:hi=d
        else:lo=d
    return (x*lo,y*lo)
def groupby(name):return sorted([o for o in roof.children if o.name.split('.')[0]==name],key=lambda a:a.name)
for o in groupby('屋顶桁条'):
    p=o.data.splines[0].points[0]
    theta=math.atan2(p.co.y,p.co.x)
    p.co=(*on_edge(theta),0,1)
for name in ('摇头灯','灯头'):
    for o in groupby(name):
        theta=math.atan2(o.location.y,o.location.x)
        o.location.xy=on_edge(theta,.62)
        if name=='灯头':o.scale.xy=(.67,.67)
tube('顶架 · 内侧灯座',roof,[[(*on_edge(t,.2),0),(*on_edge(t,.62),-.06)] for t in [i*pi/24 for i in range(48)]],.035,black)
# Rail stays full size in plan, with only the vertical stack condensed when parked.
lift=O['轨道总升降']
lift['运动说明']='X/Y 保持原尺寸。第 61–133 帧下降展开，145–217 帧回收。Z 收纳压缩为预演。'
for fc in lift.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
    for k in fc.keyframe_points:
        val=k.co.y
        if fc.data_path=='scale':
            val=1.0 if fc.array_index!=2 else .155+.845*(val-.052)/.948
        if fc.data_path=='location' and fc.array_index==2:
            val=val*(12.45/12.29)
        k.co.y=val
    fc.update()
# Keep the internal billboard above the parked S-turn.
bill=O['旋转广告牌']
carrier=add('内牌 · 高度补偿',O['吊挂总控']);carrier.location=(0,.55,1.71)
bill.parent=carrier
# Match each existing top anchorage to the new perimeter instead of leaving it on the removed circles.
s.frame_set(27)
ties=[];drops=[]
for beam in O['固定吊梁 · 顶架'].children:
    verts=beam.data.vertices
    for j in range(0,len(verts),8):
        end=sum((v.co for v in verts[j+4:j+8]),Vector())/4
        x,y=on_edge(math.atan2(end.y,end.x))
        ties.append([(end.x,end.y,0),(x,y,0)])
tube('四面屏 · 承梁延长段',roof,ties,.052,black)
for o in lift.children_recursive:
    if o.name.startswith('垂吊索'):
        for sp in o.data.splines:
            x,y,z=o.matrix_world@sp.points[-1].co.xyz
            if abs(z-16.7)<.01:drops.append([(x,y,0),(x,y,-1)])
ropes=tube('收放 · 补偿吊索',roof,drops,.012,black)
for f in range(1,218):
    s.frame_set(f)
    ropes.scale.z=max(.002,16.70-lift.location.z-lift.scale.z*16.70+.002)
    ropes.keyframe_insert(data_path='scale',index=2,frame=f)
for k in ropes.animation_data.action.layers[0].strips[0].channelbags[0].fcurves[0].keyframe_points:k.interpolation='LINEAR'
s.frame_set(3)
note=b.data.texts['00 · 双面吊牌与轨道']
note.write('四面屏与顶架共用圆角矩形。轨道长宽始终为原尺寸，仅 Z 向收纳压缩。第 27 帧切到「俯视 · 屏轨轮廓」核对外包。\\n')
def camera(name,eye,target,lens):
    cam=O.get(name)
    if cam is None:
        cam=b.data.objects.new(name,b.data.cameras.new(name));s.collection.objects.link(cam)
    cam.location=eye;cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    return cam
target=Vector((0,0,10.35))
wide=camera('全场 · 轨道与地台',(1.5,-26,7.35),target,11.65)
diag=camera('环屏转角',(22,-21,10.3),(0,0,12.3),16)
camera('环屏正视',(0,-28,10.6),(0,-13.9,14),13)
camera('升降 · 观众席',(1.5,-26,7.35),target,11.65)
camera('收纳 · 仰看轨道',(0,-16,4.6),(0,0,13),14)
plan=camera('俯视 · 屏轨轮廓',(0,0,20.3),(0,0,0),42)
plan.data.type='ORTHO';plan.data.ortho_scale=48
for q in b.data.scenes:q.frame_set(3);q.camera=wide
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        v=area.spaces.active;v.lens=19.4
        r=v.region_3d;r.view_rotation=wide.rotation_euler.to_quaternion()
        r.view_location=target;r.view_distance=(wide.location-target).length;r.view_perspective='PERSP'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'广州跨年-四面屏包围轨道.blend'),compress=True)
if 'build' in sys.argv:sys.exit()
s.eevee.taa_render_samples=8 if 'test' in sys.argv else 30
s.render.resolution_percentage=50 if 'test' in sys.argv else 100
for f,cam,n in [(3,wide,'收纳'),(27,wide,'展开'),(27,plan,'俯视'),(3,diag,'转角'),(3,O['收纳 · 仰看轨道'],'内侧')]:
    s.frame_set(f);s.camera=cam;b.context.view_layer.update()
    s.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True,scene=s.name)
