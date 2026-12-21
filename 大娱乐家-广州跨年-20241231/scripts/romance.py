"""Blender 5.2, run with stage V09 opened. Coordinates local to each rotating screen."""
import bpy as b, math, sys
from math import sin,cos,pi
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parents[1]/'stage'/'Romance'
out.mkdir(exist_ok=True)
s=b.context.scene
s.frame_set(1)
ps=[s.objects['吊屏旋转 '+str(i)] for i in range(1,5)]
def preview(name,angle=0,frame=1):
    s.frame_set(frame)
    camera=b.data.cameras.new('局部检查')
    cam=b.data.objects.new('局部检查',camera)
    s.collection.objects.link(cam)
    s.camera=cam
    target=ps[0].matrix_world@Vector((0,-6,0))
    cam.location=target+Vector((angle,-15,-2.1-abs(angle)*.28))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    camera.lens=43 if not angle else 47
    s.render.resolution_x=1600
    s.render.resolution_y=560
    s.render.resolution_percentage=100
    s.cycles.samples=5
    s.cycles.max_bounces=2
    s.cycles.use_denoising=True
    s.render.image_settings.file_format='PNG'
    s.render.filepath=str(out/(name+'.png'))
    b.ops.render.render(write_still=True)
if 'baseline' in sys.argv:
    preview('V09')
    preview('V09斜侧',8)
    sys.exit()
def material(name,c,e=0,metal=0):
    m=b.data.materials.new('RP · '+name)
    m.diffuse_color=(*c,1)
    n=m.node_tree
    if e:
        sh=n.nodes.new('ShaderNodeEmission')
        sh.inputs[0].default_value=(*c,1)
        sh.inputs[1].default_value=e
        n.links.new(sh.outputs[0],next(v for v in n.nodes if v.type=='OUTPUT_MATERIAL').inputs[0])
    else:
        sh=next(v for v in n.nodes if v.type=='BSDF_PRINCIPLED')
        sh.inputs['Base Color'].default_value=(*c,1)
        sh.inputs['Metallic'].default_value=metal
        sh.inputs['Roughness'].default_value=.31
        sh.inputs['Emission Color'].default_value=(*c,1)
        sh.inputs['Emission Strength'].default_value=.13
    return m
iron=material('黑钛',(.028,.034,.053),0,.72)
rim=material('镍边',(.36,.34,.32),0,.8)
gold=material('古铜',(.73,.29,.075),0,.75)
lamp=material('暖白灯芯',(1,.82,.64),6)
trim=material('琥珀灯带',(1,.34,.065),1.55)
ink=material('蓝黑印字',(.009,.013,.026),1)
grid=material('压条',(.035,.038,.06),1)
milk=material('乳白漫射板',(.93,.95,1),4)
nt=milk.node_tree
def node(kind,*args):
    k=nt.nodes.new('ShaderNode'+kind)
    if args:k.operation=args[0]
    return k
tex=node('TexCoord')
dist=node('VectorMath','DISTANCE')
dist.inputs[1].default_value=(.5,0,.5)
nt.links.new(tex.outputs[0],dist.inputs[0])
r=node('ValToRGB')
r.color_ramp.elements[0].position=.31
r.color_ramp.elements[0].color=(1,.98,.95,1)
r.color_ramp.elements[1].position=.71
r.color_ramp.elements[1].color=(.145,.145,.23,1)
r.color_ramp.interpolation='EASE'
nt.links.new(dist.outputs[1],r.inputs[0])
nt.links.new(r.outputs[0],next(n for n in nt.nodes if n.type=='EMISSION').inputs[0])
def obj(name,d,m,parent=None):
    o=b.data.objects.new('RP · '+name,d)
    p.users_collection[0].objects.link(o)
    o.parent=parent or p
    if m:d.materials.append(m)
    return o
def boxes(name,items,m,bev=0,parent=None):
    vs=[];fs=[]
    for x,y,z,w,t,h in items:
        i=len(vs)
        vs.extend((x+a*w/2,y+c*t/2,z+k*h/2) for k in (-1,1) for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)])
        fs.extend(tuple(i+a for a in f) for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    d=b.data.meshes.new(name);d.from_pydata(vs,[],fs);d.update()
    o=obj(name,d,m,parent)
    if bev:
        mod=o.modifiers.new('圆角','BEVEL');mod.width=bev;mod.segments=3
    return o
def tubes(name,paths,rad,m,parent=None):
    d=b.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=rad;d.bevel_resolution=2;d.use_fill_caps=True
    for path in paths:
        sp=d.splines.new('POLY');sp.points.add(len(path)-1)
        for a,v in zip(sp.points,path):a.co=(*v,1)
    return obj(name,d,m,parent)
for p in ps:
    for o in list(p.children):
        if o.name.startswith(('音箱组','屏内轨迹','屏吊带')):continue
        if o.name.startswith('屏内标题'):
            parent=obj('标题画面开关',None,None)
            parent.empty_display_size=.14
            parent.animation_data_create().action=o.animation_data.action
            parent.animation_data.action_slot=o.animation_data.action_slot
        b.data.objects.remove(o,do_unlink=True)
    if p==ps[0]:master=parent
    else:
        parent['id']=p.name
p=ps[0]
W=7.27; H=2.26
boxes('箱体',[(0,-6,0,7.62,.34,2.68)],iron,.038)
boxes('转播底板',[(0,-6.18,0,W,.038,H)],grid)
boxes('灯箱面板',[(0,-6.205,0,W,.008,H)],milk,0,master)
boxes('七行分格',[(0,-6.211,H*(.5-j/7),W,.002,.011) for j in range(1,7)]+[(j*W/5.5,-6.211,0,.011,.002,H) for j in range(-2,3)],grid,0,master)
for side in (-1,1):
    boxes('边框',[(0,-6.182,side*1.235,7.85,.105,.205),(3.78*side,-6.182,0,.29,.105,2.28)],iron,.012)
    boxes('吊带接头',[(side*3,-6,1.46,.18,.19,.31)],iron,.02)
    boxes('翼梁',[(side*4.33,-5.93,1.05,1.04,.16,.55)],iron,.025)
    tubes('三角撑',[[ (side*x,y,z) for x,z in [(3.88,-1.16),(5.59,.73),(3.88,.73),(3.88,-1.16)]] for y in (-6.08,-5.93)],.068,iron)

if 'block' in sys.argv:
    b.ops.wm.save_as_mainfile(filepath=str(out/'block.blend'),compress=True)
    preview('block')
    sys.exit()

# Letter outlines in local artwork units. Cubic segments retain the long swashes.
def path(start,*segments):
    pts=[start]
    for e in segments:
        if len(e)==2:pts.append(e);continue
        a,b0=pts[-1]
        for j in range(1,25):
            t=j/24;u=1-t
            pts.append(tuple(v*u**3+3*e[k]*u*u*t+3*e[k+2]*u*t*t+e[k+4]*t**3 for k,v in enumerate((a,b0))))
    return pts
def oval(x,y,w,h):
    return [(x+w*cos(i*pi/48),y+h*sin(i*pi/48)) for i in range(96)]
def letter(name,*loops):
    d=b.data.curves.new(name,'CURVE');d.dimensions='2D';d.fill_mode='BOTH'
    for loop in loops:
        sp=d.splines.new('POLY');sp.points.add(len(loop)-1);sp.use_cyclic_u=True
        for a,(x,z) in zip(sp.points,loop):a.co=((x-485)*W/1529,(232-z)*H/462,0,1)
    o=obj(name,d,ink,master);o.rotation_euler.x=pi/2;o.location.y=-6.22
def stem(x,y,h,w=21):
    return path((x-10,y),(x+w+10,y),(x+w+10,y+3),(x+w,y+4,x+w,y+7,x+w,y+13),(x+w,y+h-12),(x+w,y+h-5,x+w+3,y+h-4,x+w+10,y+h-3),(x+w+10,y+h),(x-10,y+h),(x-10,y+h-3),(x,y+h-4,x,y+h-7,x,y+h-13),(x,y+13),(x,y+5,x-2,y+4,x-10,y+3))
letter('01 R',path((38,31),(124,31),(207,31,220,155,138,179),(204,199,192,290,269,295),(301,296,323,282,340,257),(344,257),(324,291,292,302,244,298),(149,291,158,207,106,181),(83,181),(83,243),(83,256,88,257,99,258),(99,262),(39,262),(39,259),(50,258,53,255,53,243),(53,48),(53,38,49,36,38,35)),
path((83,36),(83,176),(109,176),(172,174,179,36,115,36)))
letter('02 O',oval(270,145,62,64),oval(270,145,39,60))
letter('03 M',path((348,84),(382,84),(412,165),(439,84),(473,84),(473,87),(463,88,462,91,462,98),(462,187),(462,195,465,197,473,198),(473,201),(430,201),(430,198),(439,197,440,193,440,186),(440,97),(404,201),(396,201),(361,99),(361,188),(361,196,364,197,371,198),(371,201),(348,201),(348,198),(355,197,357,195,357,187),(357,96),(357,89,353,87,348,87)))
def A(x,y,n):
    def convert(coords):return [(x+a*n,y+v*n) for a,v in coords]
    return convert([(0,116),(9,112),(53,0),(56,0),(101,111),(111,116),(111,119),(64,119),(64,116),(73,113),(59,76),(28,76),(14,112),(24,116),(24,119),(0,119)]),convert([(30,72),(44,35),(58,72)])
letter('04 A',*A(480,84,1))
letter('05 N',[(597,85),(621,85),(678,162),(678,91),(669,87),(669,85),(692,85),(692,88),(683,92),(683,204),(678,204),(610,110),(610,194),(620,199),(620,202),(596,202),(596,199),(606,194),(606,96)])
letter('06 C',path((802,88),(802,107),(798,107),(783,69,728,77,728,146),(728,211,782,219,798,184),(802,184),(802,201),(687,242,663,48,802,88)))
letter('07 E',path((817,86),(900,86),(900,111),(897,111),(895,88,888,90,849,90),(849,151),(869,151),(882,151,884,147,885,140),(889,140),(889,167),(885,167),(883,157,881,155,868,155),(849,155),(849,200),(880,200),(894,200,896,192,899,180),(902,180),(902,204),(817,204),(817,201),(826,200,827,198,827,188),(827,100),(827,92,826,90,817,89)))
letter('08 P',path((349,224),(407,224),(483,224,484,341,406,341),(382,341),(382,384),(382,395,387,396,395,397),(395,401),(349,401),(349,397),(358,396,360,393,360,384),(360,238),(360,231,356,229,349,228)),path((382,229),(382,337),(403,337),(451,337,454,229,403,229)))
letter('09 A',*A(459,226,1.044))
letter('10 R',path((580,225),(637,225),(691,225,705,282,658,300),(687,347),(699,350),(699,353),(666,353),(635,304),(614,304),(614,345),(624,349),(624,352),(580,352),(580,349),(590,345),(590,233),(580,228)),path((614,229),(614,300),(630,300),(670,300,668,229,630,229)))
letter('11 K',path((710,226),(754,226),(754,229),(744,233),(744,303),(800,232),(794,229),(794,226),(820,226),(820,229),(807,233),(773,278),(825,280,811,433,882,432),(905,432,922,418,934,399),(939,399),(918,440,866,443,832,424),(785,399,788,287,768,284),(744,313),(744,345),(754,349),(754,352),(710,352),(710,349),(720,345),(720,233),(710,229)))
accents=[path((92,37),(92,171)),path((92,185),(92,247),(92,255,96,260,106,262)),path((139,33),(211,45,231,154,154,179),(211,198,208,282,264,291)),path((290,85),(360,99,359,191,287,205)),path((390,84),(414,149)),path((410,201),(433,137)),path((470,94),(470,194),(477,200)),path((543,85),(587,195),(594,199)),path((626,85),(678,151)),path((691,95),(691,202)),path((754,94),(728,124,736,190,761,201)),path((857,90),(857,149)),path((857,158),(857,199)),path((908,86),(908,111)),path((908,182),(908,204)),path((391,230),(391,334)),path((391,345),(391,390),(401,400)),path((416,225),(495,238,485,335,420,341)),path((523,225),(570,345),(579,349)),path((622,232),(622,296)),path((646,226),(703,232,710,285,668,301),(697,345),(706,350)),path((752,235),(752,285)),path((782,274),(838,293,817,419,880,428))]
tubes('雕版细线',[ [((x-485)*W/1529,-6.223,(232-z)*H/462) for x,z in line] for line in accents],.005,ink,master)
# Matched quarter corners, split at 45 degrees between adjacent screens.
bulbs=[];goldwork=[];pipes=[];edges=[];filaments=[]
for side in (-1,1):
    def at(x,z,y=-6.24):return (side*x,y,z)
    for sign in (-1,1):
        edges.append([at(0,sign*1.143),at(3.65,sign*1.143)])
        for x in [.12,.35,.58,3.03,3.27,3.51,3.74]:
            bulbs.append(at(x,sign*1.235))
        for z in (1.209,1.261):
            goldwork.append([at(.78,z*sign),at(2.82,z*sign)])
    for x in (3.658,3.895):
        edges.append([at(x,-1.31),at(x,1.31)])
    for i in range(9):
        bulbs.append(at(3.78,(i-4)*.255))
    for i in range(1,10):
        bulbs.append(at(3.88+i*.171,-1.16+i*.189,-6.153))
    for i in range(7):
        bulbs.append(at(4.05+i*.238,.73,-6.153))
    for i in range(4):
        x=4.05+i*.341
        z=-1.16+(x-3.88)*1.10526
        pipes.extend([[at(x,z,-6),at(x,.73,-6)],[at(x,z,-6),at(3.88,z,-6)]])
    def bend(t,z,r=1.2):
        if t<0:return at(4.8+t,z,-4.8-r)
        return at(4.8+r*sin(t),z,-4.8-r*cos(t))
    def rail(z,r):return [bend(t,z,r) for t in [-.91]+[j*pi/96 for j in range(25)]]
    for z in (.81,1.165,1.24,1.325):
        pipes.append(rail(z,1.2))
        edges.append(rail(z,1.274))
    for z in (.85,1.29):
        filaments.append(rail(z,1.276))
    def arch(u,z,r=1.25):return bend(min(u,0)+max(u,0)/1.2,z,r)
    pitch=(.9+1.2*pi/4)/9
    for j in range(9):
        x=-.90+j*pitch
        for dz in (0,.065):
            goldwork.append([arch(x+pitch*t/20,.85+dz+.18*sin(pi*t/20)) for t in range(21)])
        goldwork.append([arch(x,.86),arch(x+pitch*.5,1.13),arch(x+pitch,.86)])
        bulbs.append(arch(x+pitch*.5,1.24,1.244))
        if j%2==0:pipes.append([arch(x,.81,1.2),arch(x,1.32,1.2)])
    pipes.append([at(5.59,.73,-6),at(5.59,.81,-5.70)])
tubes('翼架桁条',pipes,.043,iron)
tubes('侧翼拱花与铜线',goldwork,.012,gold)
tubes('镍边压条',edges,.012,rim)
tubes('暖色轮廓光',filaments,.009,trim)
for title,radius,y0,y1,m in [('灯座',.067,.024,-.012,iron),('灯圈',.053,-.012,-.024,gold),('灯珠',.039,-.024,-.053,lamp)]:
    tubes(title,[[(x,y+y0,z),(x,y+y1,z)] for x,y,z in bulbs],radius,m)
# Copy only the new objects, sharing the actual artwork and geometry.
for dest in ps[1:]:
    ctrl=next(o for o in dest.children if o.name.startswith('RP · 标题画面'))
    for src in list(p.children_recursive):
        if src.name.startswith('RP · ') and src!=master:
            dup=src.copy()
            dest.users_collection[0].objects.link(dup)
            dup.parent=ctrl if src.parent==master else dest
s.frame_set(1)
for f in range(1,56):
    s.frame_set(f)
    for root in ps:
        ctrl=next(o for o in root.children if o.name.startswith('RP · 标题画面'))
        track=next(o for o in root.children if o.name.startswith('屏内轨迹'))
        assert (ctrl.scale.x>.5)!=(track.scale.x>.5),(f,ctrl.name,ctrl.scale.x)
s.frame_set(1)
camera=b.data.cameras.new('Romance 近景')
cam=b.data.objects.new('Romance 近景',camera)
s.collection.objects.link(cam)
cam.parent=p
cam.location=(0,-21,-2.1)
cam.rotation_euler=(Vector((0,-6,0))-cam.location).to_track_quat('-Z','Y').to_euler()
camera.lens=43
s.camera=cam
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'广州跨年-Romance精修.blend'),compress=True)
preview('正面')
preview('斜侧',8)
preview('轨迹',0,27)
