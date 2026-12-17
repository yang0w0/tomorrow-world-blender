import bpy as b,sys,json,shutil
from pathlib import Path
from mathutils import Vector,Quaternion
D=Path(__file__).parent;sys.path.insert(0,str(D))
import coaster08 as C
from math import pi,cos,sin
# Colours in linear RGB. One paint across the three carrier faces.
paint=(1,.535,.076);lip=(1,.66,.12);end=(.96,.249,.014);under=(.38,.049,.005);ink=(.019,.007,.006)
def block(p,n,x0,x1,y0,y1,z0,z1,c):
 o=C.box(n,p,((x0+x1)/2,-(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),c,.24,.004)
 for col in (under,end,lip):o.data.materials.append(C.material(col,.049))
 o.data.update()
 for f in o.data.polygons:
  f.material_index=1 if f.normal.z<-.9 else 3 if f.normal.z>.9 else 2 if abs(f.normal.x)>.9 else 0
 return o
def outline(t):
 if t=='D':return [(0,1),(-.79,0),(0,-1),(.79,0)]
 if t=='H':return [(sin(i*pi/48)**3,(13*cos(i*pi/48)-5*cos(i*pi/24)-2*cos(3*i*pi/48)-cos(i*pi/12)+2.54)/14.46) for i in range(96)][::-1]
 # Draw one half with Bezier arcs. One cutout includes the stem.
 pts=[(0,1)]
 def arc(p,q,r):
  a=pts[-1]
  for j in range(1,17):
   u=j/16;v=1-u;pts.append(tuple(v**3*a[k]+3*u*v*v*p[k]+3*u*u*v*q[k]+u**3*r[k] for k in (0,1)))
 if t=='C':
  arc((-.38,1),(-.51,.61),(-.32,.27))
  arc((-1.25,.49),(-1.13,-.93),(-.12,-.41))
 else:
  arc((-.22,.69),(-.89,.29),(-.87,-.1))
  arc((-.87,-.53),(-.46,-.65),(-.12,-.41))
 arc((-.115,-.6),(-.19,-.77),(-.34,-.9))
 pts.append((-.34,-.96))
 return pts+[(-x,z) for x,z in pts[:0:-1]]
def emblem(g,t,x,z,j):
 a=C.empty(g.name+' · '+str(j)+' '+t,g,(x,0,z));a['suit']=t;a['order']=j
 scale={'C':.116,'S':.119,'D':.114,'H':.108}[t]
 for label,d0,d1,k,c in [('琥珀侧壁',0,.026,1.12,under),('金黄窄边',.026,.036,1.145,lip),('深棕黑面',.036,.043,1,ink)]:
  o=C.plate(label,a,0,-(d0+d1)/2,0,[(u*scale*k,h*scale*k) for u,h in outline(t)],c,d1-d0,.0016)
  o.data.update()
  assert o.data.polygons[0].normal.y<-.9
def panel(side):
 g=b.data.objects['内侧饰板' if side==1 else '观众侧饰板']
 b.data.batch_remove(ids=list(g.children_recursive))
 # Coordinates go from nose to tail. Both sides use the same vehicle datum.
 g.location=(0,.77*side,.30);g.rotation_euler.z=pi if side>0 else 0
 def slab(p,n,u,v,*args):
  return block(p,n,*((u,v) if side>0 else (-v,-u)),*args)
 slab(g,'腰梁背板',-1.20,1.20,0,.072,-.205,.215,end)
 slab(g,'上沿通肩',-1.145,1.145,-.05,.105,.215,.30,paint)
 slab(g,'上沿前阶',-1.20,-1.145,-.05,0,.13,.215,paint)
 slab(g,'上沿后阶',1.145,1.20,-.05,0,.13,.215,paint)
 slab(g,'前角上沿',-1.145,-.91,.072,.131,.181,.215,paint)
 slab(g,'尾角上沿',.91,1.145,.072,.092,.141,.215,paint)
 slab(g,'下缘深橙退层',-.91,.91,.072,.163,-.167,-.085,under)
 slab(g,'下缘亮橙托边',-1.06,1.24,.072,.192,-.232,-.167,paint)
 slab(g,'托边尾阶',1.24,1.34,.01,.141,-.232,-.171,paint)
 for label,u,v,y,z,h,items in [
 ('前角梅花',-1.215,-.91,.152,.030,.302,[(1,'C',-1.056,-.004)]),
 ('中段四花色',-.91,.91,.248,.065,.300,[(2,'H',-.635,.006),(3,'S',-.232,.001),(4,'D',.362,0),(5,'C',.713,-.003)]),
 ('尾角红心',.91,1.245,.092,-.013,.308,[(6,'H',1.111,-.006)])]:
  a=C.empty(g.name+' · '+label,g,(0,-y,z))
  a['安装面外距']=.77+y
  slab(a,'载板 '+label,u,v,.072-y,0,-h/2,h/2,paint)
  for j,t,x,dz in items:emblem(a,t,x*side,dz,j)
 # Rear nose of the inset block under the projecting panel.
 slab(g,'尾角回折',1.20,1.245,-.05,.072,-.171,.13,end)
def camera(s):
 o=b.data.objects.new('12 · 花色近景',b.data.cameras.new('F6 局部'));s.collection.objects.link(o);o.parent=b.data.objects['车辆']
 o.data.type='ORTHO';o.data.clip_start=2.45;o.data.ortho_scale=3.80
 v=Vector((.46,1,-.47));q=(-v).to_track_quat('-Z','Y')@Quaternion((0,0,1),-.11)
 o.rotation_euler=q.to_euler();o.location=Vector((0,1.018,1.035))+v*3.4+q@Vector((-.191,-.370,0))
 return o
