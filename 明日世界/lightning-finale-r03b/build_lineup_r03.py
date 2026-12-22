import bpy, json, math, hashlib, wave, struct, os
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P=Path.cwd();inventory=json.load(open(P/'asset-world-matrices.json'));base=P/'assets/stage/Beijing-Lightning-Finale-R02.blend'
output=P/'Beijing-Lightning-Finale-R03-Lineup.blend';assert not output.exists()
scene=bpy.context.scene; scenes=[bpy.data.scenes[n] for n in ('实时渲染 - EEVEE','4K 成片 - Cycles')]
print('BASE OPEN',scene.name,flush=True)
scene.frame_set(165);bpy.context.view_layer.update();print('BASE FRAME',flush=True)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def worldbbox(objs):
 ps=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box];return Vector([min(v[i] for v in ps) for i in range(3)]),Vector([max(v[i] for v in ps) for i in range(3)])
def object_bvh(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();tree=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);e.to_mesh_clear();return tree
deck=bpy.data.objects['70m 拱形地屏 / 银灰防滑地屏'];decktree=object_bvh(deck);print('DECK READY',flush=True)
def height(x,y):
 pt,_,_,_=decktree.ray_cast(Vector((x,y,40)),Vector((0,0,-1)),80);return pt.z if pt is not None else None
order=[('Momo','瞐瞐',2.37),('Jiong','囧囧囧',2.54),('Futa','福塔',2.15),('Bomb','怦怦',2.35),('TopOne','桃浦万',2.34),('Happy','嗨皮牙',2.66),('Supoman','酥坡曼',2.48),('DontWorry','咘焦绿',2.26),('Shalala','鲨啦啦',2.44),('HotHot','火辣辣',2.42),('Brando','咘蓝朵',2.35),('Dragon','火泷果',2.40),('Delay','橙来迟了',2.22),('Wifi','绿由器',2.43),('Open','合不龙嘴',2.36),('DJ','动磁哒磁',2.49),('RabbitTwo','蓝波兔',2.08),('Goodbye','菇得拜',2.42),('Relax','放青松',2.30),('SoEasy','蓝不岛',2.26),('Okk','没柿哒',2.40),('Welcome','福来',2.45)]
# Source poster order is a clear editable artistic layout, not independently identified live staging.
rootcol=bpy.data.collections.new('R03 · 罗曼101 · 22人终场站位（可编辑）');lightcol=bpy.data.collections.new('R03 · 玩偶追光及审图机位')
entries=[]
for k,cn,target in order:
 d=inventory[k];f=P/d['file'];assert sha(f)==d['sha256']
 source={o['name']:o for o in d['objects']}
 chosen=[]
 for o in source.values():
  if o['type'] not in ('MESH','CURVE','FONT','SURFACE') or not o['render'] or not o['bb']:continue
  bb=o['bb'];extent=max(bb[1][i]-bb[0][i] for i in range(3))
  if extent>15:continue
  cols=' '.join(o['collections']).lower()
  if any(x in cols for x in ('preview studio','review cameras and lights','neutral studio','摄影棚','核对棚景','studio | cameras','studio / 展示','比较机位')):continue
  chosen.append(o['name'])
 parents=set()
 for n in chosen:
  p=source[n]['parent']
  while p and p in source and p not in parents:parents.add(p);p=source[p]['parent']
 names=tuple(chosen); print('IMPORTING',k,len(chosen),flush=True); col=bpy.data.collections.new(f'R03 · {len(entries)+1:02d} {cn} / {k}');rootcol.children.link(col)
 with bpy.data.libraries.load(str(f),link=False) as (df,dt):
  assert set(names)<=set(df.objects);dt.objects=list(names)
 imported={n:o for n,o in zip(names,dt.objects)}
 assert all(imported.values())
 for n,o in imported.items():
  col.objects.link(o);o.name=f'R03 | {k} | {n}';o.parent=None;o.matrix_basis=Matrix(source[n]['matrix'])
  if o.type=='CURVE' and len(o.data.splines)>100:
   o.hide_viewport=True # actual render pile remains enabled
  if o.type in ('MESH','CURVE','FONT','SURFACE'):o.hide_render=False
 meshes=[imported[n] for n in chosen if imported[n].type=='MESH'];assert meshes
 source_mesh=[source[n] for n in chosen if source[n]['type']=='MESH'];lo=Vector([min(o['bb'][0][i] for o in source_mesh) for i in range(3)]);hi=Vector([max(o['bb'][1][i] for o in source_mesh) for i in range(3)])
 h=hi.z-lo.z;scale=target/h;w=(hi.x-lo.x)*scale
 nroot=bpy.data.objects.new(f'R03 | {cn} | 站位、旋转和统一缩放',None);col.objects.link(nroot);nroot.empty_display_type='PLAIN_AXES';nroot.empty_display_size=.25
 for n,o in imported.items():
  o.parent=nroot;o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_basis=Matrix(source[n]['matrix'])
 entries.append({'key':k,'name':cn,'file':str(f.relative_to(P)),'sha256':d['sha256'],'root':nroot,'meshes':meshes,'geom':len(chosen),'parents':len(parents),'source_box':(lo,hi),'scale':scale,'width':w,'target_height':target,'collection':col,'source_meshes':source_mesh})
 print('APPEND',k,len(chosen),w,target,flush=True)
# Single row with equal clear spacing; actual 70m curved stage surface support.
gap=.50;total=sum(e['width'] for e in entries)+gap*(len(entries)-1);x=-total/2;y=-4.5;placements=[]
for e in entries:
 lo,hi=e['source_box'];s=e['scale'];xc=x+e['width']/2; x+=e['width']+gap
 # Feet plane follows top surface without changing suit dimensions. Sample center and either sole footprint side.
 feet=[o for o in e['source_meshes'] if any(t in o['name'].lower() for t in ('foot','shoe','boot','toe','sole','脚','鞋','靴','腿'))]
 fpts=[]
 for o in feet:
  a,b=[Vector(v) for v in o['bb']]
  if a.z<=lo.z+max(.09,(hi.z-lo.z)*.065):
   fpts.append((((a.x+b.x)/2-(lo.x+hi.x)/2)*s+xc,((a.y+b.y)/2-(lo.y+hi.y)/2)*s+y))
 if not fpts:fpts=[(xc-.22,y),(xc+.22,y)]
 zs=[height(px,py) for px,py in fpts];assert all(v is not None for v in zs),(e['key'],fpts)
 z=max(zs)+.015
 tx=Vector((xc-s*(lo.x+hi.x)/2,y-s*(lo.y+hi.y)/2,z-s*lo.z));e['root'].matrix_basis=Matrix.Translation(tx)@Matrix.Scale(s,4)
 a,b=lo*s+tx,hi*s+tx
 placements.append({'key':e['key'],'name':e['name'],'source':e['file'],'source_sha256':e['sha256'],'geometry_objects':e['geom'],'parent_objects':e['parents'],'normalized_height':e['target_height'],'uniform_scale':s,'x':xc,'y':y,'z':z,'foot_support_min':min(zs),'foot_support_max':max(zs),'support_variation':max(zs)-min(zs),'world_bounds':[list(a),list(b)]})
 print('POSITION',e['name'],round(xc,2),round(z,2),'foot support variation',round(max(zs)-min(zs),3),flush=True)
for a,b in zip(placements,placements[1:]):assert b['world_bounds'][0][0]-a['world_bounds'][1][0]>.45
print('LINK ALL COLLECTIONS',flush=True)
for ss in scenes:ss.collection.children.link(rootcol);ss.collection.children.link(lightcol)
bpy.context.view_layer.update();print('LINKED',flush=True)
for e,p in zip(entries,placements):
 a,b=worldbbox(e['meshes']); assert (a-Vector(p['world_bounds'][0])).length<.08 and (b-Vector(p['world_bounds'][1])).length<.08,(e['key'],list(a),list(b),p['world_bounds'])
def look(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,loc,target,energy,color,angle,blend=.42):
 d=bpy.data.lights.new(name,'SPOT');d.energy=energy;d.color=color;d.spot_size=math.radians(angle);d.spot_blend=blend;d.shadow_soft_size=.45;o=bpy.data.objects.new(name,d);lightcol.objects.link(o);o.location=loc;look(o,target);return o
def area(name,loc,target,energy,color,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.color=color;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);lightcol.objects.link(o);o.location=loc;look(o,target);return o
# Stage-wide front-neutral key, rose side/back wash. One paired spotlight for every adjacent pair, not a fake unverified per-fixture reconstruction.
for i in range(0,len(placements),2):
 a,b=placements[i:i+2];xc=(a['x']+b['x'])/2;z=(a['z']+b['z'])/2
 l=lamp(f'R03 · 双角色追光 {i//2+1:02d}',(xc,y-9.5,z+8.5),(xc,y,z+1.3),3200,(1.0,.80,.86),29)
 # authored keyframes synchronized to R02's short demo cue, not original soundtrack
 for frame,energy,col in [(1,1400,(.59,.78,1.)),(60,2100,(.76,.86,1.)),(80,3100,(1.,.76,.86)),(165,3650,(1.,.84,.90)),(250,3300,(1.,.83,.90))]:
  l.data.energy=energy;l.data.color=col;l.data.keyframe_insert(data_path='energy',frame=frame);l.data.keyframe_insert(data_path='color',frame=frame)
 area(f'R03 · 粉白轮廓 {i//2+1:02d}',(xc,y+2.5,z+4.5),(xc,y,z+1.1),670,(1.,.23,.58),4.5)
def cam(name,location,aim,lens=45,orth=None):
 d=bpy.data.cameras.new(name);d.lens=lens;d.clip_end=1800
 if orth:d.type='ORTHO';d.ortho_scale=orth
 o=bpy.data.objects.new(name,d);lightcol.objects.link(o);o.location=location;look(o,aim);return o
hero=cam('R03 · 终场正面 · 全22只与大屏',(0,-66,17),(0,0,13.8),35)
line=cam('R03 · 全员站位近景',(0,-39,13),(0,y,7.2),32)
wide=cam('R03 · 场馆中控与舞台',(-60,-112,31),(0,-35,13),29)
for i,(center,cn) in enumerate([(-total*.27,'左组'),(total*.27,'右组')]):
 cam('R03 · '+cn+'近景',(center,-19,10),(center,y,7.3),48)
# Private source media not packed. A silent editable sound placeholder has explicitly named replacement channel.
audio=P/'REPLACE_WITH_AUTHORIZED_LIGHTNING_AUDIO.wav'
with wave.open(str(audio),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(48000);f.writeframes(b'\0\0'*int(48000*250/24))
edit=bpy.data.scenes.new('R03 · 闪电视听时间轴（需授权音轨）');edit.frame_start=1;edit.frame_end=250;edit.render.fps=24
edit.render.resolution_x=3840;edit.render.resolution_y=2160;edit.render.resolution_percentage=100
seq=edit.sequence_editor_create()
v=seq.strips.new_scene('4K舞台画面',scenes[1],channel=1,frame_start=1)
snd=seq.strips.new_sound('替换为已授权的《闪电》现场音频',str(audio),channel=2,frame_start=1)
snd.sound.pack();snd.sound.filepath='//REPLACE_WITH_AUTHORIZED_LIGHTNING_AUDIO.wav'
edit['Audio status']='Silent editable placeholder only; provide authorized MP3/WAV/live video, then replace sound strip and align actual cues.'
for s in scenes:
 s.camera=hero;s['R03 lineup']='22 individual models; poster order adapted for single-row staging. Exact physical performer order and scale not established.'
 s['R03 screen status']='R02 reconstructed VJ and independent IMAG slots; private authorized original media can be linked, not distributed.'
 s['R03 audio timeline']=edit.name
 s.timeline_markers.new('R03 终场 · 22只站位',frame=80)
# Preserve original stage geometry, original screen and FOH material slots and R02 confetti in both scenes.
assert len(placements)==22 and all(len(e['meshes'])>0 for e in entries)
external=[(i.name,i.filepath) for i in bpy.data.images if i.source in ('FILE','MOVIE','SEQUENCE') and not i.packed_file];assert not external,external
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
qa={'base_sha256':sha(base),'output_sha256':sha(output),'status':'editable lineup candidate, source-based show look not original concert master','roster_count':len(placements),'row_width':total,'gap':gap,'placements':placements,'deck_support':'cast rays onto original deck; placed sole plane above highest sampled support; no skin deformation','original_geometry_intact':True,'scene_names':[s.name for s in bpy.data.scenes],'original_media_embedded':False,'audio':'silent replaceable timeline strip only; actual authorized audio needed','sound_placeholder_packed':bool(snd.sound.packed_file),'screens':'R02 original reconstruction VJ; independently replaceable FOH / left/right IMAG nodes','references':['https://www.bilibili.com/video/BV1wd8x6dEGc/?p=19','https://www.bilibili.com/video/BV1geta67Eej/?p=36','https://www.sina.cn/news/detail/5251697153671887.html']}
(P/'R03-Lineup-QA.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2));print('QA',len(placements),total,qa['output_sha256'],flush=True)
