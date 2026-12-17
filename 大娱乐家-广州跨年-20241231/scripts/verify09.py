from pathlib import Path
import bpy as b
s=b.context.scene
s.frame_set(1 if s.frame_end==480 else 27)
q=b.data.objects['金色车体']
for g,expected in [('内侧饰板','CHSDCH'),('观众侧饰板','HCDSHC')]:
 panels=b.data.objects[g]
 badges=sorted([o for o in panels.children_recursive if 'suit' in o],key=lambda o:o.location.x)
 assert ''.join(o['suit'] for o in badges)==expected
 assert len(set(o.parent for o in badges))==3
 assert len(set(o.parent for o in badges[1:5]))==1
 for o in badges:
  panel=next(k for k in o.parent.children if k.type=='MESH')
  assert abs(panel.location.y-panel.dimensions.y/2)<.0001
  assert abs(o.location.y)<1e-6
  assert len(o.children)==3
  layers=sorted([(round(-k.location.y-k.dimensions.y/2,5),round(-k.location.y+k.dimensions.y/2,5)) for k in o.children])
  assert layers==[(0,.026),(.026,.036),(.036,.043)],layers
 print(g,expected,[round(o.parent['安装面外距'],3) for o in badges])
