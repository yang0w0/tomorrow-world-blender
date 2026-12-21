import bpy as b
from pathlib import Path
from mathutils import Vector
out=Path(b.data.filepath).parent
for name in ('候选','基线'):
 if name=='基线':b.ops.wm.open_mainfile(filepath=str(out.parent/'广州跨年-主舞台10.blend'))
 s=b.context.scene;s.frame_set(27);O=s.objects
 dg=b.context.evaluated_depsgraph_get()
 pts=[]
 for n in ['钢轨左','钢轨右']:
  a=O[n].evaluated_get(dg);m=a.to_mesh();pts.extend(a.matrix_world@v.co for v in m.vertices);a.to_mesh_clear()
 print(name,[(round(w+min(t),3),round(w-max(t),3)) for w,t in zip([17.8,13.9],zip(*pts))])
 s.render.resolution_percentage=31;s.eevee.taa_render_samples=6
 s.render.filepath=str(out.parents[1]/'本地制作'/('edge'+name+'.png'));b.ops.render.render(write_still=True)
