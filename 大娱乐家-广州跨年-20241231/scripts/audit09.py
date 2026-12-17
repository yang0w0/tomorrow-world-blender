from pathlib import Path
import bpy as b,csv,json
from mathutils import Vector
from mathutils.geometry import intersect_point_line
from mathutils.kdtree import KDTree
D=Path(__file__).parent.parent/'build';D.mkdir(exist_ok=True)
s=b.context.scene
rig=s.frame_end==480
def obj(n):return b.data.objects[n]
s.frame_set(1 if rig else 27)
def rails(p):
 result=[]
 for o in obj(p).children:
  if o.name.startswith('钢轨'):
   pts=[o.matrix_world@pt.co.xyz for pt in o.data.splines[0].points]
   closed=p in ('环场轨道','外拱环')
   assert ((pts[0]-pts[-1]).length<.0001) == closed
   if not closed:
    result.append((None,pts))
    continue
   kd=KDTree(len(pts)-1)
   for j,v in enumerate(pts[:-1]):kd.insert(v,j)
   kd.balance();result.append((kd,pts[:-1]))
 assert len(result)==2
 return result
lower=rails('环场轨道');upper=sum([rails(n) for n in ('外拱环','长回弯','短回弯')],[])
def nearest(p,paths):
 d=1e9
 for kd,pts in paths:
  _,j,_=kd.find(p)
  for h in (j-1,j):
   x=pts[h];y=pts[(h+1)%len(pts)]
   _,a=intersect_point_line(p,x,y)
   d=min(d,(p-x.lerp(y,max(0,min(a,1)))).length)
 return d
for j in range(0,6,2):
 a,h=upper[j][1],upper[j+1][1]
 assert max(abs((x-y).length-1.12) for x,y in zip(a,h))<.0001
 print('end distance',j,(a[0]-a[-1]).length)
print('min distance upper-lower',min(nearest(p,lower) for kd,pts in upper for p in pts))
tests=[];loops=[]
springs=[o for o in obj('车辆').children if o.name.startswith(('随动减振器','轴梁连杆'))]
assert len(springs)==8
for f in (range(1,481) if rig else [27,48]):
 s.frame_set(f)
 for g in obj('车辆').children:
  if not g.name.startswith('轮架'):continue
  for o in g.children:
   if not o.name.startswith(('走行轮','侧导轮')):continue
   a=o.data.splines[0].points
   origin=o.matrix_world@((a[0].co.xyz+a[1].co.xyz)*.5)
   delta=nearest(origin,lower)-.068-o.data.bevel_depth
   tests.append([f,g.name,o.name,round(delta,7)])
 for arm in springs:
  target=arm.constraints[0].target
  loops.append(((arm.matrix_world@Vector((0,1,0)))-target.matrix_world.translation).length)
with (D/('全周间隙.csv' if rig else '演出位间隙.csv')).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows([['帧','轮架','轮组','中心到轨心减两半径'],*tests])
print('joints',min(loops),max(loops))
assert max(loops)<.0001
for name in ['走行轮','侧导轮']:
 a=[r[-1] for r in tests if r[2].startswith(name)];print(name,len(a),min(a),max(a));assert len(a)==(1920 if rig else 8)
print('objects',len(s.objects))
