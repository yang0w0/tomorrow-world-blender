import bpy as b
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=b.context.scene
s.frame_set(48)
dg=b.context.evaluated_depsgraph_get()
def tree(o):
 a=o.evaluated_get(dg);m=a.to_mesh()
 try:return BVHTree.FromPolygons([a.matrix_world@v.co for v in m.vertices],[p.vertices[:] for p in m.polygons])
 finally:a.to_mesh_clear()
rails={o:tree(o) for o in b.data.objects['空中 S 轨'].children_recursive if o.type in ('CURVE','MESH')}
hits=[]
for i in range(1,5):
 for o in b.data.objects['吊屏旋转 '+str(i)].children_recursive:
  if o.type not in ('CURVE','MESH'):continue
  t=tree(o)
  for r,u in rails.items():
   if t.overlap(u):hits.append((o.name,r.name))
print('hits',len(hits),hits[:12])
(Path(__file__).parent/'过山车08预览'/'吊屏检查48.txt').write_text('48 帧空中轨与四组吊屏子件三角面相交记录 '+str(hits),'utf8')
