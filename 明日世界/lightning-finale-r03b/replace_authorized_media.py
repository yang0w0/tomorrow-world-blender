"""Replace preview feeds and silent track with user-authorized media. Do not publish source footage."""
import argparse,sys
from pathlib import Path
import bpy
a=argparse.ArgumentParser()
a.add_argument('--out',required=True)
for n in ('left-video','right-video','foh-video','vj-video','audio'):a.add_argument('--'+n)
a.add_argument('--audio-offset-seconds',type=float,default=0.)
opt=a.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(opt.out).resolve();assert not out.exists() and out!=Path(bpy.data.filepath).resolve()
ctl=bpy.data.objects['LIGHTNING R02 · 收官画面控制'];scene=bpy.data.scenes['R03 · 闪电视听时间轴（需授权音轨）']
slots=[('Left IMAG original video slot','Left IMAG input',opt.left_video),('Right IMAG original video slot','Right IMAG input',opt.right_video),('FOH IMAG original video slot','FOH IMAG input',opt.foh_video),('Replace with authorized original VJ still','Original VJ input',opt.vj_video)]
for node_name,prop,path in slots:
 if not path:continue
 p=Path(path).resolve();assert p.is_file();im=bpy.data.images.load(str(p),check_existing=False);im.source='MOVIE'
 for mat in bpy.data.materials:
  if not mat.use_nodes:continue
  node=mat.node_tree.nodes.get(node_name)
  if node and node.type=='TEX_IMAGE':
   node.image=im;node.image_user.frame_start=1;node.image_user.frame_duration=scene.frame_end;node.image_user.use_auto_refresh=True;node.image_user.use_cyclic=False
 ctl[prop]=1.0
if opt.audio:
 p=Path(opt.audio).resolve();assert p.is_file();seq=scene.sequence_editor
 for st in list(seq.strips):
  if st.type=='SOUND':seq.strips.remove(st)
 st=seq.strips.new_sound('AUTHORIZED LIGHTNING AUDIO',str(p),channel=2,frame_start=1)
 if opt.audio_offset_seconds>0:st.frame_offset_start=round(opt.audio_offset_seconds*scene.render.fps);st.frame_final_start=1
 st.frame_final_end=min(scene.frame_end+1,st.frame_final_end)
 scene['Audio status']='User-authorized audio linked; cue timing requires synchronization against supplied track.'
 if st.sound.packed_file:st.sound.unpack(method='USE_ORIGINAL')
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
