import csv
apricot=(1,.49,.055);ochre=(.45,.052,.002);saffron=(.89,.174,.008);amber=(.725,.096,.004)
sections=[]
def layer(parent,label,sg,z0,z1,rows,contact,source):
 # y boundaries are measured outwards from the centreline. No internal walls.
 lanes=[];last=0
 for edge,inner,outer in rows:
  assert outer>inner and edge>last
  lanes.append((last,edge,inner,outer));last=edge
 lanes=[(-v,-u,x,y) for u,v,x,y in lanes[::-1]]+lanes
 pts=[]
 for u,v,x,y in lanes:pts.extend([(sg*y,u),(sg*y,v)])
 for u,v,x,y in lanes[::-1]:pts.extend([(sg*x,v),(sg*x,u)])
 if sg<0:pts.reverse()
 a=[]
 for point in pts:
  if not a or point!=a[-1]:a.append(point)
 if a[-1]==a[0]:a.pop()
 def turn(i):
  j=a[i-1];k=a[i];l=a[(i+1)%len(a)]
  return (k[0]-j[0])*(l[1]-k[1])-(k[1]-j[1])*(l[0]-k[0])
 a=[p for i,p in enumerate(a) if abs(turn(i))>1e-8]
 N=len(a)
 verts=[(x,y,z) for z in [0,z1-z0] for x,y in a]
 faces=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)]
 o=mesh(label,parent,(0,0,z0),verts,faces,honey,.055,.003)
 o.data.update()
 for c in [apricot,ochre,saffron,amber]:o.data.materials.append(material(c,.052))
 for face in o.data.polygons:
  n=face.normal;face.material_index=1 if n.z>.9 else 2 if n.z<-.9 else 3 if n.x*sg>.9 else 4 if n.x*sg<-.9 else 0
 assert o.data.polygons[1].normal.z>.99
 area=sum((v-u)*(y-x) for u,v,x,y in lanes)
 assert abs(area-o.data.polygons[1].area)<.0001
 o['整层投影面积']=area;o['接合']=contact;o['参考']=source
 parts.append((label,z0,z1,lanes,contact,source))
 return o
def shell(q):
 global parts
 parts=[]
 f=empty('车头 · 递进阶壳',q);r=empty('车尾 · 双肩阶壳',q)
 # shells share their seating datum at .227 with the floor; the outer shoulders seat on side sills.
 layer(f,'F01 鼻底折边',1,.103,.227,[(.18,1.185,1.674),(.35,1.185,1.481),(.50,1.185,1.352),(.65,1.185,1.23)],'托盘前缘、F02','F6 下沿')
 layer(f,'F02 前角四级回退',1,.227,.50,[(.18,.756,1.674),(.35,.756,1.544),(.50,.756,1.417),(.65,.756,1.294),(.72,.756,1.20)],'F01、地板、侧裙内壁','F6 四级暗底')
 layer(f,'F03 上肩承台',1,.50,.60,[(.18,.756,1.605),(.35,.756,1.504),(.50,.756,1.37),(.65,.756,1.252),(.72,.756,1.175)],'F02、两侧腰梁','F6')
 layer(f,'F04 贯通肩壳',1,.60,.738,[(.18,.756,1.55),(.35,.756,1.474),(.50,.756,1.346),(.65,.756,1.221),(.80,.596,1.094)],'F03、两侧腰梁','F6 / E24')
 layer(f,'F05 斜向收口',1,.738,.876,[(.18,.756,1.42),(.35,.756,1.344),(.50,.756,1.216),(.65,.756,1.091),(.80,.677,.964)],'F04、F06','F6 / E24')
 layer(f,'F06 扶手外侧肩峰',1,.876,1.014,[(.18,.756,1.286),(.35,.756,1.21),(.50,.756,1.082),(.65,.756,.957)],'F05、前肩顶','F6 / E24')
 layer(f,'F07 顶桥',1,1.014,1.102,[(.19,.756,1.12),(.43,.756,1.064),(.56,.756,.933)],'F06、左右心瓣','F6 局部')
 for side in (-1,1):
  box('前肩顶瓣',f,(.899,.334*side,1.15),(.265,.304,.096),honey,.063,.008)
 # front badge follows the terminal face
 h=empty('车头徽章',f,(1.674,0,.359));h.rotation_euler.z=pi/2
 icon(h,0,-.026,0,.219,'D',black);icon(h,0,-.045,0,.164,'D',sun)
 tube('端面折线徽章',h,[[(-.092,-.061,-.080),(.086,-.061,.036),(-.085,-.061,-.024),(.061,-.061,.104)]],.013,black)
 layer(r,'R01 后端底梁',-1,.103,.227,[(.31,1.185,1.318),(.555,1.185,1.44),(.687,1.185,1.278)],'后托盘、尾肩','U21 / W2')
 layer(r,'R02 尾部双凸台',-1,.227,.49,[(.31,.793,1.318),(.555,.793,1.44),(.687,.793,1.278),(.72,.793,1.201)],'R01、座后、角块','U21')
 layer(r,'R03 后挡肩',-1,.49,.60,[(.31,.793,1.318),(.555,.793,1.44),(.687,.793,1.278),(.72,.793,1.201)],'R02、尾徽顶沿','U21')
 layer(r,'R04 后腰台',-1,.60,.726,[(.28,.793,1.244),(.465,.793,1.307),(.62,.793,1.172),(.80,.54,1.055)],'R03、两侧腰梁','U21 / E24')
 for side in (-1,1):
  h=empty('左尾肩' if side<0 else '右尾肩',r);h.scale.y=side
  for label,parent,profile in [
    ('前侧围',f,[(.276,.596,.60,.719),(.376,.596,.719,.738),(.376,.677,.738,.835),(.496,.677,.835,.876),(.496,.88,.876,.98)]),
    ('后侧围',r,[(-.54,-.29,.60,.726),(-.67,-.36,.726,.852),(-.71,-.45,.852,.978),(-.739,-.575,.978,1.104)])]:
   for i,(x0,x1,z0,z1) in enumerate(profile):
    width=.143
    box(label+'过渡 '+str(i+1),parent,((x0+x1)/2,side*.7285,(z0+z1)/2),(x1-x0,width,z1-z0),honey,.047,.003)
  box('座侧连续橙边',q,(-.007,side*.725,.646),(.566,.13,.092),saffron,.04,.005)
  # two individual stair runs rise towards the side walls, leaving the seat recess open
  for i,(y0,y1,x0,x1) in enumerate([(.30,.80,.67,1.101),(.425,.8,.71,.99),(.538,.80,.739,.94)]):
   box('独立尾肩级 '+str(i+1),h,(-(x0+x1)/2,(y0+y1)/2,.726+.126*(i+.5)),(x1-x0,y1-y0,.126),honey,.055,.008)
  for i in range(2):
   box('尾肩退台 '+str(i+1),h,(-1.16+.115*i,.54,.789+.126*i),(.118 if i==0 else .11,.216,.126),saffron,.063,.005)
  t=empty('尾心徽章',r,(-1.443,side*.433,.355));t.rotation_euler.z=-pi/2
  box('尾心底座',t,(0,-.009,0),(.326,.05,.375),honey,.072,.011)
  icon(t,0,-.059,0,.146,'H',black);icon(t,0,-.08,0,.074,'D',sun)
  tube('尾心折线',t,[[(-.024,-.094,-.032),(.02,-.094,.01),(-.021,-.094,-.01),(.022,-.094,.036)]],.006,black)
 def overlap(u,v):
  return sum(max(0,min(a[1],b[1])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[2],b[2])) for a in u for b in v)
 for i,(label,z0,z1,lanes,contact,source) in enumerate(parts):
  area=overlap(lanes,lanes)
  above=overlap(lanes,parts[i+1][3]) if i+1<len(parts) and parts[i+1][1]==z1 else 0
  below=overlap(lanes,parts[i-1][3]) if i and parts[i-1][2]==z0 else 0
  sections.append([label,z0,z1,round(area,5),round(below,5),round(area-above,5),contact,source])
 with (P/'车壳截面.csv').open('w',encoding='utf-8-sig',newline='') as h:
  csv.writer(h).writerows([['层号','底高','顶高','毛截面积','与下层主壳接触','未被上层主壳覆盖','相邻件','参考'],*sections])
