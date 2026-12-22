import bpy,json,hashlib
from pathlib import Path
P=Path.cwd();src=P/'Beijing-Lightning-Finale-R03-Lineup.blend';out=P/'Beijing-Lightning-Finale-R03b-Lineup-MediaReady.blend';assert not out.exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def img(name,p):
 i=bpy.data.images.load(str(p),check_existing=False);i.name=name;i.pack();i.filepath='//'+p.name;return i
l=img('R03 own camera return • left group',P/'R03-IMAG-Left-Original.png')
r=img('R03 own camera return • right group',P/'R03-IMAG-Right-Original.png')
ctl=bpy.data.objects['LIGHTNING R02 · 收官画面控制'];counts={'left':0,'right':0,'foh':0}
for mat in bpy.data.materials:
 if not mat.use_nodes:continue
 for node in mat.node_tree.nodes:
  if node.type!='TEX_IMAGE':continue
  if node.name=='Left IMAG original video slot':node.image=l;counts['left']+=1
  elif node.name=='Right IMAG original video slot':node.image=r;counts['right']+=1
  elif node.name=='FOH IMAG original video slot':node.image=r;counts['foh']+=1
assert counts['left']>=1 and counts['right']>=1 and counts['foh']==4,counts
for k in ('Left IMAG input','Right IMAG input','FOH IMAG input'):ctl[k]=1.0
bpy.data.objects['R03 · 终场正面 · 全22只与大屏'].data.lens=28.5
bpy.data.objects['R03 · 全员站位近景'].data.lens=26.5
ctl['R03 Preview Feed']='Own Blender camera stills for independent IMAG routing, not actual concert footage. Replace slots with authorized footage.'
for s in bpy.data.scenes:
 s['R03 screen media']='Packed own VJ + rendered character IMAG preview stills. Actual performance media not supplied. FOH independent input routing preserved.'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
qa=json.load(open(P/'R03-Lineup-QA.json'));qa.update({'parent_lineup_sha256':sha(src),'final_sha256':sha(out),'preview_media_slots':counts,'preview_media':'Original Blender render stills of stage groups, not source concert footage; left/right independent and FOH independent control, no original singer/vocal recording','user_authorized_audio':'Awaiting file; packed silent replacement track','reopened':False});(P/'R03b-Lineup-QA.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2))
print('MEDIA READY',counts,qa['final_sha256'],flush=True)
