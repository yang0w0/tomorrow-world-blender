import bpy as b,sys
from pathlib import Path
D=Path(__file__).parent.parent/'build';D.mkdir(exist_ok=True)
s=b.context.scene
args=sys.argv[sys.argv.index('--')+1:];s.render.resolution_percentage=int(args[0]);s.cycles.samples=int(args[1])
for key in args[2:]:
 code,f=key.split('-')
 s.render.resolution_x,s.render.resolution_y=(1380,610) if code=='10' else (1920,1080)
 s.frame_set(int(f));s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(code))
 s.render.filepath=str(D/(key+'.png'));b.ops.render.render(write_still=True)
