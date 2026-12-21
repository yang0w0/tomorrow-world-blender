from pathlib import Path
import bpy as b
from mathutils import Vector
out=Path(__file__).resolve().parents[1]/'stage'
s=b.context.scene
cam=s.objects['全场 · 轨道与地台']
for sc in b.data.scenes:
    for key in ('连续螺旋轨道','高位外回弯','车辆','轨道总升降','双面像素心 · 悬挂总控'):
        assert sc.objects[key]==s.objects[key]
    sc.frame_set(27)
    sc.camera=cam
    sc['主舞台版本']='V10 · 斜轨环抱螺旋'
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active
        sp.camera=cam
        sp.lens=21
        r=sp.region_3d
        r.view_perspective='PERSP'
        r.view_rotation=cam.matrix_world.to_quaternion()
        r.view_distance=26
        r.view_location=cam.location+r.view_rotation@Vector((0,0,-26))
assert not b.data.libraries
s.render.filepath='//渲染/主舞台-'
b.ops.wm.save_as_mainfile(filepath=str(out/'广州跨年-主舞台10.blend'),compress=True)
b.ops.wm.open_mainfile(filepath=str(out/'广州跨年-主舞台10.blend'))
b.ops.file.report_missing_files()
s=b.context.scene
assert s.camera.name=='全场 · 轨道与地台' and s.frame_current==27
s.eevee.taa_render_samples=28
s.render.filepath=str(out/'主舞台10-27.png')
b.ops.render.render(write_still=True,scene=s.name)
