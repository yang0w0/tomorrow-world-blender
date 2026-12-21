import bpy as b
from math import cos,pi
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parents[1]/'stage'/'Aligned'
out.mkdir(exist_ok=True)
s=b.context.scene;O=s.objects
lift=O['轨道总升降'];cable=O['收放 · 补偿吊索']
s.frame_set(3)
for o in (lift,cable):o.animation_data_clear()
lift.location=(0,0,12.45);lift.scale=(1,1,.155);lift.rotation_euler=(0,0,0)
lift.lock_location=lift.lock_scale=(True,True,False)
lift.lock_rotation=(True,True,True)
for f in range(1,218):
    if f<=60:t=float(23<=f<=28 or 47<=f<=49)
    else:
        a=min(1,max(0,min(f-61,217-f)/72))
        t=(1-cos(pi*a))/2
    lift.location.z=12.45*(1-t)
    lift.scale.z=.155+.845*t
    cable.scale.z=16.702-lift.location.z-16.70*lift.scale.z
    for o,prop in [(lift,'location'),(lift,'scale'),(cable,'scale')]:
        o.keyframe_insert(data_path=prop,index=2,frame=f)
for o in (lift,cable):
    for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in fc.keyframe_points:
            k.interpolation='CONSTANT' if k.co.x<61 else 'LINEAR'
for name,eye in [('对位 · 正交正面',(0,-22,8)),('对位 · 正交侧面',(25,0,8))]:
    d=b.data.cameras.new(name);d.type='ORTHO';d.ortho_scale=39 if eye[0]==0 else 32
    o=b.data.objects.new(name,d)
    for q in b.data.scenes:q.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector((0,0,8))-o.location).to_track_quat('-Z','Y').to_euler()
for scene in b.data.scenes:
    scene.frame_set(3)
    for mark in scene.timeline_markers:
        if mark.frame==92:mark.name='② 同轴下降'
b.data.texts['00 · 双面吊牌与轨道'].write('\n轨道总升降仅保留 Z 轴位置和高度关键帧。第 61、97、133、217 帧分别检查收纳、中间、展开和复位。用俯视 · 屏轨轮廓、对位 · 正交正面或对位 · 正交侧面消除透视差。\n')
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'广州跨年-轨道垂直对位.blend'),compress=True)
