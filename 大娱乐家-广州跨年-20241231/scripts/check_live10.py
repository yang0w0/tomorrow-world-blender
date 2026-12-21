import bpy as b
from mathutils import Vector
s=b.context.scene;O=s.objects
b.ops.file.report_missing_files()
print('deck',O['底盘'].dimensions)
assert (O['底盘'].dimensions.xy-Vector((35.6,27.8))).length<.01
for i in range(1,12):
 a=O['升降 %02d'%i]
 def heights():return [O['台块 %02d'%j].matrix_world.translation.z for j in range(1,12)]
 h=heights();a.location.z+=1;b.context.view_layer.update()
 assert all(abs(z-y-(j==i))<1e-4 for j,(z,y) in enumerate(zip(heights(),h),1))
 a.location.z-=1;b.context.view_layer.update()
print('11 independent OK')
for f in [27,48,133]:
 s.frame_set(f)
 low=min((o.matrix_world@Vector(c)).z for o in O['环场轨道'].children_recursive if o.type!='EMPTY' for c in o.bound_box)
 top=max((o.matrix_world@Vector(c)).z for o in O['地台 · 宽深校正'].children_recursive if o.type=='MESH' and not o.hide_render and abs(o.matrix_world.determinant())>1e-6 for c in o.bound_box)
 print(f,'low',low,'top',top)
