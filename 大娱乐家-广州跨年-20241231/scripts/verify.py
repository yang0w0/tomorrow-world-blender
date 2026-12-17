import bpy as b
s=b.context.scene
assert len(s.timeline_markers)==55
assert len([o for o in s.objects if o.type=='CAMERA'])==4
for f in range(1,56):
 s.frame_set(f)
 assert b.data.objects['全台基准'].scale.x==1
 assert bool(b.data.objects['车辆'].scale.x)==(f in (27,48))
 assert bool(b.data.objects['扭蛋机'].scale.x)==(29<=f<=31)
 assert bool(b.data.objects['跷跷板'].scale.x)==(f==32)
s.frame_set(27)
p=b.data.objects['升降 01'];p.location.z=2;p.keyframe_insert(data_path='location',frame=27)
s.frame_set(28);assert p.location.z==0
s.frame_set(27);assert p.location.z==2 and b.data.objects['升降 02'].location.z==0
print('PASS',len(s.objects))
