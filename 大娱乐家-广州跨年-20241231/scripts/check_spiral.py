import bpy as b, numpy as np
from pathlib import Path
s=b.context.scene;O=s.objects
out=Path(b.data.filepath).parent
rails=sorted([o for o in O if o.name.startswith(('钢轨左','钢轨右'))],key=lambda o:o.name)
cables=[a for a in O if a.name.startswith('垂吊索')]
assert len(rails)==6
def points(o):
    a=o.evaluated_get(dg);m=np.array(a.matrix_world)
    data=[]
    for sp in a.data.splines:
        arr=np.empty(len(sp.points)*4,dtype='f')
        sp.points.foreach_get('co',arr)
        arr=arr.reshape(-1,4);arr[:,3]=1
        data.append(arr@m.T)
    return np.vstack(data)[:,:3]
ref=None;photos={};maxxy=0.;maxz=0.;hang=0.
for f in range(1,218):
    s.frame_set(f);dg=b.context.evaluated_depsgraph_get()
    xyz=[points(o) for o in rails];v=np.vstack(xyz)
    p=np.vstack([points(o) for o in cables])
    if ref is None:ref=v.copy();cs=p.copy()
    maxxy=max(maxxy,np.abs(ref[:,:2]-v[:,:2]).max())
    hang=max(hang,np.abs(cs[:,:2]-p[:,:2]).max())
    if 61<f<=133:maxz=max(maxz,(v[:,2]-prev[:,2]).max())
    if 145<f<=217:maxz=max(maxz,(prev[:,2]-v[:,2]).max())
    if f in (61,97,133,217):photos[f]=xyz
    prev=v
assert maxxy<1e-5 and hang<1e-5 and maxz<1e-5
assert np.max(abs(np.vstack(photos[61])-np.vstack(photos[217])))<1e-5
print(len(v),maxxy,hang,maxz)
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="710" viewBox="0 0 1200 710"><rect width="1200" height="710" fill="#111424"/><g font-family="Microsoft YaHei, sans-serif" fill="white"><text x="55" y="50" font-size="26">轨道垂直对位　/　正面正交投影</text>']
for x in range(-15,16,3):
    a=600+34*x
    svg.append(f'<path d="M{a} 100V645" stroke="#43465c" stroke-dasharray="5 5"/>')
for f,color,name in [(61,'#ffb971','收纳'),(97,'#baa6ff','下降中'),(133,'#ff577d','展开')]:
    for pts in photos[f]:
        path=' '.join('%.2f,%.2f'%(600+34*x,625-34*z) for x,y,z in pts)
        svg.append(f'<polyline points="{path}" stroke="{color}" fill="none" stroke-width="1.55"/>')
    svg.append(f'<text x="{600+(f-61)*6}" y="50" font-size="17" fill="{color}">{name} · {f} 帧</text>')
for x in [np.vstack(photos[61])[:,0].min(),np.vstack(photos[61])[:,0].max()]:
    svg.append(f'<path d="M{600+34*x} 100V645" stroke="white" stroke-dasharray="4 5"/>')
svg.append(f'<text x="55" y="680" font-size="17">8 条钢轨中心线　·　{len(v)} 个采样点　·　全程最大水平偏移 {maxxy*1000:.3f} mm　·　虚线标出左右边界</text></g></svg>')
(out/'垂直对位.svg').write_text(''.join(svg),'utf8')
