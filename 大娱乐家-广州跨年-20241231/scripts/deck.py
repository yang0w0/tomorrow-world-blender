"""Blender 5.2. Load stage/Suspended and save the deck edition separately."""
import bpy as b,math,random,sys
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
rng=random.Random(12031)
out=Path(__file__).resolve().parents[1]/'stage'/'Heart'
out.mkdir(exist_ok=True)
s=b.context.scene;O=s.objects;s.frame_set(3)
base=O['全台基准'];heart=O['桃心升降芯']
def new(name,d,p):
    o=b.data.objects.new(name,d)
    p.users_collection[0].objects.link(o);o.parent=p
    return o
def mat(name,color,power=0,metal=0,rough=.32,gloss=.0):
    m=b.data.materials.new('心场 · '+name);m.diffuse_color=(*color,1)
    pr=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for k,v in [('Base Color',(*color,1)),('Metallic',metal),('Roughness',rough),('Emission Color',(*color,1)),('Emission Strength',power),('Coat Weight',gloss),('Coat Roughness',.19)]:
        pr.inputs[k].default_value=v
    return m
def setmat(o,m):
    o.data.materials.clear();o.data.materials.append(m)
def tube(name,p,paths,r,m):
    d=b.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2;d.use_fill_caps=True
    for a in paths:
        sp=d.splines.new('POLY');sp.points.add(len(a)-1)
        for pt,v in zip(sp.points,a):pt.co=(*v,1)
    d.materials.append(m);return new(name,d,p)
def mesh(name,p,v,fs,mats,idx=None):
    d=b.data.meshes.new(name);d.from_pydata(v,[],fs);d.update()
    for m in mats:d.materials.append(m)
    if idx is not None:d.polygons.foreach_set('material_index',idx)
    return new(name,d,p)
def boxes(name,p,boxes,m,bevel=0):
    vs=[];fs=[]
    for x,y,z,w,l,h in boxes:
        n=len(vs);vs.extend((x+i*w/2,y+j*l/2,z+k*h/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)])
        fs.extend(tuple(n+i for i in f) for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    o=mesh(name,p,vs,fs,[m])
    if bevel:
        a=o.modifiers.new('抛边','BEVEL');a.width=bevel;a.segments=2
    return o
def rect(x,y,z):return [(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z),(-x,-y,z)]
def cam(name,eye,target,lens):
    d=b.data.cameras.new(name);d.lens=lens;d.clip_start=.025
    o=b.data.objects.new(name,d);s.collection.objects.link(o);o.location=eye
    o.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    return o
floor=mat('玄青细砂',(.031,.026,.058),.10,.52,.32,.18)
nt=floor.node_tree
pr=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=135;noise.inputs['Detail'].default_value=2
coord=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(coord.outputs['Object'],noise.inputs['Vector'])
bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.0015
nt.links.new(noise.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],pr.inputs['Normal'])
onyx=mat('黑镍',(.022,.014,.037),.09,.68,.26)
trim=mat('烟紫钛边',(.21,.126,.23),.16,.83,.22)
berry=mat('镜面樱桃红',(.28,.002,.036),.55,.38,.17,.46)
rose=mat('覆盆子灯带',(1,.004,.1),3)
warm=mat('桃白灯芯',(1,.5,.33),6)
pale=mat('冰粉轮廓',(1,.23,.42),4.2)
blue=mat('蓝紫导光',(.17,.12,1),2)
lilac=mat('细嵌灯',(.51,.145,.77),.96)
deep=mat('屏幕遮光层',(.012,.001,.019),.16,.34,.26)
# Remove the opaque service covers from both render engines, leaving the controllers editable.
bay=O['环屏内仓 · 总控']
for o in list(bay.children):
    o.hide_render=True;o.hide_viewport=True
    o.name='检修盖（已隐藏） · '+o.name
susp=O['双面像素心 · 悬挂总控']
boxes('吊点 · 镍钢横梁',susp,[(0,0,4.80,10.98,.13,.076)],onyx,.011)
for sign in (-1,1):
    tube('吊点 · 顶架系索',susp,[[(sign*5.44,0,4.8),(sign*5.44,0,9.35)]],.027,trim)
    boxes('吊点 · 端部扣件',susp,[(sign*5.44,0,4.81,.15,.18,.112)],trim,.008)
# A small radius, paired edge lights running on the real rail curves.


for group in ['环场轨道','空中 S 轨']:
    for o in O[group].children_recursive:
        if o.name.startswith(('钢轨左','钢轨右','内嵌红光')):
            a=o.active_material.copy();a.name='入仓 · '+o.name;o.data.materials[0]=a
            bs=next(n for n in a.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            pin=bs.inputs['Emission Strength'];power=pin.default_value
            for f in [1,22,23,28,29,46,47,49,50,61,94,110,168,184,217]:
                pin.default_value=power if 23<=f<=28 or 47<=f<=49 or 110<=f<=168 else (7 if o.name.startswith('内嵌') else 2.7)
                pin.keyframe_insert(data_path='default_value',frame=f)
# Keep the original single-line sign and rotation cues.
for i in range(1,12):
    p=O['升降 %02d'%i];a=O['台块 %02d'%i]
    setmat(a,floor)
    w,l,_=a.dimensions;w/=2;l/=2
    o=next(v for v in p.children if v.name.startswith('台块轮廓'))
    o.data.bevel_depth=.010;o.location.z=-.057;setmat(o,lilac)
    tube('舞台 · 金属嵌条',p,[rect(w-.034,l-.034,-.006)],.012,trim)
    if i in [2,4,5,6,8,10,11]:
        lines=[]
        for k in range(1,round(l*2)):
            y=-l+2*l*k/round(l*2)
            lines.append([(-w+.097,y,-.008),(w-.097,y,-.008)])
        for k in range(1,round(w*2)):
            x=-w+2*w*k/round(w*2)
            lines.append([(x,-l+.097,-.008),(x,l-.097,-.008)])
        tube('舞台 · 模块拼缝',p,lines,.0045,onyx)
        tubes=[]
        for side in (-1,1):
            for k in range(round(l*1.55)):
                y=-l+.26+k*1.26
                if y+.48<l-.1:tubes.append([(side*(w-.12),y,.001),(side*(w-.12),y+.48,.001)])
        tube('舞台 · 节拍灯',p,tubes,.012,rose if i in (10,11) else lilac)
setmat(O['底盘'],onyx)
# Four LED blocks retain their per-song pattern switches. Front cue has a graded animated-looking weave.
palette=[(.018,.001,.047),(.048,.005,.15),(.16,.007,.37),(.39,.006,.21),(.73,.013,.17),(.92,.07,.36),(.51,.21,.94),(.97,.46,.55)]
led=[mat('地屏 %02d'%i,c,.56 if i<6 else .81,.24,.33,.16) for i,c in enumerate(palette)]
for o in list(s.objects):
    if o.name.startswith('画面·'):
        d=o.data;d.materials.clear()
        for m in led:d.materials.append(m)
        for f in d.polygons:
            x,y,z=f.center
            if '彩窗' in o.name:
                a=abs(x+o.parent.parent.location.x);c=abs(y+o.parent.parent.location.y)
                j=(a+c)*1.32
                wave=.5+.5*sin(j*2.5+1.55*cos(1.8*(a-c)))
                idx=round(1+3*wave+1.05*sin((a-c)*1.8))
                if rng.random()<.045:idx+=2
                f.material_index=max(0,min(7,idx))
            else:f.material_index=[1,3,4,6,5,7][f.material_index%6]
    if o.name.startswith('地屏 ') and o.type=='MESH':setmat(o,deep)
    if o.name.startswith('屏幕栅格'):setmat(o,onyx);o.data.bevel_depth=.004
    if o.name.startswith('台口灯箱'):
        o.data.bevel_depth=.022;setmat(o,pale)

# Map every top tile to the nearest actual exposed step. The cut-out stays dark.
tiles=[o for o in heart.children if o.name.startswith(('像素边','镜面内芯'))]
cells={(round(o.location.x/.65-.5),round(o.location.y/.65-.5)) for o in tiles}
rim=[]
for i,j in sorted(cells):
    for (di,dj),(a,c) in [((0,-1),((0,0),(1,0))),((1,0),((1,0),(1,1))),((0,1),((1,1),(0,1))),((-1,0),((0,1),(0,0)))]:
        if (i+di,j+dj) not in cells:rim.append(((i+a[0],j+a[1]),(i+c[0],j+c[1])))
edges=dict(rim);loop=[];u=min(edges)
while u in edges:
    loop.append(u);u=edges.pop(u)
assert not edges
loop.append(loop[0])
def contour(z):return [(.65*x,.65*y,z) for x,y in loop]
for a in tiles:setmat(a,berry)
for a in heart.children:
    if a.name.startswith('心台侧板'):setmat(a,onyx)
for z,r,m in [(.017,.032,rose),(.048,.011,warm),(-.039,.016,pale),(-.134,.016,rose),(-.445,.015,lilac)]:
    tube('心台 · 阶梯轮廓',heart,[contour(z)],r,m)
bands=[(.035,.0005,.007),(.086,.001,.015),(.18,.001,.022),(.39,.001,.024),(.68,.003,.05),(1,.013,.11),(1,.031,.15),(1,.052,.15),(1,.12,.21),(1,.33,.45),(1,.58,.56),(1,.83,.64)]
facets=[mat('心台 · 水晶 %02d'%j,col,1.25 if j<9 else 2,.46,.34,.065) for j,col in enumerate(bands)]
for j,m in enumerate(facets):
    pin=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength']
    for f in range(1,56):
        pin.default_value=(.82 if j<9 else 1.62)*(1.48 if f in (26,29,30,31,32,49,55) else .61 if f in (23,24,25,27,28,47,48) else 1)
        pin.keyframe_insert(data_path='default_value',frame=f)
vs=[];fs=[];ix=[];stars=[];n=8
def cell_edge(x,y):
    return min(max(min(a,c)-x,x-max(a,c),min(d,e)-y,y-max(d,e),0) for (a,d),(c,e) in rim)
for i,j in sorted(cells):
    for u in range(n):
        for v in range(n):
            a=i+(u+.5)/n;c=j+(v+.5)/n
            x=a*.65;y=c*.65
            h=.65/n*.478;z=.020
            dist=cell_edge(a,c)
            value=2.3+1.55*cos(dist*3.8)+.8*sin(x*1.8+y*2)+rng.uniform(-1,1)
            if dist<.2:value=8.7+rng.random()
            elif dist<.6:value=6+rng.uniform(-1.2,1.2)
            elif .92<dist<1.07:value=8.2
            elif dist>1.44:value=.48+rng.uniform(-1,1.24)+.48*sin(6*x+4*y)
            if rng.random()<.028:value=rng.randrange(7,11)
            if rng.random()<.006:stars.append((x,y,.025,.043,.043,.009))
            k=len(vs)
            vs.extend([(x-h,y-h,z),(x+h,y-h,z),(x+h,y+h,z),(x-h,y+h,z),(x,y,z+.0028)])
            for r in range(4):
                fs.append((k+r,k+(r+1)%4,k+4));ix.append(max(0,min(11,round(value+[.25,.65,-.23,-.46][r]))))
mesh('心台 · 分面发光晶格',heart,vs,fs,facets,ix)
boxes('心台 · 星点',heart,stars,warm)
# Nested outline inside the central glass.
core=[(0,.73),(.28,.73),(.28,1.01),(.91,1.01),(.91,.73),(1.21,.73),(1.21,.44),(1.48,.44),(1.48,-.16),(1.21,-.16),(1.21,-.46),(.91,-.46),(.91,-.76),(.61,-.76),(.61,-1.06),(.3,-1.06),(.3,-1.36),(0,-1.36)]
core+= [(-x,y) for x,y in core[-2::-1]]
for scale,r,m in [(1,.055,rose),(.98,.027,warm),(.78,.018,rose)]:
    tube('心台 · 心跳灯线',heart,[[(x*scale,y*scale,.031) for x,y in core]],r,m)
# Raked fill and floor-level fixtures.
for j in range(1,5):
    d=O['灯区 '+str(j)].data
    for f in range(1,56):
        s.frame_set(f);k=d.energy
        if j in (1,3):d.color=(.20,.15,1) if j==1 else (.8,.018,.16)
        else:d.color=(1,.095,.28) if j==2 else (.58,.36,.94)
        d.energy=k*1.08
        d.keyframe_insert(data_path='energy',frame=f);d.keyframe_insert(data_path='color',frame=f)
    d.size=5.5
s.frame_set(3)
def area(name,pos,target,color,power,length,width):
    d=b.data.lights.new(name,'AREA');d.shape='RECTANGLE';d.size=length;d.size_y=width;d.energy=power;d.color=color
    o=new(name,d,base);o.location=pos;o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
for sign in (-1,1):
    area('反射条光',(sign*10,1,3.2),(sign*5,.5,0),(.21,.14,1) if sign>0 else (1,.019,.145),520,7,.48)
    area('心台切光',(sign*4.5,5.5,4.7),(0,0,0),(1,.085,.18) if sign>0 else (.57,.25,1),235,3.8,.6)
    area('轨面洗光',(sign*4,-2,11),(0,0,12.7),(1,.14,.05),125,3.3,.55)
    for side in (-1,1):
        p=O['升降 10' if side<0 else '升降 11']
        locs=[(side*1.14,sign*(.52+.53*j)) for j in range(13)]
        boxes('灯列 · 黑镍支架',p,[(x,y,.058,.33,.38,.115) for x,y in locs],onyx,.025)
        for j,m in enumerate([pale,blue]):
            tube('灯列 · 透镜',p,[[(x,y,.117),(x,y,.146)] for x,y in locs[j::2]],.097,m)
    p=O['升降 02' if sign<0 else '升降 08']
    tube('中线 · 琥珀脚灯',p,[[(x,sign*2.25,.012),(x,sign*2.25,.046)] for x in [i*.23 for i in range(-11,12)]],.041,warm)
for sign in (-1,1):
    tube('台口 · 上下沿',base,[[(-11.96,sign*7.506,z),(11.96,sign*7.506,z)] for z in (-.094,-1.057)],.013,rose)
    tube('台口 · 脚灯',base,[[(x,sign*7.51,-.082),(x,sign*7.541,-.082)] for x in [i*.28 for i in range(-42,43)]],.032,warm)
# Fan lights use smooth longitudinal falloff and additive transparent edges.
def shaft(name,col,energy):
    m=b.data.materials.new(name)
    nt=m.node_tree;ns=nt.nodes;ns.clear()
    def node(t):return ns.new('ShaderNode'+t)
    def wire(a,c):nt.links.new(a,c)
    trans=node('BsdfTransparent');em=node('Emission');em.inputs[0].default_value=(*col,1)
    add=node('AddShader');wire(trans.outputs[0],add.inputs[0]);wire(em.outputs[0],add.inputs[1]);wire(add.outputs[0],node('OutputMaterial').inputs[0])
    uv=node('TexCoord');sep=node('SeparateXYZ');wire(uv.outputs['Generated'],sep.inputs[0])
    ramp=node('ValToRGB')
    ramp.color_ramp.elements[0].color=(energy,energy,energy,1)
    ramp.color_ramp.elements[1].color=(0,0,0,1)
    ramp.color_ramp.interpolation='EASE'
    wire(sep.outputs[2],ramp.inputs[0]);wire(ramp.outputs[0],em.inputs[1])
    m.surface_render_method='BLENDED'
    return m
haze=[shaft('丝光 · 玫瑰',(1,.025,.19),.034),shaft('丝光 · 靛蓝',(.16,.11,1),.053),shaft('丝光 · 冰白',(.89,.55,1),.022)]
for side in (-1,1):
    p=O['升降 10' if side<0 else '升降 11']
    for j in range(5):
        pos=Vector((side*1.14, .52+.53*(j+6),.157))
        axis=Vector((side*(j-1.55)*2.22,4+j*.82,9.5-.46*j))
        vs=[];fs=[];idx=[]
        for k in range(3):
            a=len(vs)
            for z,r in [(0,.066), (axis.length,.29+.21*k)]:
                vs.extend((r*cos(i*pi/16),r*sin(i*pi/16),z) for i in range(32))
            for i in range(32):
                u=a+i;v=a+(i+1)%32
                fs.append((u,v,v+32,u+32))
        beam=mesh('扇形光束',p,vs,fs,[haze[(j+int(side>0))%3]])
        beam.location=pos;beam.rotation_euler=axis.to_track_quat('Z','Y').to_euler()
        beam.visible_shadow=False;beam.visible_diffuse=False;beam.visible_glossy=False
deck=cam('爱心 · 舞台全景',(3.4,-24,16),(0,0,0),32)
close=cam('爱心 · 细节',(1,-9,11),(0,0,0),45)
track=cam('收纳 · 仰看轨道',(0,-9,8.7),(0,0,12.6),26)
wide=cam('全场 · 轨道与地台',(2.1,-20,4.9),(0,0,7.2),15.8)
for q in b.data.scenes:
    q.frame_set(3);q.camera=wide
for a in b.context.screen.areas:
    if a.type=='VIEW_3D':
        sp=a.spaces.active;sp.lens=16.5;sp.overlay.show_overlays=False
        v=sp.region_3d;v.view_rotation=wide.rotation_euler.to_quaternion()
        v.view_distance=(wide.location-Vector((0,0,7.2))).length;v.view_location=(0,0,7.2);v.view_perspective='PERSP'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'广州跨年-像素心舞台与开放轨道.blend'),compress=True)
print('tiles',len(tiles),'facets',len(O['心台 · 分面发光晶格'].data.polygons))
if 'build' in sys.argv:sys.exit()
s.eevee.taa_render_samples=10 if 'test' in sys.argv else 32
s.render.resolution_percentage=55 if 'test' in sys.argv else 100
for camera,n,f in [(deck,'舞台',3),(wide,'全场',3),(track,'收纳轨道',3),(close,'心台',3),(O['升降 · 观众席'],'展开',27)]:
    s.camera=camera;s.frame_set(f);b.context.view_layer.update()
    s.render.filepath=str(out/(n+'.png'))
    b.ops.render.render(write_still=True,scene=s.name)
