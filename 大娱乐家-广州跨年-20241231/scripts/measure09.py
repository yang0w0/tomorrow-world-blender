import cv2 as cv,numpy as np,csv
from pathlib import Path
P=Path(__file__).resolve().parent.parent/'build'
a=cv.imdecode(np.fromfile(P/'近景.png',np.uint8),1)
corners=np.float32([[264,166],[614,195],[622,253],[270,225]])
H=cv.getPerspectiveTransform(corners,np.float32([[-.91,.15],[.91,.15],[.91,-.15],[-.91,-.15]]))
rows=[]
for t,x,y in zip('CHSDCH',[230,320,398,515,582,650],[201,196,205,214,218,246]):
 roi=a[y-32:y+32,x-30:x+30]
 mask=(roi.max(2)<105).astype('uint8')
 n,L,stats,cent=cv.connectedComponentsWithStats(mask)
 idx=1+np.argmax(stats[1:,4])
 u,v,w,h,_=stats[idx]
 if t in 'CS':
  # Dark stem separated by bright metal. Only accept components on the stem axis.
  for X,Y,W,Ht,area in stats[1:]:
   if 12<=area<=55 and abs(X+W/2-30)<5 and v+h-4<=Y<=v+h+4:
    h=max(h,Y+Ht-v)
 cx=x-30+u+(w-1)/2;cy=y-32+v+(h-1)/2
 loc=cv.perspectiveTransform(np.float32([[[cx,cy]]]),H)[0,0]
 print(t,cx,cy,w,h,loc.round(3),np.median(roi[L==idx],axis=0)[::-1])
 rows.append([t,cx,cy,w,h,*loc,'中板' if 0<len(rows)<5 else '外推，仅用于对照'])
with (P/'花色实测.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows([['花色','中心U','中心V','黑面宽','黑面高','中板投影X','中板投影Z','适用范围'],*rows])
for x,y in [(284,209),(470,220),(226,184),(644,218),(426,251),(361,232),(470,269)]:
 print(x,y,np.median(a[y-3:y+4,x-3:x+4],axis=(0,1))[::-1])
