import bpy as b
from pathlib import Path
s=b.context.scene
print('Camera',s.camera.name)
for f in range(1,56):
    s.frame_set(f)
    assert (s.objects['心形立牌'].scale.x>.5)==(f in (3,55))
    for i in range(1,5):
        root=s.objects['吊屏旋转 '+str(i)]
        title=next(o for o in root.children if o.name.startswith('RP · 标题画面'))
        assert len(title.children)>14,len(title.children)
        tracks=[o for o in root.children if o.name.startswith('屏内轨迹')]
        active=22<=f<=27 or 47<=f<=49
        assert len(tracks)==3 and all((o.scale.x>.5)==active for o in tracks)
        assert (title.scale.x>.5)!=active,(f,title.name)
print('220 cue checks passed')
from mathutils.bvhtree import BVHTree
def tree(o):
    a=o.evaluated_get(dg)
    mesh=a.to_mesh()
    try:
        return BVHTree.FromPolygons([a.matrix_world@v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
    finally:
        a.to_mesh_clear()
for frame in (27,48):
    s.frame_set(frame)
    dg=b.context.evaluated_depsgraph_get()
    rails={o:tree(o) for group in ['空中 S 轨','环场轨道','车辆'] for o in s.objects[group].children_recursive if o.type in ('CURVE','MESH')}
    assert rails
    hits=[]
    for i in range(1,5):
        for o in s.objects['吊屏旋转 '+str(i)].children_recursive:
            if o.type not in ('CURVE','MESH'):continue
            screen=tree(o)
            hits.extend((o.name,r.name) for r,t in rails.items() if screen.overlap(t))
    print('frame',frame,'intersections',hits)
    assert not hits
assert not b.data.libraries and not b.data.images
