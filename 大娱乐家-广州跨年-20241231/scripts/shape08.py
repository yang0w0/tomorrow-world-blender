from math import *
# nominal camera for C01, 690 x 305
F=365.; TILT=.315
def xyz(u,v,y):
 q=(152.5-v)/F
 z=(26.4+y)*(q+TILT)/(1-q*TILT)
 return ((u-345)*(26.4+y+z*TILT)/sqrt(1+TILT*TILT)/F,y,z-.86)
def project(x,y,z):
 d=26.4+y+(z+.86)*TILT
 return (345+F*x*sqrt(1+TILT*TILT)/d,152.5-F*(z+.86-(26.4+y)*TILT)/d)
def path(lst):return [xyz(*q) for q in lst]
arcs=[
path([(198,103,-2),(235,80,-5.35),(301,46,-8.2),(360,32,-9.2),(411,37,-8.65),(468,72,-6.35),(509,111,-2),(499,132,1.6),(484,167,4.5),(449,198,6.6),(399,213,6.9),(325,221,7.1),(266,217,6.65),(225,192,5),(199,152,2)]),
path([(405,201,3.6),(365,185,4.55),(314,170,4.15),(274,172,2.2),(257,184,-.1),(272,189,-2.4),(320,176,-4.2),(371,151,-4.65),(404,125,-3.3),(411,110,-2.35),(391,103,-.55),(370,101,.9)]),
path([(277,197,2.1),(310,181,2.55),(355,155,2.12),(381,132,1.6),(363,129,.25),(329,143,-.9),(300,148,-1.8),(304,130,-2.45),(324,116,-2.38),(347,108,-1.8)])]
def sample(part,t):
 pts=arcs[part];n=len(pts);v=t*(n if part==0 else n-1);i=min(int(v),n-1 if not part else n-2);u=v-i
 def get(j):
  if not part:return pts[j%n]
  if j<0:return tuple(2*a-b for a,b in zip(pts[0],pts[1]))
  if j>=n:return tuple(2*a-b for a,b in zip(pts[-1],pts[-2]))
  return pts[j]
 return tuple(b+.5*u*((c-a)+u*((2*a-5*b+4*c-d)+u*(3*(b-c)+d-a))) for a,b,c,d in zip(*(get(j) for j in range(i-1,i+3))))
if __name__=='__main__':
 import numpy as np
 curves=[np.array([sample(k,i/400) for i in range(401)]) for k in range(3)]
 for k,c in enumerate(curves):
  print(k,c.min(0).round(2),c.max(0).round(2))
  for j in range(k):
   a=np.linalg.norm(c[:,None]-curves[j],axis=2);i,h=np.unravel_index(a.argmin(),a.shape)
   print(j,round(a.min(),2),c[i].round(2),curves[j][h].round(2),i,h)
