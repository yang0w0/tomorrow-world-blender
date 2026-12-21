#!/usr/bin/env python3
"""Reversible Lightning finale cue on the SHA-verified Beijing 20261221 baseline.
Run from Blender 5.2 using -b BASE.blend -P build_lightning_stage_r01.py -- --out OUTPUT.blend.
No source photos or fan recordings are included or packed.
"""
import argparse,collections,hashlib,json,math,os,sys
from pathlib import Path
import bpy
from mathutils import Vector

p=argparse.ArgumentParser()
p.add_argument('--out', required=True)
p.add_argument('--audit')
p.add_argument('--end', type=int,default=250)
p.add_argument('--preview-frame',type=int,default=165)
p.add_argument('--art',help='Optionally pack a licensed original or user-provided still')
p.add_argument('--vj-dir',default=str(Path(__file__).resolve().parent))
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
src=Path(bpy.data.filepath).resolve(); dst=Path(a.out).resolve()
assert src!=dst and src.is_file() and not dst.exists(), 'never overwrite baseline or existing output'
digest=hashlib.file_digest(open(src,'rb'),'sha256').hexdigest()
baseline='fc7b59c2c443fe4099a40633e679f93eb15bde7db062d2d29c0ec5704c37fc8c'
assert digest==baseline, (digest,'unexpected baseline revision')
S=bpy.data.scenes
assert {'实时渲染 - EEVEE','4K 成片 - Cycles'} <= set(S.keys())
scene=bpy.context.scene
all_before=set(bpy.data.objects.keys())
def bound(os):
    pts=[o.matrix_world@Vector(v) for o in os for v in o.bound_box]
    return [round(f(v[i] for v in pts),6) for i in range(3) for f in (min,max)]
def mat_signature(o):
    return tuple(s.material.name if s.material else None for s in o.material_slots)
def matrix(o):return tuple(tuple(v for v in row) for row in o.matrix_world)
def mesh(o):
    h=hashlib.sha256()
    for v in o.data.vertices: h.update(repr(tuple(v.co)).encode())
    for poly in o.data.polygons: h.update(repr(tuple(poly.vertices)).encode())
    return h.hexdigest()
screen=bpy.data.objects['环幕 · 80m / 主屏联播 · 星环']
deck=bpy.data.objects['70m 拱形地屏 / 银灰防滑地屏']
big=bpy.data.objects['中控台 · 整体移动']
small=bpy.data.objects['调整小中控台位置（沿 Y 轴移动）']
lifts=[o for o in scene.objects if o.type=='MESH' and o.name.startswith('升降模块 ')]
foh_led=[o for o in big.children_recursive if o.type=='MESH' and o.name.startswith(('LED · 联播 / 四面屏 · 独立视频输入','LED · 东侧第四屏 / 可独立替换内容')) and not o.hide_render]
assert len(lifts)==72 and len(foh_led)==4 and len(screen.data.uv_layers)>0
assert abs((bound([screen])[1]-bound([screen])[0])-80)<0.1
assert abs((bound([deck])[1]-bound([deck])[0])-70)<0.1
protected={o.name:(matrix(o),mesh(o),mat_signature(o)) for o in [screen,deck,*foh_led,*lifts]}
layout_names=[o.name for o in big.children_recursive if o.type=='MESH' and not o.hide_render and not any(s in o.name for s in ('观众','灯海'))]
layout={n:matrix(bpy.data.objects[n]) for n in layout_names}
main_width=bound([screen]); deck_bounds=bound([deck])
orig_screen=[s.material for s in screen.material_slots]
orig_foh={o.name:[s.material for s in o.material_slots] for o in foh_led}
orig_cameras={s.name:s.camera.name if s.camera else None for s in S}

cue=bpy.data.collections.new('Lightning R02 · 末段画面与校验机位')
for s in S: s.collection.children.link(cue)
def empty(name):
    o=bpy.data.objects.new(name,None); cue.objects.link(o);return o
ctl=empty('LIGHTNING R02 · 收官画面控制')
def prop(name,val,minimum=0.,maximum=1.,desk=''):
    ctl[name]=val
    ctl.id_properties_ui(name).update(min=minimum,max=maximum,description=desk)
prop('Finale',1.,desk='0 = baseline screen; 1 = Lightning candidate')
prop('Original VJ input',1. if a.art else 0.,desk='Custom replacement bypass; assign your texture in named node first')
prop('FOH sync',1.,desk='0 = leave FOH baseline screens; 1 = dedicated dark live camera return')
prop('FOH IMAG input',0.,desk='Assign authorized FOH camera return on dedicated FOH screen material then set to 1')
prop('Pink cue',1.,desk='Pink/purple stage light colour, safe to disable')
prop('Rose transition',0.,0.,1.,'Blue passage transitions to pink excerpt')
prop('Left IMAG input',0.,desk='Assign your left-side original feed, then set to 1')
prop('Right IMAG input',0.,desk='Assign your right-side original feed, then set to 1')
prop('Display pulse',0.,0.,1.,'Authored transition, not audio synced')
prop('Display phase',0.,0.,100.,'Procedural gradient movement')
for f,beat,w in [(1,0.05,0.0),(42,0.28,1.1),(66,0.12,2.2),(79,0.68,3.4),(96,0.20,4.3),(128,0.78,6.0),(144,0.37,7.2),(167,0.86,8.6),(188,0.31,10.0),(212,0.93,12.0),(a.end,.46,14.0)]:
    ctl['Display pulse']=beat; ctl.keyframe_insert(data_path='["Display pulse"]',frame=f)
    ctl['Display phase']=w; ctl.keyframe_insert(data_path='["Display phase"]',frame=f)
for f,level in [(1,0.),(55,0.0),(68,0.12),(80,1.),(a.end,1.)]:
    ctl['Rose transition']=level; ctl.keyframe_insert(data_path='["Rose transition"]',frame=f)
def load_vj(colour):
    path=Path(a.vj_dir)/f'Lightning-VJ-Original-{colour}.jpg'
    assert path.is_file(),f'{path}: run make_lightning_vj.py before build'
    im=bpy.data.images.load(str(path.resolve()),check_existing=False); im.pack()
    im.filepath='//'+path.name
    return im
vj_blue=load_vj('blue');vj_rose=load_vj('rose')
art=None
if a.art:
    art=bpy.data.images.load(str(Path(a.art).resolve()),check_existing=False);art.pack()
    art.filepath='//Licensed-Lightning-VJ-Still'+Path(a.art).suffix

def ds(socket, expressions, expression):
    fc=socket.driver_add('default_value'); d=fc.driver; d.type='SCRIPTED'
    for k,kprop in expressions:
        v=d.variables.new();v.name=k;v.type='SINGLE_PROP';v.targets[0].id=ctl;v.targets[0].data_path=f'["{kprop}"]'
    d.expression=expression
    return fc
def n(tree,typ,name,x,y):
    o=tree.nodes.new(typ);o.name=name;o.label=name;o.location=(x,y);return o
def fast_color(tree,which,orig,layout='main'):
    """UV-mapped emission branch; the original shader remains independently selectable."""
    lk=tree.links
    uv=n(tree,'ShaderNodeTexCoord','LED face UV',-1480,560)
    aspect=n(tree,'ShaderNodeVectorMath','LED aspect',-1300,560);aspect.operation='MULTIPLY'
    aspect.inputs[1].default_value=(3.95,1.,1.) if layout=='main' else (1.75,1.,1.)
    lk.new(uv.outputs['UV'],aspect.inputs[0])
    vec=n(tree,'ShaderNodeTexNoise','Slow flowing rose wash',-1120,560);vec.noise_dimensions='4D'
    vec.inputs['Scale'].default_value=1.7;vec.inputs['Detail'].default_value=2.2;vec.inputs['Roughness'].default_value=.52
    ds(vec.inputs['W'],[('t','Display phase')],'t*0.12')
    lk.new(aspect.outputs[0],vec.inputs['Vector'])
    ramp=n(tree,'ShaderNodeValToRGB','Live-colour approximation',-900,600)
    r=ramp.color_ramp; r.interpolation='EASE'
    anchors=(((.19,(.023,.006,.055,1)),(.41,(.170,.023,.201,1)),(.62,(.56,.11,.420,1)),(.81,(.97,.37,.66,1))) if layout=='main'
    else ((.20,(.083,.013,.077,1)),(.45,(.22,.053,.20,1)),(.70,(.53,.124,.36,1)),(.86,(.74,.258,.57,1))))
    for i,(x,c) in enumerate(anchors):
        e=r.elements[i] if i<2 else r.elements.new(x); e.position=x;e.color=c
    lk.new(vec.outputs['Fac'],ramp.inputs['Fac'])
    imblue=n(tree,'ShaderNodeTexImage','Editable original reconstruction · blue',-1050,120)
    imrose=n(tree,'ShaderNodeTexImage','Editable original reconstruction · closing rose',-1050,-210)
    imblue.image=vj_blue; imrose.image=vj_rose
    for im in (imblue,imrose):
        im.extension='EXTEND'; lk.new(uv.outputs['UV'],im.inputs['Vector'])
    blend=n(tree,'ShaderNodeMixRGB','Blue passage to magenta finale',-850,20)
    ds(blend.inputs[0],[('p','Rose transition')],'p')
    lk.new(imblue.outputs['Color'],blend.inputs[1]);lk.new(imrose.outputs['Color'],blend.inputs[2])
    art_out=blend.outputs[0]
    if layout=='FOH':
        # Independent live feed. A dark neutral plate intentionally avoids pasting the main VJ onto the FOH screen.
        black=n(tree,'ShaderNodeRGB','Dark FOH live-feed placeholder',-920,110)
        black.outputs[0].default_value=(.016,.011,.028,1.)
        own=n(tree,'ShaderNodeTexImage','FOH IMAG original video slot',-920,-120)
        own.extension='EXTEND';lk.new(uv.outputs['UV'],own.inputs['Vector'])
        fm=n(tree,'ShaderNodeMixRGB','Independent FOH live-feed input',-650,120)
        ds(fm.inputs[0],[('f','FOH IMAG input')],'f')
        lk.new(black.outputs[0],fm.inputs[1]);lk.new(own.outputs[0],fm.inputs[2])
        art_out=fm.outputs[0]
    if layout=='main':
        sep=n(tree,'ShaderNodeSeparateXYZ','IMAG extent along the curved screen',-1300,-510)
        lk.new(uv.outputs['UV'],sep.inputs[0])
        for sign,n_label,threshold in [(-1,'Left',.233),(1,'Right',.767)]:
            xx=-1080+440*(sign>0)
            select=n(tree,'ShaderNodeMath',f'{n_label} IMAG panel crop',xx,-540)
            select.operation='LESS_THAN' if sign<0 else 'GREATER_THAN'
            select.inputs[1].default_value=threshold
            lk.new(sep.outputs['X'],select.inputs[0])
            enable=n(tree,'ShaderNodeMath',f'{n_label} IMAG enable',xx+160,-550)
            enable.operation='MULTIPLY'
            lk.new(select.outputs[0],enable.inputs[0])
            ds(enable.inputs[1],[('i',f'{n_label} IMAG input')],'i')
            scale=n(tree,'ShaderNodeVectorMath',f'{n_label} IMAG UV rescale',xx,-800)
            scale.operation='MULTIPLY';scale.inputs[1].default_value=(1/.233,1.,1.)
            lk.new(uv.outputs['UV'],scale.inputs[0])
            bias=n(tree,'ShaderNodeVectorMath',f'{n_label} IMAG UV crop origin',xx+205,-800)
            bias.operation='ADD';bias.inputs[1].default_value=(0. if sign<0 else -.767/.233,0.,0.)
            lk.new(scale.outputs[0],bias.inputs[0])
            live=n(tree,'ShaderNodeTexImage',f'{n_label} IMAG original video slot',xx+365,-850)
            live.extension='CLIP';lk.new(bias.outputs[0],live.inputs['Vector'])
            merge=n(tree,'ShaderNodeMixRGB',f'{n_label} IMAG over digital art',xx+375,-540)
            lk.new(enable.outputs[0],merge.inputs[0]);lk.new(art_out,merge.inputs[1]);lk.new(live.outputs[0],merge.inputs[2])
            art_out=merge.outputs[0]
    tx=n(tree,'ShaderNodeTexImage','Replace with authorized original VJ still',-895,240); tx.image=art
    tx.extension='EXTEND';lk.new(uv.outputs['UV'],tx.inputs['Vector'])
    pick=n(tree,'ShaderNodeMixRGB','Author original replaces provisional artwork',-635,560)
    ds(pick.inputs[0],[('a','Original VJ input')],'a' if layout=='main' else '0')
    lk.new(art_out,pick.inputs[1]);lk.new(tx.outputs['Color'],pick.inputs[2])
    glow=n(tree,'ShaderNodeEmission','Screen emission · calm, not strobe',-390,520)
    lk.new(pick.outputs[0],glow.inputs['Color'])
    base=1.25 if layout=='main' else .65
    ds(glow.inputs['Strength'],[('p','Display pulse')],f'{base}+p*0.23')
    return glow.outputs[0]
def add_led(o,layout):
    for sl in o.material_slots:
        orig=sl.material
        assert orig and orig.use_nodes
        work=orig.copy();work.name=f'LIGHTNING R02 · {layout} · {o.name}'
        sl.material=work;tr=work.node_tree
        out=next(k for k in tr.nodes if k.type=='OUTPUT_MATERIAL' and k.is_active_output)
        inp=out.inputs['Surface']
        old=inp.links[0].from_socket;out.location=(40,0)
        m=n(tr,'ShaderNodeMixShader','Non-destructive Finale switch',-160,0)
        tr.links.new(old,m.inputs[1]); tr.links.new(fast_color(tr,work,orig,layout),m.inputs[2])
        ds(m.inputs[0],[('f','Finale')]+([] if layout=='main' else [('s','FOH sync')]),'f' if layout=='main' else 'f*s')
        tr.links.new(m.outputs[0],inp)
add_led(screen,'main')
for ob in foh_led: add_led(ob,'FOH')
edges=[]
for col in bpy.data.collections:
    if not col.name.startswith(('02  主舞台','10  延伸台')):continue
    for edge in col.objects:
        if edge.type!='MESH' or '白色灯带' not in edge.name or edge.hide_render:continue
        for sl in edge.material_slots:
            if not sl.material or not sl.material.use_nodes:continue
            mat=sl.material.copy();mat.name=f'LIGHTNING R02 · 低亮灯沿 · {edge.name}'
            sl.material=mat
            tr=mat.node_tree; out=next(k for k in tr.nodes if k.type=='OUTPUT_MATERIAL' and k.is_active_output)
            inp=out.inputs['Surface'];prev=inp.links[0].from_socket
            tint=n(tr,'ShaderNodeMixRGB','Blue to rose perimeter',-630,310)
            tint.inputs[1].default_value=(.57,.80,1.,1.);tint.inputs[2].default_value=(1.,.59,.76,1.)
            ds(tint.inputs[0],[('p','Rose transition')],'p')
            accent=n(tr,'ShaderNodeEmission','Perimeter cue modest luminous band',-400,310)
            tr.links.new(tint.outputs[0],accent.inputs['Color']);accent.inputs['Strength'].default_value=2.1
            mix=n(tr,'ShaderNodeMixShader','Preserve baseline perimeter',-180,310)
            ds(mix.inputs[0],[('f','Finale'),('p','Pink cue')],'f*p')
            tr.links.new(prev,mix.inputs[1]);tr.links.new(accent.outputs[0],mix.inputs[2]);tr.links.new(mix.outputs[0],inp)
            edges.append(edge.name)
def lamp(name,loc,target,w,c,size,rad=.33):
    l=bpy.data.lights.new(name,'AREA');l.energy=w;l.color=c;l.shape='DISK';l.size=size
    ob=bpy.data.objects.new(name,l);cue.objects.link(ob);ob.location=loc
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    fc=l.driver_add('energy'); d=fc.driver; d.type='SCRIPTED'
    for sym,ref in [('f','Finale'),('s','Pink cue'),('p','Display pulse')]:
        v=d.variables.new();v.name=sym;v.type='SINGLE_PROP';v.targets[0].id=ctl;v.targets[0].data_path=f'["{ref}"]'
    d.expression=f'{w}*f*s*(0.68+0.32*p)'
    if 'roof' not in name:
        base_blue=(.17,.48,1.)
        for channel,(early,late) in enumerate(zip(base_blue,c)):
            fc=l.driver_add('color',channel); d=fc.driver; d.type='SCRIPTED'
            v=d.variables.new();v.name='u';v.type='SINGLE_PROP';v.targets[0].id=ctl;v.targets[0].data_path='["Rose transition"]'
            d.expression=f'{early}+({late-early})*u'
    return ob
for sign, hue in [(-1,(.84,.30,.63)),(1,(.72,.38,.90))]:
    lamp(f'Lightning · side deck {sign:+d}',(sign*32,-12,15),(sign*13,3,5),14000,hue,17)
    lamp(f'Lightning · runway {sign:+d}',(sign*19,-33,10),(sign*5,-30,6),5600,(.92,.44,.76),13)
    lamp(f'Lightning · roof wash {sign:+d}',(sign*11,-81,34),(0,-74,24),7400,(1.,.29,.59),6)
def cam(name,location,target,lens):
    d=bpy.data.cameras.new(name);d.lens=lens;d.sensor_width=36;d.clip_end=1800.
    ob=bpy.data.objects.new(name,d);cue.objects.link(ob);ob.location=location
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();return ob
cam('LF · 斜看舞台与 FOH',(-74,-118,38),(0,-40,13),29)
cam('LF · 观众左侧看全大屏',(-57,-52,23),(.5,-4,13),27)
cam('LF · 正视大屏和主台',(0,-64,14),(0,1,13),29)
cam('LF · 台后对中台与彩带', (0,28,35),(0,-72,23),28)
cam('LF · 中控台及三组纵列',(-30,-102,20),(0,-75,13),46)
timeline=[(1,'Lightning • open'),(66,'Lightning • build'),(96,'Lightning • repeat and drift'),(137,'Lightning • main review'),(212,'Lightning • sustained finale')]
for s in S:
    s.frame_start=1;s.frame_end=a.end
    for frame,name in timeline: s.timeline_markers.new(name,frame=frame)
    s['Lightning R02 reference scope']='Beijing 2026; physical fixture/layout unchanged, separate original media branch; authored cue animation not a recovered production timecode.'
    s['Lightning R02 cue controls']=ctl.name
    s['Lightning R02 camera instructions']='LF cameras are independent review viewpoints; use standard original J/K for prior calibrated comparisons.'
    s.frame_set(min(a.preview_frame,a.end))
oldconfetti=[c for c in bpy.data.collections if c.name.startswith('16  彩带')]
for c in oldconfetti: c.hide_render=True;c.hide_viewport=True
# QA: change only intended screening material + added cue collection, never the original geometry / layout.
geom={}
for name,(m0,h0,materials0) in protected.items():
    o=bpy.data.objects[name]
    unchanged=matrix(o)==m0 and mesh(o)==h0
    if name not in {screen.name,*[q.name for q in foh_led]}:assert mat_signature(o)==materials0
    geom[name]=unchanged;assert unchanged,name
assert all(matrix(bpy.data.objects[n])==layout[n] for n in layout)
assert all(s.camera.name==orig_cameras[s.name] for s in S)
assert all(o in bpy.data.objects for o in all_before)
external_images=[im.name for im in bpy.data.images if im.source in ('FILE','MOVIE','SEQUENCE') and not im.packed_file]
assert not external_images,external_images
qa={'baseline':src.name,'baseline_sha256':digest,'status':'editable_stage_cue; photo_match_pending_exact_screen_art_and_camera',
    'geometry':{'main_screen_bounds_m':main_width,'main_deck_bounds_m':deck_bounds,'protected_geometries_unchanged':len(geom),
                'main_deck_lifts':len(lifts),'foh_original_physical_meshes_stationary':len(layout)},
    'screen':{'main':'non-destructive switch retains original','FOH_screens':len(foh_led),'optional_authorized_input':bool(a.art),'procedural_original':True,'independent_imag_slots':2,'foh_independent_return':True,'perimeter_emission_cues':len(edges),
              'validation':'original 80m span; blue silver branches to rose neon branches; two selectable IMAG ends'}, 'scenes':[s.name for s in S],
    'render_cameras':orig_cameras,'coverage':{'foh_antenna_geometry':'baseline; not a new independent photo acceptance','screen_pixels':'provisional; original VJ and singer image not recovered or distributed','confetti':'old effect hidden; new dynamic layer is separate build/dependency'},
    'resources':{'external_image_dependencies':external_images},'duration':[1,a.end],'reference_urls':[
        'https://weibo.com/2/detail/5332369865179960',
        'https://www.bilibili.com/video/BV1geta67Eej/?p=36','https://www.bilibili.com/video/BV1wd8x6dEGc/?p=19',
        'https://www.bilibili.com/video/BV1gjhM6pEAh/?p=21']}
bpy.context.preferences.filepaths.save_version=0
dst.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
qa['sha256']=hashlib.file_digest(open(dst,'rb'),'sha256').hexdigest()
if a.audit: Path(a.audit).write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding='utf-8')
print('LIGHTNING_QA',json.dumps(qa,ensure_ascii=False))
