import bpy,json,hashlib
from pathlib import Path
P=Path.cwd();p=P/'Beijing-Lightning-Finale-R03b-Lineup-MediaReady.blend';q=json.load(open(P/'R03b-Lineup-QA.json'));assert hashlib.sha256(p.read_bytes()).hexdigest()==q['final_sha256']
c=bpy.data.collections['R03 · 罗曼101 · 22人终场站位（可编辑）'];assert len(c.children)==22
scenes=[bpy.data.scenes[n] for n in ('实时渲染 - EEVEE','4K 成片 - Cycles')]
for s in scenes:assert c.name in s.collection.children;assert s.camera.name=='R03 · 终场正面 · 全22只与大屏'
counts={k:0 for k in ('Left IMAG original video slot','Right IMAG original video slot','FOH IMAG original video slot')}
for m in bpy.data.materials:
 if m.use_nodes:
  for n in m.node_tree.nodes:
   if n.name in counts:assert n.image and n.image.packed_file;counts[n.name]+=1
assert list(counts.values())==[1,1,4],counts
edit=bpy.data.scenes['R03 · 闪电视听时间轴（需授权音轨）'];tracks=list(edit.sequence_editor.strips);assert len(tracks)==2 and any(t.type=='SOUND' and t.sound.packed_file for t in tracks)
q['reopened']=True;q['reopened_group_count']=len(c.children);q['media_slots_verified']=counts;q['sequence_tracks']=[{'name':t.name,'type':t.type,'frame_start':t.frame_final_start,'frame_end':t.frame_final_end} for t in tracks];q['external_images']=[i.name for i in bpy.data.images if i.source in ('FILE','MOVIE','SEQUENCE') and not i.packed_file];assert not q['external_images'];(P/'R03b-Lineup-QA.json').write_text(json.dumps(q,ensure_ascii=False,indent=2));print('REOPEN QA',q['reopened_group_count'],counts,q['sequence_tracks'],flush=True)
