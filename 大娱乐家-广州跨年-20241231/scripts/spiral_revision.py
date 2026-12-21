"""Run on Aligned edition, Blender 5.2. Rebuild only rail assemblies and bogie poses."""
from pathlib import Path
import sys,math,bpy as b
from mathutils import Vector
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
import coaster08 as C
import spiral_path
out=D.parent/'stage'/'Spiral'
out.mkdir(exist_ok=True)
s=b.context.scene;s.eevee.shadow_pool_size='1024';O=s.objects;s.frame_set(27)
C.s=s;C.raw=lambda t,up:Vector(spiral_path.raw(t,up))
class Track(C.Track):
    def __init__(self,k):
        self.width=[.56,.45,.45,.43][k]
        super().__init__(k)
    def rail(self,d,k):return self.pt(d)+self.axes(d)[1]*(self.width*k)
C.T=Track(0);C.sky=[Track(k) for k in (2,3)]
exec(compile((D/'tracks_spiral.inc').read_text('utf8'),'tracks_spiral.inc','exec'),vars(C))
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
for f,aim in [(27,Vector((-3.18,-9.83,1.06))),(48,Vector((0,9.84,1.37)))]:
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
def camera(name,eye,at,lens):
    d=b.data.cameras.new(name);d.lens=lens
    o=b.data.objects.new(name,d)
    for scene in b.data.scenes:scene.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(at)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    return o
front=camera('轨道 · 长边看台',(1.3,-32,11.8),(0,0,4.8),27)
side=camera('轨道 · 侧向仰视',(22,0,1.55),(3,0,5.8),16)
reverse=camera('轨道 · 对侧看台',(-4,31,11.6),(0,0,4.6),26)
oblique=camera('轨道 · 斜侧',(16,-20,6.8),(0,0,5),22)
detail=camera('轨道 · 螺旋近景',(1,15,7.5),(8.8,0,6.7),33)
for scene in b.data.scenes:scene.frame_set(27);scene.camera=front
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active;sp.lens=41
        r=sp.region_3d;r.view_location=(0,0,4.8);r.view_rotation=front.rotation_euler.to_quaternion()
        r.view_distance=(front.location-Vector((0,0,4.8))).length
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'广州跨年-连续螺旋轨道.blend'),compress=True)
if 'build' in sys.argv:sys.exit()
s.render.resolution_percentage=45 if 'test' in sys.argv else 100
s.eevee.taa_render_samples=8 if 'test' in sys.argv else 28
for f,cam,n in [(27,detail,'螺旋'),(27,front,'长边'),(27,side,'侧向'),(27,oblique,'斜侧'),(48,reverse,'反向'),(27,O['俯视 · 屏轨轮廓'],'俯视'),(3,O['收纳 · 仰看轨道'],'收纳')]:
    s.frame_set(f);s.camera=cam;b.context.view_layer.update()
    s.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True,scene=s.name)
