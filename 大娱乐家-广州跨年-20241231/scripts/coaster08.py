from pathlib import Path
from mathutils import Matrix
from bisect import bisect_right
import bpy as b,json,math as m,shutil,sys
from mathutils import Vector
D=Path(__file__).resolve().parent;P=D.parent/'build'/'parts';P.mkdir(exist_ok=True,parents=True)
old=D.parent/'coaster'/'parts'
pi=m.pi;cos=m.cos;sin=m.sin
red=(1,.009,.015);rose=(1,.022,.23);gold=(1,.32,.025);ivory=(1,.79,.56);iron=(.026,.019,.038);steel=(.18,.14,.17)
def material(c,power=0,metal=.1):
 key=(c,power,metal)
 if key not in mats:
  a=b.data.materials.new('表面 '+str(len(mats)));a.use_nodes=True;a.diffuse_color=(*c,1)
  bs=next(v for v in a.node_tree.nodes if v.type=='BSDF_PRINCIPLED')
  for k,x in [('Base Color',(*c,1)),('Roughness',.31),('Metallic',metal),('Emission Color',(*c,1)),('Emission Strength',power)]:bs.inputs[k].default_value=x
  mats[key]=a
 return mats[key]
def add(n,data,p,l,c=None,e=0):
 o=b.data.objects.new(n,data);col.objects.link(o);o.parent=p;o.location=l
 if c:o.data.materials.append(material(c,e))
 return o
def mesh(n,p,l,v,f,c,e=0,r=0):
 d=b.data.meshes.new(n);d.from_pydata(v,[],f);o=add(n,d,p,l,c,e)
 if r:
  mod=o.modifiers.new('边缘高光','BEVEL');mod.width=r;mod.segments=3
 return o
def box(n,p,l,size,c,e=0,r=.02):
 x,y,z=[w/2 for w in size]
 return mesh(n,p,l,[(i*x,j*y,k*z) for k in (-1,1) for j in (-1,1) for i in (-1,1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],c,e,r)
def tube(n,p,lines,w,c,e=0):
 d=b.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=w;d.bevel_resolution=2;d.use_fill_caps=True
 for line in lines:
  a=d.splines.new('POLY');a.points.add(len(line)-1)
  for pt,x in zip(a.points,line):pt.co=(*x,1)
 return add(n,d,p,(0,0,0),c,e)
def remove(o):
 for a in list(o.children_recursive)[::-1]:b.data.objects.remove(a,do_unlink=True)
def setkey(o,k,f,x):
 setattr(o,k,x);o.keyframe_insert(data_path=k,frame=f)
honey=(1,.345,.009);orange=(.83,.162,.006);sun=(1,.52,.032);trim=(.99,.56,.11)
wine=(.24,.009,.011);enamel=(.685,.018,.014);black=(.008,.005,.009);rubber=(.021,.018,.022);chrome=(.45,.37,.295)
Z=Vector((0,0,1))
def empty(name,p,l=(0,0,0)):
 o=add(name,None,p,l);o.empty_display_size=.1;return o
def pin(n,p,a,z,r,c,e=0):
 return tube(n,p,[[a,z]],r,c,e)
def bolt(p,l,d,r=.022):
 a=Vector(l);v=Vector(d)
 pin('垫圈',p,a,a+v*.005,r*1.38,steel)
 pin('锁帽',p,a+v*.005,a+v*.018,r,chrome)
def ring(n,p,x,axis,r,w,c,e=0):
 axis=Vector(axis).normalized();u=axis.orthogonal().normalized();v=axis.cross(u)
 return tube(n,p,[[Vector(x)+r*(cos(i*pi/24)*u+sin(i*pi/24)*v) for i in range(49)]],w,c,e)
def plate(n,p,x,y,z,pts,c,depth=.02,bevel=.005):
 a=len(pts);verts=[(u,v,h) for v in [-depth/2,depth/2] for u,h in pts]
 faces=[tuple(range(a)),tuple(reversed(range(a,2*a)))]+[(i,i+a,(i+1)%a+a,(i+1)%a) for i in range(a)]
 return mesh(n,p,(x,y,z),verts,faces,c,.028,bevel)
def icon(p,x,y,z,w,typ,c):
 if c==black:
  icon(p,x,y+.014,z,w*1.14,typ,trim)
 if typ=='D':pts=[(0,1.12),(-.79,0),(0,-1.12),(.79,0)]
 if typ in ['H','S']:
  pts=[(sin(i*pi/32)**3,(13*cos(i*pi/32)-5*cos(i*pi/16)-2*cos(3*i*pi/32)-cos(i*pi/8)+2)/16) for i in range(64)][::-1]
  if typ=='S':pts=[(-a,-d+.13) for a,d in pts]
 if typ=='C':
  for a,h in [(0,.49),(-.495,-.2),(.495,-.2)]:pin('梅花瓣',p,(x+w*a,y-.012,z+w*h),(x+w*a,y+.012,z+w*h),w*.52,c)
 else:plate('花色 '+typ,p,x,y,z,[(a*w,h*w) for a,h in pts],c)
 if typ in ['S','C']:plate('花色柄',p,x,y,z,[(a*w,h*w) for a,h in [(-.12,.12),(-.19,-.74),(-.5,-1),(.5,-1),(.19,-.74),(.12,.12)]],c)
exec((D/'shell06.inc').read_text('utf8'))
def cabin(p):
 q=empty('金色车体',p,(0,0,.67))
 box('车底托盘',q,(0,0,0),(2.37,1.59,.119),orange,.11,.031)
 box('隔振层',q,(0,0,.079),(2.31,1.52,.045),black)
 box('座舱地板',q,(0,0,.157),(2.27,1.54,.14),honey,.1,.025)
 for side in [-1,1]:
  g=empty('观众侧饰板' if side<0 else '内侧饰板',q,(0,side*.796,.30));g.rotation_euler.z=0 if side==-1 else pi
  box('裙板',g,(0,0,0),(2.49,.143,.405),orange,.12,.026)
  box('压边金框',g,(0,-.083,0),(1.99,.046,.379),trim,.09,.021)
  box('嵌板暗槽',g,(0,-.111,0),(1.965,.018,.352),wine,.02,.013)
  box('搪瓷面板',g,(0,-.129,0),(1.946,.032,.342),honey,.2,.011)
  # Local +X is right when looking at each panel from outside.
  for j,t in enumerate('HCDSHC' if side<0 else 'CHSDCH'):
   edge=j in (0,5)
   badge=empty(g.name+str(j+1)+'-' +t,g,((j-2.5)*(.46 if edge else .49),-.172,0))
   badge['suit']=t
   icon(badge,0,0,0,.119 if edge else .13,t,black)
  for j in [-1,1]:
   box('外角护块',g,(j*1.15,-.05,0),(.304,.19,.374),sun,.13,.018)
  box('座舱腰线',g,(0,.018,.25),(2.4,.116,.10),sun,.23,.016)
  pin('底边反光条',g,(-1.14,-.071,-.231),(1.14,-.071,-.231),.012,ivory,2.1)
 shell(q)
 box('皮革座基',q,(-.24,0,.336),(.96,1.14,.218),rubber,0,.082)
 box('坐垫滚边',q,(-.24,0,.447),(.94,1.115,.027),gold,.09,.012)
 box('鞍座软垫',q,(-.24,0,.516),(.94,1.1,.134),black,.012,.064)
 box('座背',q,(-.669,0,.683),(.155,1.01,.41),rubber,.02,.083).rotation_euler.y=-.127
 for j in range(-3,4):
  box('鞍座缝片',q,(-.24,j*.142,.58),(.827,.138,.049),rubber,.014,.024)
 for y in [-.418,.418]:
  pin('护栏基座',q,(.528,y,.218),(.528,y,.438),.074,chrome)
  ring('限位环',q,(.528,y,.431),Z,.064,.013,black)
 tube('弯管扶手',q,[[(.528,-.418,.4)]+[(.528,-.298-.12*cos(i*pi/24),1.12+.12*sin(i*pi/24)) for i in range(13)]+[(.528,.298+.12*sin(i*pi/24),1.12+.12*cos(i*pi/24)) for i in range(13)]+[(.528,.418,.4)]],.039,trim,.17)
 pin('握把',q,(.528,-.246,1.24),(.528,.246,1.24),.048,rubber)
 for y in [-.49,0,.49]:box('底纵梁',p,(0,y,.536),(2.36,.085,.15),iron,.07)
 for i in range(-3,4):box('承载横档',p,(i*.335,0,.573),(.053,1.49,.063),steel,.06,.009)
 for k in [-1,1]:
  tube('底盘线束',p,[[(-.96+j*.08,k*(.36+.014*i),.49-.107*sin(j*pi/24)-i*.012) for j in range(25)] for i in range(3)],.009,black,.023)
 for sign in [-1,1]:
  x=sign*.79
  box('轴梁',p,(x,0,.466),(.156,1.49,.124),orange,.12)
  for side in [-1,1]:
   mount=Vector((x+sign*.345,side*.775,.636))
   frame=b.data.objects['轮架'+str(sign)+str(side)]
   end=empty('弹簧下耳',frame,(0,side*.206,.256))
   spring=empty('随动减振器',p,mount)
   stretch(spring,end)
   A=Vector((0,0,0));B=Vector((0,1,0));v=B-A;u=Vector((1,0,0));w=Z
   pin('减振杆',spring,A,B,.026,chrome,.08)
   tube('螺旋弹簧',spring,[[A+v*(.155+.685*j/216)+.044*(cos(j*pi/12)*u+sin(j*pi/12)*w) for j in range(217)]],.009,trim,.09)
   for k in [.135,.85]:
    pin('弹簧托圈',spring,A+k*v,A+(k+.03)*v,.059,steel,.11)
   for host,loc in [(p,mount),(end,A)]:
    pin('关节座',host,loc-Vector((0,.042,0)),loc+Vector((0,.042,0)),.055,orange,.18)
    bolt(host,loc+Vector((0,side*.04,0)),(0,side,0),.029)
   box('上铰耳',p,(mount.x,side*.732,.64),(.132,.13,.104),orange,.06)
   axle=empty('轴梁连杆',p,(x,side*.56,.47))
   stretch(axle,empty('轴承接口',frame,(0,0,.336)))
   pin('可调短轴',axle,(0,0,0),(0,1,0),.065,steel,.12)
   pin('内撑',p,(x,side*.61,.45),(x-sign*.34,side*.56,.655),.035,honey,.08)
def stretch(a,end):
 c=a.constraints.new('STRETCH_TO');c.target=end;c.rest_length=1;c.volume='NO_VOLUME'
def bogie(p,i,k):
 a=empty('轮架'+str(i)+str(k),p)
 box('轴箱',a,(0,k*.113,.299),(.196,.056,.304),orange,.17)
 for side in [-1,1]:
  box('防脱夹臂',a,(side*.105,k*.209,.071),(.041,.045,.39),orange,.095,.008)
  for z in [.212,-.06]:bolt(a,(side*.105,k*.232,z),(0,k,0),.018)
 box('夹臂托底',a,(0,k*.209,-.115),(.246,.046,.033),orange,.09,.007)
 box('夹臂连接',a,(0,k*.182,.248),(.242,.112,.055),orange,.1,.01)
 pin('减振柱',a,(0,0,.24),(0,0,.35),.056,chrome)
 pin('主轴',a,(0,-.159,.196),(0,.159,.196),.044,steel)
 pin('走行轮',a,(0,-.076,.196),(0,.076,.196),.128,rubber)
 for side in [-1,1]:
  pin('轮芯',a,(0,.075*side,.196),(0,.088*side,.196),.091,honey,.12)
  ring('辋',a,(0,.083*side,.196),(0,1,0),.096,.009,chrome)
 hub=empty('旋转辐板',a,(0,0,.196))
 tube('轮芯开孔',hub,[[(.066*cos(j*pi/3),side*.088,.066*sin(j*pi/3)),(.066*cos(j*pi/3),side*.092,.066*sin(j*pi/3))] for side in (-1,1) for j in range(6)],.011,black)
 bolt(a,(0,k*.159,.196),(0,k,0),.036)
 box('导向支板',a,(0,k*.215,.139),(.13,.24,.045),orange,.13)
 pin('导轮销',a,(0,k*.157,-.081),(0,k*.157,.124),.027,chrome)
 pin('侧导轮',a,(0,k*.157,-.052),(0,k*.157,.053),.087,rubber)
 bolt(a,(0,k*.157,.161),Z,.022)
 return a
sys.path.insert(0,str(D))
from shape08 import sample
def raw(t,up):
 if up:return Vector(sample(up-1,t))
 a=t*2*pi
 u=(sin(a)**4+cos(a)**4)**(-.25)
 return Vector((14.27*sin(a)*u,-9.84*cos(a)*u,1.18-.38*cos(a)+.49*sin(3*a+.90)+.22*cos(2*a-.45)))
class Track:
 def __init__(self,up):
  self.up=up;self.N=4096;self.dist=[0]
  for i in range(self.N):self.dist.append(self.dist[-1]+(raw(i/self.N,up)-raw((i+1)/self.N,up)).length)
  self.L=self.dist[-1]
 def pt(self,d):
  if self.up>1 and d<=0:return raw(0,self.up)
  if self.up>1 and d>=self.L:return raw(1,self.up)
  u=d%self.L;i=bisect_right(self.dist,u)-1
  return raw((i+(u-self.dist[i])/(self.dist[i+1]-self.dist[i]))/self.N,self.up)
 def axes(self,d):
  x=(self.pt(d+.015)-self.pt(d-.015)).normalized();y=Z.cross(x).normalized()
  return x,y,x.cross(y)
 def rail(self,d,k):return self.pt(d)+self.axes(d)[1]*.56*k
T=Track(False)
exec((D/'tracks08.inc').read_text('utf8'))
def orient(t,d):return Matrix(t.axes(d)).transposed().to_quaternion()
def keycar(p,wheels,f,d):
 s.frame_set(f);x,y,z=T.axes(d)
 mat=Matrix((x,y,z)).transposed();q=mat.to_quaternion()
 p.rotation_mode='QUATERNION'
 if q.dot(p.rotation_quaternion)<0:q.negate()
 center=T.pt(d);setkey(p,'location',f,center);setkey(p,'rotation_quaternion',f,q)
 for i,k,a in wheels:
  dd=d+.79*i
  for it in range(4):
   delta=.79*i-(T.rail(dd,k)-center).dot(x)
   dd+=delta/max(.4,(T.rail(dd+.01,k)-T.rail(dd-.01,k)).dot(x)*50)
  setkey(a,'location',f,mat.transposed()@(T.rail(dd,k)-center))
  setkey(a,'rotation_euler',f,(mat.transposed()@Matrix(T.axes(dd)).transposed()).to_euler())
def finish():
 for (c,power,metal),a in mats.items():
  bs=next(v for v in a.node_tree.nodes if v.type=='BSDF_PRINCIPLED')
  if c in [enamel,honey,sun,orange,trim,wine,red]:
   bs.inputs['Coat Weight'].default_value=.38;bs.inputs['Coat Roughness'].default_value=.16;bs.inputs['Roughness'].default_value=.235
  if c in [chrome,steel,iron]:bs.inputs['Metallic'].default_value=.8
  if c in [black,rubber]:bs.inputs['Roughness'].default_value=.56
  if c==rubber:bs.inputs['Sheen Weight'].default_value=.38
  if hasattr(a,'cycles'):a.cycles.emission_sampling='NONE'
def build():
 manifest=json.loads((D.parent/'stage'/'装配.json').read_text('utf8'))
 for idx in [15,16,17]:
  row=manifest[idx-1];name=row[0]
  b.ops.wm.open_mainfile(filepath=str(old/(name+'.blend')),load_ui=False)
  global col,s,mats
  s=b.context.scene;col=b.data.collections[name];mats={}
  p=b.data.objects[name[3:]];remove(p)
  b.context.preferences.edit.keyframe_new_interpolation_type='CONSTANT'
  b.context.preferences.filepaths.save_version=0
  if idx==17:
   wheels=[(i,k,bogie(p,i,k)) for i in [-1,1] for k in [-1,1]];cabin(p)
   for f,d in [(27,-3.2),(48,T.L*.5)]:keycar(p,wheels,f,d)
  elif idx==15:tracks(p,T)
  else:
   global sky
   sky=[Track(k) for k in (1,2,3)]
   for t,title in zip(sky,['外拱环','长回弯','短回弯']):
    root=empty(title,p);root['参考']='C01 / A02 / A06 / B05'
    tracks(root,t)
  if idx==17:
   import panels09
   panels09.C=sys.modules[__name__]
   for side in (1,-1):panels09.panel(side)
  finish();s.frame_set(27);b.context.view_layer.update()
  row[2]=len(col.objects);b.data.orphans_purge(do_recursive=True)
  for area in b.context.screen.areas:
   if area.type=='VIEW_3D':
    v=area.spaces.active;v.overlay.show_overlays=False;v.shading.color_type='MATERIAL';v.shading.show_cavity=True
    r=v.region_3d;r.view_location=p.location+Vector((0,0,.87 if idx==17 else (6 if idx==16 else 1)));r.view_distance={15:37,16:25,17:4.6}[idx];r.view_rotation=Vector((.52,1,-.32)).to_track_quat('-Z','Y')
  b.ops.wm.save_as_mainfile(filepath=str(P/(name+'.blend')),compress=True)
 (P/'装配.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':build()
