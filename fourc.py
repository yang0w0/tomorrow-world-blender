import bpy as b,glob,os,numpy as np
for i,(k,n,h) in enumerate(zip(['RabbitTwo-R02','DJ-R05b','Goodbye-R05','Welcome-R02b'],['RabbitTwo-R03','DJ-R06','Goodbye-R06','Welcome-R03'],[1.95,3.52,2.87,3.44])):
 b.ops.wm.open_mainfile(filepath=os.path.abspath(glob.glob('base/Roman101/'+k+'/*.blend')[0]))
 s=b.context.scene
 def warp(a):
  x,y,z=a.T;u=np.abs(x);sg=np.clip(x/.15,-1,1);cl=lambda a:np.clip(a,0,1)
  if 'pile' not in o.name.lower() and any(t in o.name.lower() for t in ['foot','leg','trouser','boot','shoe','thigh','cuff']):sg=np.full_like(x,np.sign(x.mean()))
  if 'yarn pile' in o.name.lower():sg=strands
  if i==0:
   arm=cl((u-.485)/.16)*cl((1.22-z)/.19)*cl((z-.425)/.13)
   leg=cl((.54-z)/.22)
   return np.stack([x*(1.01-.14*leg)-sg*.205*arm+sg*.048*leg,y+.32*arm,z+.19*arm+.048*cl(z/.53)],1)
  if i==1:
   arm=cl((u-.442)/.49)*cl((2.09-z)/.18)*cl((z-1.13)/.1)
   leg=cl((1.07-z)/.91)
   if "mitten" in o.name:arm=np.ones_like(x)
   return np.stack([x*(1.03-.105*leg)+sg*(.17*leg+.095*arm),y,z+arm*np.where(x<0,.68,.42)-.135*cl((z-2.84)/.58)],1)
  if i==2:
   leg=cl((1.12-z)/.88);cap=cl((z-1.94)/.33)
   return np.stack([x*(1-.13*leg)+sg*.13*leg,y,z-.24*x*cap+.045*cl(z/.95)],1)
  leg=cl((1.13-z)/.74);arm=cl((u-.70)/.26)*cl((2.16-z)/.52)*cl((z-1.04)/.12)
  if any(t in o.name for t in ['glove','palm','wrist','forearm']):arm=np.ones_like(x)
  return np.stack([x*(1-.08*leg-.16*cl((z-2.43)/.39))+sg*.325*leg-sg*.22*arm,y-.41*arm,z+.41*arm-.195*cl((z-2.55)/.88)],1)
 for o in s.objects:
  if o.type not in ('MESH','CURVE') or 'floor' in o.name.lower():continue
  if o.data.users>1:o.data=o.data.copy()
  m=np.array(o.matrix_world);inv=np.linalg.inv(m)
  def change(v):
   a=np.array(v).reshape(-1,3)@m[:3,:3].T+m[:3,3]
   return warp(a)@inv[:3,:3].T+inv[:3,3]
  if o.type=='MESH':
   vs=o.data.vertices;v=np.empty(3*len(vs),np.float32);vs.foreach_get('co',v);vs.foreach_set('co',change(v).astype(np.float32).ravel());o.data.update()
  else:
   p=[a for sp in o.data.splines for a in sp.points]
   if p:
    if 'yarn pile' in o.name.lower():strands=np.array([np.sign(sp.points[0].co.x) for sp in o.data.splines for pt in sp.points])
    for a,v in zip(p,change([a.co[:3] for a in p])):a.co=(*v,a.co.w)
   for sp in o.data.splines:
    for a in sp.bezier_points:a.co=change(a.co[:])[0]
 cam=s.objects['Front'];s.camera=cam;cam.location.z=h/2;cam.data.type='ORTHO';cam.data.ortho_scale=h*1.15
 s.render.resolution_x=510;s.render.resolution_y=620;s.render.resolution_percentage=100;s.render.filepath='//'+n+'.png'
 for txt in list(b.data.texts):
  print('TEXT',txt.name,len(txt.as_string()),txt.as_string()[:120])
  b.data.texts.remove(txt)
 n+='c';s.render.filepath='//'+n+'.png'
 p=os.path.abspath(n+'.blend');b.ops.wm.save_as_mainfile(filepath=p,compress=True)
 b.ops.wm.open_mainfile(filepath=p);s=b.context.scene
 print('AUDIT',n,list(b.utils.blend_paths()),[a.name for a in b.data.images if a.packed_file],len(b.data.texts),flush=True)
 for o in s.objects:
  if 'floor' in o.name.lower():o.hide_render=True
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=4;s.cycles.use_denoising=True;s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
 b.ops.render.render(write_still=True)
