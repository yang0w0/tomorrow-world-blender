import bpy as b
from mathutils.bvhtree import BVHTree
from mathutils import Vector
s=b.context.scene;O=s.objects
lift=O['轨道总升降'];heart=O['双面像素心 · 悬挂总控']
assert not O.get('心标底脚') and not O.get('心标支座')
assert len(O['正面装饰组'].children)==len(O['背面装饰组'].children)
for f in range(1,56):
    s.frame_set(f)
    assert (heart.scale.x>.5)==(f in (3,55))
    down=23<=f<=28 or 47<=f<=49
    assert (lift.scale.z>.99)==down and lift.scale.x>.3
    if down:assert lift.location.length<1e-6 and (lift.scale-Vector((1,1,1))).length<1e-6
    for i in range(1,5):
        root=O['吊屏旋转 '+str(i)]
        title=next(o for o in root.children_recursive if o.name.startswith('RP · 标题画面'))
        assert (title.scale.x>.5)!=(22<=f<=27 or 47<=f<=49)
print('55 cues OK')
s.frame_set(61)
def bounds(o):
    v=[o.matrix_world@Vector(c) for c in o.bound_box]
    return [(min(t),max(t)) for t in zip(*v)]
def meshes(o):return [v for v in o.children_recursive if v.type in ('MESH','CURVE','FONT')]
rails=meshes(O['环场轨道'])+meshes(O['空中 S 轨'])
for r in rails:
    for (low,high),(a,z) in zip(bounds(r),[(-17.23,17.23),(-13.38,13.38),(12.30,15.2)]):
        assert a<=low and high<=z,(r.name,low,high)
assert not any(o.name.startswith('环形吊架') for o in O)
import math
for f in [3,27,48,133]:
    s.frame_set(f)
    objects=rails+meshes(O['车辆'])
    max_x=max_y=corner=0
    for o in objects:
        a=o.evaluated_get(b.context.evaluated_depsgraph_get())
        m=a.to_mesh()
        for v in m.vertices:
            x,y,z=map(abs,a.matrix_world@v.co)
            max_x=max(x,max_x);max_y=max(y,max_y)
            corner=max(corner,math.hypot(max(x-12.13,0)/5.10,max(y-9.47,0)/3.91))
        a.to_mesh_clear()
    print(f,max_x,max_y,corner)
    assert corner<1
    assert abs(lift.scale.x-1)+abs(lift.scale.y-1)<1e-5
def tree(o,transform):
    a=o.evaluated_get(dg);m=a.to_mesh()
    mat=transform@a.matrix_world
    try:return BVHTree.FromPolygons([mat@v.co for v in m.vertices],[v.vertices[:] for v in m.polygons])
    finally:a.to_mesh_clear()
s.frame_set(27)
dg=b.context.evaluated_depsgraph_get()
world=lift.matrix_world.copy()
tr={r:tree(r,world) for r in rails}
br={r:bounds(r) for r in rails}
def intersects(a,c):return all(x<=v and u<=y for (x,y),(u,v) in zip(a,c))
fixed=meshes(O['旋转广告牌'])+meshes(heart)
for i in range(1,5):
    fixed.extend([o for o in meshes(O['吊屏旋转 '+str(i)]) if not o.name.startswith(('RP · 上屏字形','RP · 字标','RP · 像素心光带','RP · 心形徽标','RP · 菱心','RP · 绕行'))])
hits={}
for f in [3,27,44,48,55,*range(61,134)]:
    s.frame_set(f);dg=b.context.evaluated_depsgraph_get()
    inv=lift.matrix_world.inverted()
    for o in fixed:
        if abs(o.matrix_world.determinant())<1e-9:continue
        mat=inv@o.matrix_world
        bo=[(min(t),max(t)) for t in zip(*[mat@Vector(c) for c in o.bound_box])]
        if bo[2][0]>16.79 or bo[2][1]<-.4:continue
        targets=[r for r in rails if intersects(bo,br[r])]
        if not targets:continue
        a=tree(o,inv)
        for r in targets:
            if a.overlap(tr[r]):hits.setdefault((o.name,r.name),[]).append(f)
print('collisions',hits,flush=True)
assert not hits


# Return frames retrace the sampled opening transforms exactly.
for f in range(61,134):
    s.frame_set(f)
    poses={o.name:o.matrix_world.copy() for o in [lift]+list(O['环屏内仓 · 总控'].children)}
    s.frame_set(278-f)
    for n,m in poses.items():
        assert max(abs(a-bb) for r,t in zip(O[n].matrix_world,m) for a,bb in zip(r,t))<1e-5
print('Return motion matches')
s.frame_set(3)
for n in ('吊牌 · 正面','吊牌 · 背面','升降 · 观众席'):
    assert O[n].type=='CAMERA'
front=O['正面装饰组'];back=O['背面装饰组']
from mathutils import Matrix
turn=Matrix.Translation(heart.location)@Matrix.Rotation(3.141592653589793,4,'Z')@Matrix.Translation(-heart.location)
for o in front.children:
    if not o.name.startswith('RP · '):continue
    v=O['背 · '+o.name]
    assert o.data==v.data and v.parent==back
    assert max(abs(a-bb) for r,t in zip(turn@o.matrix_world,v.matrix_world) for a,bb in zip(r,t))<1e-5
print('Facing geometry and lettering mirrored by rotation only')
import itertools
groups=[meshes(O[n]) for n in ('环场轨道','高位外回弯','连续螺旋轨道')]
cross=[(r.name,t.name) for g,h in itertools.combinations(groups,2) for r in g for t in h if intersects(br[r],br[t]) and tr[r].overlap(tr[t])]
print('cross',len(cross),cross[:15])
assert not cross
import numpy as np
def railpoints(o):
    return np.array([tuple(o.matrix_world@v.co.xyz) for v in o.data.splines[0].points])
for f in (27,48):
    s.frame_set(f)
    for k,name in [(-1,'钢轨左'),(1,'钢轨右')]:
        p=railpoints(O[name])
        d=np.diff(p,axis=0)
        for i in [-1,1]:
            w=np.array(O['轮架'+str(i)+str(k)].matrix_world.translation)
            a=w-p[:-1]
            t=np.clip((a*d).sum(1)/np.maximum((d*d).sum(1),1e-12),0,1)
            err=np.linalg.norm(a-t[:,None]*d,axis=1).min()
            print('wheel',f,i,k,err)
            assert err<.002

s.frame_set(27)
coil=O['连续螺旋轨道']
pair=[o for o in coil.children if o.name.startswith(('钢轨左','钢轨右'))]
assert len(pair)==2 and all(len(o.data.splines)==1 for o in pair)
left,right=map(railpoints,pair)
gauge=np.linalg.norm(left-right,axis=1)
assert np.max(abs(gauge-.86))<1e-5
for pts in (left,right):
    v=np.diff(pts,axis=0)
    length=np.linalg.norm(v,axis=1)
    v/=length[:,None]
    turn=np.degrees(np.arccos(np.clip((v[1:]*v[:-1]).sum(1),-1,1)))
    print('rail',len(pts),length.sum(),length.max(),turn.max())
    assert length.max()<.1 and turn.max()<9
p=(left+right)/2
arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
delta=np.linalg.norm(p[:,None]-p[None,:],axis=2)
sep=delta[np.abs(arc[:,None]-arc[None,:])>5].min()
print('nonlocal clearance between centerlines',sep)
assert sep>1.35
