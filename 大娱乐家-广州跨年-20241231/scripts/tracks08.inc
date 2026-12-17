# Each line is a separate rectangular tube, batched by function.
def stock(name,p,lines,width,height,c,e):
 vs=[];fs=[]
 for a,h,normal in lines:
  axis=(h-a).normalized()
  u=axis.cross(normal).normalized();v=axis.cross(u)
  j=len(vs)
  vs.extend(t+i*u*width*.5+k*v*height*.5 for t in (a,h) for i,k in [(-1,-1),(1,-1),(1,1),(-1,1)])
  fs.extend(tuple(j+q for q in face) for face in [(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)])
 return mesh(name,p,(0,0,0),vs,fs,c,e,.004)
def tracks(p,t):
 n=[192,132,76,48][t.up]
 step=t.L/n
 def node(i):
  d=i*step;x,y,z=t.axes(d)
  return t.pt(d),x,y,z
 def foot(i,k):
  a,x,y,z=node(i)
  return a+k*.355*y-.355*z
 for k in (-1,1):
  pts=[t.rail(i*step/8,k) for i in range(8*n+1)]
  o=tube('钢轨左' if k<0 else '钢轨右',p,[pts],.068,enamel,.34)
  o.data.bevel_resolution=5
  for sp in o.data.splines:sp.use_smooth=True
 web=empty('桁架总成',p);joint=empty('分段接头',p);light=empty('轨底照明',p)
 base=empty('上部吊装' if t.up else '外围悬吊',p)
 ribs=[];ties=[];diag=[];plates=[];bolts=[];wire=[];cases=[];lens=[];dots=[];axles=[];fork=[];feed=[]
 legs=[];brace=[];feet=[];anchor=[];ropes=[];beams=[];locks=[]
 for k in (-1,1):
  tube('下弦管',web,[[foot(i/3,k) for i in range(n*3+1)]],.038,enamel,.37)
  tube('内嵌红光',light,[[foot(i/3,k)-t.axes(i*step/3)[2]*.035 for i in range(n*3+1)]],.008,red,2.7)
 samples=[q.pt(q.L*j/280) for q in sky for j in range(280)] if t.up else []
 for i in range(n):
  a,x,y,z=node(i)
  ties.append((foot(i,-1),foot(i,1),z))
  k=(-1)**i
  diag.append((foot(i,k),foot(i+1,-k),z))
  for k in (-1,1):
   f=a+k*.56*y;u=foot(i,k)
   ribs.append((f,u,x))
   if t.up:
    ribs.append((u,t.rail((i+1)*step,k),y))
   if i%14==0:
    # lower half saddle, open across both rolling faces
    for j in range(9):
     ang=k*(j-5)*.201
     v=-z*cos(ang)+y*sin(ang)
     h=f+v*.112
     plates.append((f+v*.061,f+v*.138,x))
     bolts.append([h-x*.052,h+x*.052])
    plates.append((f-.1*z,u,x))
  for j in range(6):
   q=i+j/6;h,xx,yy,zz=node(q)
   feed.append(h-.29*yy-(.286+.052*sin(pi*j/6))*zz)
  if i%5==2:
   h=foot(i,-1)+y*.125
   g=h-.146*z
   axis=(-z-y*.32).normalized()
   for k in (-1,1):
    fork.append((h+x*k*.092,g+x*k*.092,y))
    axles.append([g+k*.066*x,g+k*.115*x])
   fork.append((h-x*.105,h+x*.105,z))
   wire.append([feed[-6],h-.12*y,h-.155*y-.082*z,g-.04*y])
   cases.append([g-axis*.068,g+axis*.089])
   lens.append([g+axis*.09,g+axis*.104])
   for j in range(7):
    v=(x*cos(j*pi/3)+axis.cross(x)*sin(j*pi/3))*(.042 if j else 0)
    dots.append([g+v+axis*.103,g+v+axis*.111])
  if not t.up and i%16==0:
   h=foot(i,-1)
   v=h-y*1.12-Z*.12
   top=Vector((v.x,v.y,16.7))
   radial=top.xy.normalized().to_3d()
   r=14.5 if top.xy.length>12 else 10.45
   beams.append((top+radial*(.13 if top.xy.length>=r else -.13),radial*r+Z*16.7,Z))
   brace.extend([(h,v,x),(foot(i,1),v-Z*.19,x),(v,v-Z*.19,x)])
   locks.append([v,v+Z*.23])
   ropes.append([v+Z*.22,top])
  if t.up and i%10==(6 if t.up==2 and i<10 else 3):
   # select clear drops, avoiding the square screen perimeter and second coil
   if 5.35<max(abs(a.x),abs(a.y))<6.65:continue
   if any(h.z>a.z+.56 and (h-a).xy.length<.94 for h in samples):continue
   top=Vector((a.x,a.y,16.7));eye=a+Z*.8
   radial=top.xy.normalized().to_3d()
   beams.append((top+radial*(.12 if top.xy.length>=10.3 else -.12),radial*(10.45 if top.xy.length<10.3 else 10.0)+Z*16.7,Z))
   ropes.append([eye,top])
   locks.extend([[top-Z*.22,top],[eye-Z*.045,eye+Z*.125]])
   for k in (-1,1):locks.append([a+k*.56*y,eye])
   ring('吊环',base,eye+Z*.125,x,.065,.017,steel,.08)
 if t.up<2:feed.append(feed[0])
 else:
  a,x,y,z=node(n)
  ties.append((foot(n,-1),foot(n,1),z))
  for k in (-1,1):ribs.append((a+k*.56*y,foot(n,k),x))
  end=empty('开放端头',p)
  for j,sense in ((0,-1),(n,1)):
   a,x,y,z=node(j)
   for k in (-1,1):
    h=a+k*.56*y
    pin('收边圈',end,h-.045*x*sense,h+.011*x*sense,.092,enamel,.27)
    pin('管口内壁',end,h+.011*x*sense,h+.014*x*sense,.056,wine,.07)
   stock('端部三角撑',end,[(a+k*.56*y,a-.355*z,x) for k in (-1,1)],.048,.053,enamel,.32)
 stock('收口肋',web,ribs,.051,.057,enamel,.47)
 stock('横枕',web,ties,.048,.051,enamel,.42)
 stock('交替斜腹杆',web,diag,.056,.046,enamel,.52)
 stock('下半弧夹板',joint,plates,.038,.073,wine,.31)
 tube('灯轴',light,axles,.011,chrome,.13)
 tube('接头锁销',joint,bolts,.011,chrome,.13)
 stock('灯叉',light,fork,.031,.031,steel,.09)
 for name,lines,w,c,e in [('线束',[feed],.014,black,.03),('灯尾线',wire,.009,black,.02),('筒身',cases,.081,iron,.07),('玻璃',lens,.073,steel,.42),('灯珠',dots,.013,ivory,15)]:
  tube(name,light,lines,w,c,e)
 if t.up:
  stock('吊点横梁',base,beams,.125,.147,iron,.05)
  tube('垂吊索',base,ropes,.012,steel,.07)
  tube('三角吊架',base,locks,.047,steel,.08)
  print('drops',len(beams))
 else:
  stock('侧吊臂',base,brace,.068,.079,enamel,.2)
  stock('外围吊梁',base,beams,.115,.14,iron,.04)
  tube('卸扣',base,locks,.048,steel,.07)
  tube('垂吊索',base,[[v+Z*1.18,h] for v,h in ropes],.014,steel,.05)
  links=[]
  for v,top in ropes:
   for i in range(24):
    h=v+Z*(.051*i)
    u=Vector((.021,0,0)) if i%2 else Vector((0,.021,0))
    links.append([h+u*cos(j*pi/6)+Z*.036*sin(j*pi/6) for j in range(13)])
  tube('近端链节',base,links,.0065,chrome,.1)
