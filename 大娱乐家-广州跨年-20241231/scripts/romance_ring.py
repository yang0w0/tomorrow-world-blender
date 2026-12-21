"""Blender 5.2, run with stage/Romance/广州跨年-Romance精修.blend opened. Coordinates local to each rotating screen."""
import bpy as b, math, sys
from math import sin,cos,pi
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parents[1]/'stage'/'Romance-ring'
out.mkdir(exist_ok=True)
s=b.context.scene
s.frame_set(1)
ps=[s.objects['吊屏旋转 '+str(i)] for i in range(1,5)]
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

import numpy as np
red=material('红漆',(.67,.025,.012),.85)
wine=material('暗红侧壁',(.21,.005,.012),.48)
black=material('绒黑',(.017,.004,.013),.7)
orange=material('透光橙',(1,.07,.008),1.8)
amber=material('琥珀柔光',(1,.24,.028),3)
hot=material('暖白灯丝',(1,.58,.19),16)
violet=material('紫边',(.17,.083,.42),1.1)
brass=material('暗金字底',(.087,.037,.009),.5)
pink=material('霓虹粉',(1,.013,.2),1.9)
white=material('乳白光',(1,.73,.61),3.5)
cyan=material('湖蓝光',(.005,.68,1),2)
dark=material('暗紫屏底',(.023,.001,.029),.6)
letters=[o.data.copy() for o in sorted(s.objects['RP · 标题画面开关'].children,key=lambda a:a.name) if o.type=='CURVE' and o.data.dimensions=='2D']
assert len(letters)==11
def slab(name,loops,y,thick,m,parent=None,bevel=.001):
    d=b.data.curves.new(name,'CURVE');d.dimensions='2D';d.fill_mode='BOTH'
    d.extrude=thick/2;d.bevel_depth=bevel;d.bevel_resolution=2
    for line in loops:
        sp=d.splines.new('POLY');sp.use_cyclic_u=True;sp.points.add(len(line)-1)
        for a,(x,z) in zip(sp.points,line):a.co=(x,z,0,1)
    o=obj(name,d,m,parent);o.rotation_euler.x=pi/2;o.location.y=y+thick/2
    return o
def outline(name,loop,y,r,m,parent=None):
    return tubes(name,[[(x,y,z) for x,z in loop+[loop[0]]]],r,m,parent)
def pixel_edge(rows):
    edges={}
    for j,ranges in enumerate(rows):
        for a,c in ranges:
            for i in range(a,c):
                corners=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                for a1,a2 in zip(corners,corners[1:]+corners[:1]):
                    if (a2,a1) in edges:del edges[a2,a1]
                    else:edges[a1,a2]=1
    links=dict(list(edges));cur=min(links);pts=[]
    while cur in links:
        pts.append(cur);cur=links.pop(cur)
    assert not links
    return [v for i,v in enumerate(pts) if pts[i-1][0]!=pts[(i+1)%len(pts)][0] and pts[i-1][1]!=pts[(i+1)%len(pts)][1]]
outer=[[(3,6),(12,15)],[(2,7),(11,16)],[(1,17)]]+[[(0,18)]]*6+[[(j,18-j)] for j in range(1,9)]
middle=[[],[(4,5),(13,14)],[(3,6),(12,15)],[(2,16)]]+[[(1,17)]]*4+[[(j,18-j)] for j in range(2,9)]
inner=[[],[],[],[(4,5),(13,14)],[(3,15)]]+[[(2,16)]]*2+[[(j,18-j)] for j in range(3,9)]
p=s.objects['心形立牌']
s.frame_set(3)
s.objects['心标底脚'].data.materials[0]=iron
b.data.objects.remove(s.objects['心框'],do_unlink=True)
def pos(x,y):return ((x-500)*.00585,(330-y)*.00583)
A,B,C=[[pos(48+x*34.8,26+y*34.8) for x,y in pixel_edge(rows)] for rows in (outer,middle,inner)]
slab('像素心 · 红色背壳',[A,C],.01,.18,wine)
slab('像素心 · 凹底',[C],.014,.08,black)
glow=material('渐变灯槽',(1,.04,.005),1.15)
nt=glow.node_tree
uv=nt.nodes.new('ShaderNodeTexCoord')
noise=nt.nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value=3
noise.inputs['Detail'].default_value=1
ramp=nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.25
ramp.color_ramp.elements[0].color=(.17,.002,.006,1)
ramp.color_ramp.elements[1].position=.72
ramp.color_ramp.elements[1].color=(1,.105,.01,1)
nt.links.new(uv.outputs[0],noise.inputs[0]);nt.links.new(noise.outputs[0],ramp.inputs[0])
nt.links.new(ramp.outputs[0],next(n for n in nt.nodes if n.type=='EMISSION').inputs[0])
slab('像素心 · 内阶透光板',[B,C],-.055,.068,glow)
slab('像素心 · 黑色面框',[A,B],-.135,.15,black)
outline('外圈铜包边',A,-.14,.018,red)
outline('外圈灯线',A,-.158,.006,hot)
outline('内圈漫反射',B,-.055,.056,orange)
outline('内圈反光唇',B,-.124,.028,orange)
outline('内圈柔光',B,-.148,.014,amber)
outline('内圈高光',B,-.161,.006,hot)
outline('内口包边',C,-.058,.007,wine)
# Artwork coordinates taken from the F3 front detail. Hidden baseline continued under the foreground.
bounds=[(218,185,457,413),(350,232,445,337),(454,233,550,333),(550,233,638,333),(643,233,722,333),(729,231,803,336),(811,233,895,333),(502,377,588,508),(575,377,663,469),(667,377,756,469),(755,377,930,517)]
def glyph(i):
    paths=[[(a.co.x,-a.co.y) for a in sp.points] for sp in letters[i].splines]
    pts=np.array(sum(paths,[]));mn=pts.min(0);mx=pts.max(0)
    left,top,right,bottom=bounds[i]
    return [[(left+(x-mn[0])*(right-left)/(mx[0]-mn[0]),top+(y-mn[1])*(bottom-top)/(mx[1]-mn[1])) for x,y in line] for line in paths]
def curve(a,b1,c,d):
    return [tuple((1-t)**3*x+3*t*(1-t)**2*y+3*t*t*(1-t)*z+t**3*w for x,y,z,w in zip(a,b1,c,d)) for t in np.linspace(0,1,24)]
rom=[(199,165)]+curve((277,165),(335,163),(352,186),(364,223))+curve((366,222),(390,208),(411,210),(435,221))+[(436,213),(745,213),(745,217),(766,211),(905,211),(905,275),(892,275),(892,284),(908,284),(908,349),(438,349)]+curve((436,348),(405,361),(376,353),(354,334))+curve((353,339),(381,402),(425,402),(440,355))+[(483,366)]+curve((483,368),(452,460),(337,446),(294,375))+[(294,400),(200,400),(200,360),(211,360),(211,209),(199,209)]
park=[(485,359),(860,359),(860,398),(838,398)]+curve((837,399),(863,449),(875,532),(911,480))+[(949,490)]+curve((949,491),(904,589),(834,526),(806,484))+[(560,484),(560,524),(485,524),(485,486),(494,486),(494,398),(485,398)]
for idx,(name,line,col) in enumerate([('ROMANCE',rom,red),('PARK',park,violet)]):
    edge=[pos(*v) for v in line]
    slab(name+' · 立体字托',[edge],-.264-idx*.028,.135+idx*.028,black)
    outline(name+' · 漆边',edge,-.267-idx*.028,.014,col)
boxes('字托背部连接',[(x,-.03,z,.094,.21,.14) for x,z in [(-1.64,.21),(-.03,.47),(.54,-.19),(.26,-.56)]],iron,.008)
boxes('背面横梁',[(.36,.082,.24,3.88,.09,.102),(.97,.083,-.46,2.48,.09,.11),(1.97,-.03,.24,.13,.23,.18),(1.62,-.03,-.46,.13,.23,.18)],iron,.009)
rng=np.random.default_rng(31)
bulks=[[],[],[],[]]
for i in range(11):
    lines=glyph(i)
    face=-.284-(i>=7)*.028
    slab('灯字 '+str(i+1)+'ROMANCEPARK'[i],[[pos(x,y) for x,y in line] for line in lines],face,.018,brass,bevel=.0006)
    x0,y0,x1,y1=bounds[i]
    x,y=np.meshgrid(np.arange(x0,x1,2.32),np.arange(y0,y1,2.32))
    x=x.flatten()+rng.uniform(-.8,.8,x.size);y=y.flatten()+rng.uniform(-.8,.8,y.size)
    mask=np.zeros(x.size,dtype=bool)
    for line in lines:
        for (a,c),(u,v) in zip(line,line[1:]+line[:1]):
            if c!=v:mask^=((c>y)!=(v>y))&(x<(u-a)*(y-c)/(v-c)+a)
    for a,c in zip(x[mask],y[mask]):
        q=rng.random()
        if q<.23:continue
        j=0 if q<.61 else 1 if q<.91 else 2 if q<.982 else 3
        xx,zz=pos(a,c);bulks[j].append((xx,face-.003,zz))
for j,(m,r) in enumerate(zip([brass,amber,white,hot],[.0032,.0038,.0052,.0095])):
    vs=[];fs=[]
    for x,y,z in bulks[j]:
        k=len(vs);vs.extend((x+r*cos(t*pi/3),y,z+r*sin(t*pi/3)) for t in range(6))
        fs.append(tuple(range(k,k+6)))
        if j==3 and k%4==0:
            q=len(vs)
            for a in range(8):
                l=r*(3.6 if a%2==0 else .57)
                vs.append((x+l*cos(a*pi/4),y-.0006,z+l*sin(a*pi/4)))
            fs.append(tuple(range(q,q+8)))
    d=b.data.meshes.new('灯点');d.from_pydata(vs,[],fs);d.update();obj('字面灯点 '+str(j),d,m)
print('lamp count',list(map(len,bulks)))

def camera(name,eye,target,lens):
    data=b.data.cameras.new(name)
    cam=b.data.objects.new(name,data);s.collection.objects.link(cam)
    cam.location=eye;cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    data.lens=lens
    return cam
front=camera('03 · 像素心正面',(0,-4.75,2.1),(0,5,2),52)
side=camera('03 · 像素心侧面',(5,-3.7,3.25),(0,5,2),51)
def render(cam,name,frame,w,h):
    s.frame_set(frame);s.camera=cam
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    s.cycles.samples=4;s.cycles.max_bounces=2;s.cycles.use_denoising=True
    s.render.image_settings.file_format='PNG';s.render.filepath=str(out/(name+'.png'))
    b.ops.render.render(write_still=True)
if 'heart' in sys.argv:
    render(front,'初稿',3,1100,700)
    render(side,'侧面初稿',3,960,600)
    sys.exit()


# M01 / M02 front profile, E01 corner continuity. Each local section terminates at 45 degrees.
s.frame_set(1)
R=7.85;corner=2.5;start=R-corner;end=start+corner*pi/4
Z=1.35;half=2.56
for p in ps:
    ctrl=next(o for o in p.children if o.name.startswith('RP · 标题画面'))
    for o in list(p.children_recursive):
        if o.name.startswith('RP · ') and o!=ctrl:b.data.objects.remove(o,do_unlink=True)
    for o in list(p.children):
        if o.name.startswith('屏内轨迹'):o.location=(0,6.24-R-.035,Z+.05)
        if o.name.startswith('屏吊带'):o.location=(0,6-R+.1,Z-.28)
p=ps[0]
switch=next(o for o in p.children if o.name.startswith('RP · 标题画面'))
boxes('主屏背箱',[(0,-R+.104,Z,5.14,.202,2.68)],iron,.026)
boxes('中央转播面',[(0,-R,Z,5.12,.012,2.6)],dark)
boxes('底框',[(0,-R+.06,Z-1.37,5.14,.15,.1)],iron,.015)
def screenpos(x,y):return ((x-369)*.00408,Z+(329-y)*.00422)
for i in range(11):
    lines=[[screenpos(x,y) for x,y in line] for line in glyph(i)]
    slab('上屏字形 '+str(i+1),lines,-R-.048,.001,white,switch,0)
    for loop in lines:
        outline('字标粉边',loop,-R-.037,.018,pink,switch)
def pixel(x,y):return (-1.52+(x-9)*.081,Z+.09+(8.5-y)*.081)
for contour,col,dy,rad in [(outer,white,.04,.013),(middle,pink,.035,.017)]:
    outline('像素心光带',[pixel(x,y) for x,y in pixel_edge(contour)],-R-dy,rad,col,switch)
slab('心形徽标',[[pixel(x,y) for x,y in pixel_edge(middle)]],-R-.018,.003,pink,switch)
outline('菱心',[pixel(x,y) for x,y in [(9,5),(11,8),(9,11),(7,8)]],-R-.044,.037,white,switch)
def rail_arc(t):
    paths=[((-1.37,-.42),(-.94,-.72),(.23,-1.2),(.33,-.52)),((.33,-.52),(.41,.04),(.05,1.47),(.75,.81)),((.75,.81),(.93,.63),(.96,.51),(1.11,.36))]
    i=min(int(t*3),2);v=t*3-i;u=1-v
    x,z=np.array([u**3,3*u*u*v,3*u*v*v,v**3])@np.array(paths[i])
    return np.array([x,Z+z])
def offsetpoint(t,d):
    dx,dz=rail_arc(t+.0001)-rail_arc(t-.0001)
    x,z=rail_arc(t)+d*np.array([-dz,dx])/math.hypot(dx,dz)
    return (x,-R-.021,z)
for dz in (-.06,.06):
    tubes('字标绕行弧线',[[offsetpoint(t,dz) for t in np.linspace(0,1,120)]],.012,pink,switch)
tubes('绕行轨枕',[[offsetpoint(t,-.06),offsetpoint(t,.06)] for t in np.linspace(0,1,58)],.009,pink,switch)
def xyz(u,z,offset=0):
    a=max(0,u-start)/corner
    return (sign*(min(start,u)+(corner+offset)*sin(a)),-start-(corner+offset)*cos(a),Z+z)
def smooth(u):
    v=min(1,max(0,(u-3.12)/2.48))
    return v*v*(3-2*v)
def low(u):return -1.3+2*smooth(u)
def top(u):return 1.3 if u<5.6 else 1.3+.09*(cos(4*pi*(u-5.6)/(end-5.6))-1)
def strip(name,a,c,lo,hi,offset,m,depth=0):
    count=max(4,round((c-a)*36));vs=[];fs=[]
    for j,t in enumerate(np.linspace(a,c,count+1)):
        vs.extend([xyz(t,lo(t),offset),xyz(t,hi(t),offset)])
        if j:
            f=(2*j-2,2*j,2*j+1,2*j-1)
            fs.append(f if sign>0 else f[::-1])
    d=b.data.meshes.new(name);d.from_pydata(vs,[],fs);d.update();o=obj(name,d,m)
    if depth:o.modifiers.new('屏体厚度','SOLIDIFY').thickness=depth
def circle(u,z,r,offset):
    return [xyz(u+r*cos(t),z+r*sin(t),offset) for t in np.linspace(0,2*pi,49)]
for sign in (-1,1):
    strip('异形翼屏背板',half,end,lambda u:low(u)-.068,lambda u:top(u)+.038,-.009,iron,.165)
    strip('曲面 LED',half,end,low,top,0,dark)
    strip('酒红侧幕',half,4.83,lambda u:low(u)+.03,lambda u:1.27,.005,wine)
    strip('弧形轨道带',3.15,5.6,lambda u:low(u)+.04,lambda u:low(u)+.39,.012,dark)
    for j in range(19):
        x=3.2+j*.127
        strip('彩色轨枕',x,x+.044,lambda u:low(u)+.065,lambda u:low(u)+.368,.018,[pink,cyan,amber][j%3])
    for dz,col in ((.03,pink),(.41,white)):
        tubes('侧翼亮边',[[xyz(t,low(t)+dz,.029) for t in np.linspace(3.15,5.6,85)]],.013,col)
    strip('环带渐收',5.6,end,lambda u:.71,top,.007,pink)
    for j in range(2):
        u=5.6+(end-5.6)*j/2
        for r,col,width in [(.216,dark,.048),(.165,white,.023),(.108,wine,.07),(.043,white,.024)]:
            tubes('转角同心灯',[circle(u,.972,r,.023)],width,col)
    tubes('波峰边线',[[xyz(u,top(u),.025) for u in np.linspace(5.6,end,90)]],.013,white)
    # Paired gate towers and an illuminated wheel on each shoulder
    strip('塔门底',2.58,3.22,lambda u:-1.29,lambda u:.95,.026,dark)
    for x in (2.61,3.18):
        tubes('门柱',[[xyz(x,-1.28,.04),xyz(x,.94,.04)]],.021,white)
    for j,z in enumerate([-1.23,-.91,-.59,-.27,.05,.58,.75,.93]):
        tubes('塔身分层',[[xyz(2.64,z,.042),xyz(3.15,z,.042)]],.022,pink if j%2 else white)
    for z,r in [(.06,.25),(.94,.256)]:
        tubes('塔顶拱券',[[xyz(2.895+r*cos(t),z+r*sin(t),.046) for t in np.linspace(0,pi,40)]],.029,white)
        for j in range(1,5):
            a=r*math.sqrt(1-(j/5)**2)
            tubes('拱顶条纹',[[xyz(2.895-a,z+j*r/5,.043),xyz(2.895+a,z+j*r/5,.043)]],.014,pink)
    for j in range(7):
        tubes('门楣灯',[circle(2.686+.07*j,.46,.018,.05)],.014,amber)
    for u,z,r,col in [(3.78,.52,.435,cyan if sign==1 else amber),(4.43,.91,.244,pink)]:
        for size,colour,width in [(r,col,.031),(r*.84,white,.012),(.082,amber,.033)]:
            tubes('摩天轮光圈',[circle(u,z,size,.043)],width,colour)
        spokes=[];lights=[]
        for angle in np.arange(12)*pi/6:
            spokes.append([xyz(u,z,.042),xyz(u+r*cos(angle),z+r*sin(angle),.042)])
            lights.append(circle(u+r*cos(angle),z+r*sin(angle),.042,.049))
        tubes('轮辐',spokes,.009,col);tubes('轮缘灯',lights,.022,white)
    tubes('转角吊索',[[xyz(4.0,1.31,-.09),xyz(4.0,3.63,-.09)]],.025,iron)
for root in ps[1:]:
    dest=next(o for o in root.children if o.name.startswith('RP · 标题画面'))
    for src in list(p.children_recursive):
        if src.name.startswith('RP · ') and src!=switch:
            dup=src.copy();root.users_collection[0].objects.link(dup)
            dup.parent=dest if src.parent==switch else root
ring=camera('环屏正视',(0,-31,12.9),(0,-7.85,13.3),49)
three=camera('环屏转角',(19,-24,11),(0,0,13),46)
total=camera('舞台联看',(3,-22,5),(0,0,9.1),20)
s.frame_set(3);s.camera=front
s.render.resolution_x=1920;s.render.resolution_y=1220
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'广州跨年-像素心与环屏.blend'),compress=True)
if 'build' not in sys.argv:
    render(total,'联看',3,1100,680)
    render(ring,'环屏',3,1360,450)
    render(three,'转角',3,1200,440)
    if 'upper' in sys.argv:sys.exit()
    render(front,'像素心',3,1440,920)
    render(side,'字托侧面',3,1000,640)
    render(three,'轨道场景',27,1000,500)
