import bpy, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
assert 'Stage_R01_audit' in bpy.context.scene
src=bpy.data.filepath
root=bpy.data.objects['中控台 · 整体移动']
shells={s:bpy.data.objects['抛物面天线 / 搪瓷.'+s] for s in ('003','004','005','006')}
delta=Vector((2.28,-4.58,0))
def group(me):
 ed=[[] for _ in me.vertices]
 for e in me.edges:
  i,j=e.vertices;ed[i].append(j);ed[j].append(i)
 seen=set()
 for i in range(len(ed)):
  if i in seen:continue
  q=[i];seen.add(i)
  for j in q:
   for a in ed[j]:
    if a not in seen:q.append(a);seen.add(a)
  yield q
bvhs={s:BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons]) for s,o in shells.items()}
mid={'消光黑':{2},'酒红构件':{3},'银铝':{60,61},'阳极铝':{12,13,14}}
moved={}
all_support=[]
for o in root.children:
 if o.type!='MESH' or not o.name.startswith('信号塔群 · 桁架与灯罩 / '):continue
 mat=o.name.rsplit(' / ',1)[-1]
 if mat not in ('亮粉金属','搪瓷',*mid):continue
 if o.data.users>1:o.data=o.data.copy()
 old=o.matrix_world;inv=old.inverted()
 for i,qs in enumerate(group(o.data)):
  ps=[old@o.data.vertices[x].co for x in qs]
  if mat in mid:
   if i not in mid[mat]:continue
   # All seven identified components are the dish joint, stand, braces and stalk.
   cc=sum(ps,Vector())/len(ps)
   assert -16.1<cc.x<-13.5 and -74<cc.y<-70.8 and 0<cc.z<5.5,(o.name,i,cc)
   all_support.append((mat,i,len(qs)))
  else:
   if len(qs) not in (10,16):continue
   cc=sum(ps,Vector())/len(ps)
   if not (-16.8<cc.x<-12.55 and -74.5<cc.y<-70.2 and .8<cc.z<6.12):continue
   ds={s:tree.find_nearest(cc)[3] for s,tree in bvhs.items()}
   if not (ds['005']<.19 and ds['005']+.035<min(ds[k] for k in ('003','004','006'))):continue
  for idx,p in zip(qs,ps):o.data.vertices[idx].co=inv@(p+delta)
  vals=moved.setdefault(o.name,[0,0])
  vals[0]+=1;vals[1]+=len(qs)
 o.data.update()
for mat in ('搪瓷','樱粉'):
 o=bpy.data.objects[f'抛物面天线 / {mat}.005'];w=o.matrix_world.copy();w.translation+=delta;o.matrix_world=w
 moved[o.name]=[1,len(o.data.vertices)]
assert len(all_support)==7,all_support
assert moved['信号塔群 · 桁架与灯罩 / 亮粉金属'][0]>100,moved
assert moved['信号塔群 · 桁架与灯罩 / 搪瓷'][0]>70,moved
bpy.context.view_layer.update()
bpy.context.scene['FOH_Signal_Dish_candidate']='Ground dish .005, rim, bracing and stalk translated jointly; untouched neighboring truss and top dish .006. Two photo angle check, not accepted.'
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert out!=Path(src).resolve()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('FOH_SIGNAL_CANDIDATE',json.dumps(moved,ensure_ascii=False),all_support)
