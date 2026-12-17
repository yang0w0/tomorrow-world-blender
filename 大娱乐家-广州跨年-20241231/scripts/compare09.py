from pathlib import Path
import cv2 as cv,numpy as np,csv
P=Path(__file__).resolve().parent.parent/'build'
rows=list(csv.reader((P/'花色实测.csv').open(encoding='utf-8-sig')))[1:]
def read(name):return cv.imdecode(np.fromfile(P/name,np.uint8),1)
ref=np.array([[float(r[1]),float(r[2])] for r in rows])
results=[]
for version in ['08','09']:
 a=read('F6-'+version+'.png')
 mask=(a.max(2)<86).astype('uint8')
 n,L,stats,cent=cv.connectedComponentsWithStats(mask)
 points=sorted([(x+(w-1)/2,y+(h-1)/2) for x,y,w,h,size in stats if 150<x<672 and 136<y<242 and 28<w<63 and 30<h<65 and size>490])
 print(version,points)
 if len(points)==6:
  dist=np.linalg.norm(np.array(points)-ref,axis=1)
  print(dist.round(1),np.mean(dist))
  results.extend([[version,i+1,r[0],*ref[i],*points[i],round(dist[i],2)] for i,r in enumerate(rows)])
with (P/'投影对照.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows([['版本','序号','花色','照片X','照片Y','模型X','模型Y','中心偏差px'],*results])
