import bpy, json, hashlib, math, sys
from pathlib import Path
from mathutils import Vector
P=Path.cwd(); data={}
def bb(o):
 try:
  pts=[o.matrix_world@Vector(c) for c in o.bound_box];return [[round(min(p[i] for p in pts),3) for i in range(3)],[round(max(p[i] for p in pts),3) for i in range(3)]]
 except:return None
for f in sorted(P.glob('assets/*/*.blend')):
 if f.parent.name=='stage':continue
 key=f.parent.name
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False);bpy.context.view_layer.update();d={'file':str(f.relative_to(P)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'scenes':[],'collections':[],'objects':[],'images':[]}
 for s in bpy.data.scenes:
  d['scenes'].append({'name':s.name,'camera':s.camera.name if s.camera else None,'fps':s.render.fps,'frame_start':s.frame_start,'frame_end':s.frame_end,'members':len(s.objects),'engine':s.render.engine,'resolution':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],'seq': [x.name for x in s.sequence_editor.strips] if s.sequence_editor else []})
 for c in bpy.data.collections:d['collections'].append({'name':c.name,'objects':len(c.objects),'all_objects':len(c.all_objects),'hide_render':c.hide_render})
 for o in bpy.data.objects:
  n=o.name.lower()
  if key=='stage' and not(any(k in n for k in ('deck','platform','main','stage','runway','lift','screen','imag','foh','camera','confetti','lightning','spot','beam','perform','center','finale')) or o.type=='CAMERA'):continue
  d['objects'].append({'name':o.name,'type':o.type,'bb':bb(o) if o.type in ('MESH','CURVE','FONT','SURFACE') else None,'loc':list(o.matrix_world.translation),'matrix':[list(r) for r in o.matrix_world],'parent':o.parent.name if o.parent else None,'collections':[c.name for c in o.users_collection],'render':not o.hide_render,'viewport':not o.hide_viewport,'mat':[m.name if m else '' for m in o.data.materials] if hasattr(o.data,'materials') else []})
 d['images']=[{'name':i.name,'source':i.source,'packed':bool(i.packed_file),'filepath':i.filepath} for i in bpy.data.images]
 data[key]=d; (P/'asset-world-matrices.json').write_text(json.dumps(data,ensure_ascii=False,indent=2));print('INVENTORY',key,len(d['objects']),len(bpy.data.objects),d['scenes'],flush=True)
