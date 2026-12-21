"""Run on V10 main stage, Blender 5.2. Rebuild only rail assemblies and bogie poses."""
from pathlib import Path
import sys,math,bpy as b
from mathutils import Vector
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
import coaster08 as C
import wrap_path
out=D.parent/'stage'/'Edge'
out.mkdir(exist_ok=True)
s=b.context.scene;s.eevee.shadow_pool_size='1024';O=s.objects;s.frame_set(27)
C.s=s;C.raw=lambda t,up:Vector(wrap_path.raw(t,up)) if up else Vector(wrap_path.raw(t,up))*Vector((1.125,1.145,1))
class Track(C.Track):
    def __init__(self,k):
        self.width=[.56,.45,.45,.43][k]
        super().__init__(k)
    def rail(self,d,k):return self.pt(d)+self.axes(d)[1]*(self.width*k)
C.T=Track(0);C.sky=[Track(k) for k in (2,3)]
exec(compile((D/'tracks_wrap.inc').read_text('utf8'),'tracks_wrap.inc','exec'),vars(C))
lift=O['轨道总升降'];fixed=O['固定吊梁 · 顶架']
low,high=O['环场轨道'],O['空中 S 轨']
# Reuse the cue-driven glow and beam/cable attachment controls.
railmat=O['钢轨左'].active_material
glow=O['内嵌红光'].active_material
for p in (low,high,fixed):C.remove(p)
C.mats={};C.col=low.users_collection[0]
C.tracks(low,C.T)
C.col=high.users_collection[0]
for t,n in zip(C.sky,['高位外回弯','连续螺旋轨道']):
    a=C.empty(n,high)
    C.tracks(a,t)
C.finish()
b.context.view_layer.update()
wheels=[(i,k,O['轮架'+str(i)+str(k)]) for i in [-1,1] for k in [-1,1]]
for f,aim in [(27,Vector((-3.18,-11.54,1.06))),(48,Vector((0,11.66,1.37)))]:
    d=min([C.T.L*j/4096 for j in range(4096)],key=lambda j:(C.T.pt(j).xy-aim.xy).length)
    C.keycar(O['车辆'],wheels,f,d)
    print('car',f,C.T.pt(d))
s.frame_set(27)
ties=[];drops=[]
def edge(theta):
    x,y=math.cos(theta),math.sin(theta)
    lo,hi=0.,30.
    for _ in range(34):
        d=(lo+hi)/2
        if sum((max(0,abs(i*d)-5.35*sz)/(2.5*sz-.2))**2 for i,sz in [(x,17.8/7.85),(y,13.9/7.85)])>1:hi=d
        else:lo=d
    return (x*lo,y*lo)
for o in list(lift.children_recursive):
    if o.name.startswith(('钢轨左','钢轨右')):o.data.materials[0]=railmat
    if o.name.startswith('内嵌红光'):o.data.materials[0]=glow
    if o.name.startswith(('外围吊梁','吊点横梁')):
        o.parent=fixed
        verts=o.data.vertices
        for j in range(0,len(verts),8):
            e=sum((v.co for v in verts[j+4:j+8]),Vector())/4
            x,y=edge(math.atan2(e.y,e.x))
            ties.append([(e.x,e.y,0),(x,y,0)])
    if o.name.startswith('垂吊索'):
        for sp in o.data.splines:
            x,y,z=o.matrix_world@sp.points[-1].co.xyz
            assert abs(z-16.70)<.01
            drops.append([(x,y,0),(x,y,-1)])
for n,paths in [('四面屏 · 承梁延长段',ties),('收放 · 补偿吊索',drops)]:
    d=O[n].data;d.splines.clear()
    for a,z in paths:
        sp=d.splines.new('POLY');sp.points.add(1);sp.points[0].co=(*a,1);sp.points[1].co=(*z,1)
assert len(drops)==len(ties)
print('suspension count',len(drops))

s.frame_set(27)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'广州跨年-环轨靠边对照.blend'),compress=True)
