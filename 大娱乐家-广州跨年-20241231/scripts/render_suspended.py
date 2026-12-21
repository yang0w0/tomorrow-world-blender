import bpy as b,sys
from pathlib import Path
out=Path(b.data.filepath).parent
s=b.context.scene
if 'cycles' in sys.argv:
    s=b.data.scenes['02 · Cycles 原画出图']
    b.context.window.scene=s
    jobs=[(3,'吊牌 · 正面','正面'),(3,'吊牌 · 背面','背面'),(3,'吊牌 · 斜侧','侧面'),(27,'升降 · 观众席','原台标高')]
else:
    jobs=[(3,'升降 · 观众席','收纳'),(96,'升降 · 观众席','下降'),(133,'升降 · 观众席','展开')]
    s.eevee.taa_render_samples=12
if 'quick' in sys.argv:s.render.resolution_percentage=50
for f,n,label in jobs:
    s.frame_set(f);assert s.objects[n].type=='CAMERA';s.camera=s.objects[n]
    s.render.filepath=str(out/(label+'.png'));s.render.image_settings.file_format='PNG'
    b.context.view_layer.update();s.frame_set(f);b.ops.render.render(write_still=True,scene=s.name)
