import bpy as B,math,sys,random,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).parent
engine='CYCLES'
def reset():
 B.ops.wm.read_factory_settings(use_empty=True)
def linear(x):return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
def mat(n,h,plush=False):
 q=B.data.materials.new(n);q.use_nodes=True
 rgb=tuple(linear(int(h[k:k+2],16)/255.) for k in (0,2,4));q.diffuse_color=(*rgb,1)
 nt=q.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*rgb,1)
 bs.inputs['Roughness'].default_value=.83 if plush else .57
 bs.inputs['Sheen Weight'].default_value=.20 if plush else .08
 if plush:
  tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=145
  tex.inputs['Detail'].default_value=2.4
  geom=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(geom.outputs['Object'],tex.inputs['Vector'])
  bmp=nt.nodes.new('ShaderNodeBump');bmp.inputs['Strength'].default_value=.29;bmp.inputs['Distance'].default_value=.012
  nt.links.new(tex.outputs['Fac'],bmp.inputs['Height']);nt.links.new(bmp.outputs['Normal'],bs.inputs['Normal'])
  soft=nt.nodes.new('ShaderNodeTexNoise');soft.inputs['Scale'].default_value=29;soft.inputs['Detail'].default_value=3.8;nt.links.new(geom.outputs['Object'],soft.inputs['Vector'])
  ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.16;ramp.color_ramp.elements[1].position=.86
  ramp.color_ramp.elements[0].color=(*(p*.50 for p in rgb),1);ramp.color_ramp.elements[1].color=(*(min(1,p*1.17) for p in rgb),1)
  nt.links.new(soft.outputs['Fac'],ramp.inputs['Fac']);nt.links.new(ramp.outputs['Color'],bs.inputs['Base Color'])
 return q
def mesh(n,v,f,ma,sub=0,smooth=True):
 m=B.data.meshes.new(n);m.from_pydata(v,[],f);m.update()
 o=B.data.objects.new(n,m);B.context.collection.objects.link(o)
 if isinstance(ma,(list,tuple)):
  for a in ma:m.materials.append(a)
 elif ma:m.materials.append(ma)
 for p in m.polygons:p.use_smooth=smooth
 if sub:
  s=o.modifiers.new('Soft sewn surface','SUBSURF');s.levels=min(1,sub);s.render_levels=sub
 return o
def uv(n,pos,scale,ma,rx=0,rz=0,ry=0):
 B.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=pos)
 o=B.context.object;o.name=n;o.scale=scale;o.rotation_euler=(rx,ry,rz)
 o.data.materials.append(ma);B.ops.object.shade_smooth()
 return o
def shape(n,prof,ma,p=2.4,holes=False):
 N=64;v=[];f=[]
 def pw(x):return math.copysign(abs(x)**(2./p),x)
 for z,a,b,y in prof:
  for j in range(N):
   t=2*math.pi*j/N;v.append((a*pw(math.cos(t)),y+b*pw(math.sin(t)),z))
 for i in range(len(prof)-1):
  for j in range(N): f.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
 f.extend([tuple(reversed(range(N))),tuple((len(prof)-1)*N+j for j in range(N))])
 mesh(n,v,f,ma,0)
 def front(x,z):
  i=0
  while i+1<len(prof)-1 and z>prof[i+1][0]:i+=1
  z0,a,b,y=prof[i];z1,c,d,t=prof[i+1];u=max(0,min(1,(z-z0)/(z1-z0)))
  rx=a+(c-a)*u; sep=b+(d-b)*u;yc=y+(t-y)*u
  return yc-sep*max(0,1-(abs(x)/max(rx,0.001))**p)**(1./p)
 return front
def smoothed_profile(a,steps=4):
 out=[]
 for i in range(len(a)-1):
  p0,p1,p2,p3=[a[k] for k in (max(0,i-1),i,i+1,min(len(a)-1,i+2))]
  for k in range(steps):
   u=k/steps
   q=lambda j:.5*((2*p1[j])+(-p0[j]+p2[j])*u+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*u*u+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*u**3)
   out.append((p1[0]+(p2[0]-p1[0])*u,max(.012,q(1)),max(.012,q(2)),q(3)))
 return out+[a[-1]]
def patch(n,xy,front,ma,lift=.013):
 from mathutils.geometry import tessellate_polygon
 import bmesh
 bm=bmesh.new(); v=[bm.verts.new((x,0,z)) for x,z in xy]
 faces=tessellate_polygon([[q.co.copy() for q in v]])
 for a,b,c in faces:
  if isinstance(a,int):
   bm.faces.new((v[a],v[b],v[c]))
  else:
   bm.faces.new(tuple(min(v,key=lambda q:(q.co-w).length_squared) for w in (a,b,c)))
 bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=5,use_grid_fill=True)
 bmesh.ops.triangulate(bm,faces=list(bm.faces))
 for q in bm.verts:q.co.y=front(q.co.x,q.co.z)-lift
 m=B.data.meshes.new(n);bm.to_mesh(m);bm.free()
 o=B.data.objects.new(n,m);B.context.collection.objects.link(o)
 m.materials.append(ma)
 for f in m.polygons:f.use_smooth=True
 s=o.modifiers.new('Thin sewn fabric applique','SOLIDIFY');s.thickness=.004
 return o
def tube(n,pts,ma,segments=32,bands=None):
 V=[];F=[];N=segments
 for i,(x,y,z,a,b) in enumerate(pts):
  cur=Vector((x,y,z));j=max(0,i-1);k=min(len(pts)-1,i+1);D=(Vector(pts[k][:3])-Vector(pts[j][:3])).normalized()
  K=D.cross(Vector((0,1,0))).normalized();Q=K.cross(D).normalized()
  for l in range(N):
   t=2*math.pi*l/N;V.append(cur+a*math.cos(t)*K+b*math.sin(t)*Q)
 for i in range(len(pts)-1):
  for j in range(N):F.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
 F+=[tuple(reversed(range(N))),tuple((len(pts)-1)*N+j for j in range(N))]
 o=mesh(n,V,F,ma,1)
 if bands:
  for p in o.data.polygons:
   if p.index<(len(pts)-1)*N:p.material_index=bands[p.index//N]
 return o
def seam(n,pts,front,ma,thick=.011,lift=.014):
 c=B.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=thick;c.bevel_resolution=3
 s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
 for q,(x,z) in zip(s.bezier_points,pts):
  q.co=(x,front(x,z)-lift,z);q.handle_left_type=q.handle_right_type='AUTO'
 o=B.data.objects.new(n,c);B.context.collection.objects.link(o);o.data.materials.append(ma);return o
def ellipse(x,z,rx,rz,N=64):
 return [(x+rx*math.cos(i*math.tau/N),z+rz*math.sin(i*math.tau/N)) for i in range(N)]
def pile(o,name,ma,count,length,mask=None):
 import mathutils.geometry as G
 # Limit fibers to the outer cloth; face marks and gloves remain clean and independently editable.
 random.seed(2147)
 m=o.data;m.calc_loop_triangles()
 ts=[t for t in m.loop_triangles if t.area>1e-8]
 total=[t.area for t in ts]
 c=B.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=.00093;c.bevel_resolution=0
 for t in random.choices(ts,weights=total,k=count):
  a,b,d=[m.vertices[i].co for i in t.vertices];uv=random.random();vw=random.random()
  if uv+vw>1:uv=1-uv;vw=1-vw
  p=a+(b-a)*uv+(d-a)*vw
  if mask and not mask(p):continue
  n=t.normal;g=length*(.50+.75*random.random());r=Vector((.12*(random.random()-.5),.11*(random.random()-.5),-.34))
  s=c.splines.new('POLY');s.points.add(2);s.points[0].co=(*(p-n*.001),1);s.points[1].co=(*(p+n*g*.56+r*g*.13),1);s.points[2].co=(*(p+n*g+r*g),1);s.points[2].radius=.18
 r=B.data.objects.new(name,c);B.context.collection.objects.link(r);r.data.materials.append(ma);r.hide_set(True)
 return r
def build_okk():
 coat=mat('Okk | sun-orange long pile','FC8F08',True);upper=mat('Okk | golden shoulder pile','FA9A03',True);face=mat('Okk | flat lemon face window','FEE878',True)
 foot=mat('Okk | caramel sole cloth','E88F46',True);pale=mat('Okk | pale lemon sewn trim','FFEC88',True);black=mat('Okk | black mouth fabric','161016',True);brown=mat('Okk | umber M applique','4E240D',True);tooth=mat('Okk | ivory teeth','FFF9EC',True);tongue=mat('Okk | muted lavender tongue','DDA9D5',True)
 f0=smoothed_profile([(0,.48,.31,.03),(.11,.58,.41,.04),(.25,.62,.43,.05),(.43,.572,.396,.04),(.65,.595,.43,.02),(.88,.67,.46,0),(1.04,.68,.465,0),(1.2,.62,.44,0),(1.34,.57,.41,0),(1.49,.46,.34,0),(1.59,.4,.27,-.01)])
 shape('Okk | continuous tapered terraced coat',f0,coat,2.65)
 pile(B.data.objects['Okk | continuous tapered terraced coat'],'Okk | render-only body pile',coat,4300,.018)
 for s in (-1,1):
  uv('Okk | amber overshoe '+str(s),(s*.30,-.09,.14),(.27,.40,.14),foot)
  tube('Okk | full soft sleeve '+str(s),[(s*.46,.01,1.45,.18,.21),(s*.6,.01,1.39,.23,.245),(s*.74,-.035,1.22,.235,.24),(s*.74,-.14,1.02,.206,.21),(s*.60,-.28,.88,.192,.19),(s*.57,-.33,.79,.142,.165),(s*.57,-.35,.76,.09,.125)],upper)
  for j in range(4):
   x=s*(.48+.069*j);z=.776+.019*(j-1.4)**2
   uv('Okk | finger cloth '+str(s)+'.'+str(j),(x,-.476+.006*j,z),(.041,.05,.115-.010*j),pale,ry=s*(.30-.046*j))
 # Soft angular ear silhouette sewn into the upper sides.
 for s in (-1,1):
  poly=[(.46,2.68),(.51,2.93),(.58,2.86),(.66,2.98),(.74,2.86),(.81,2.92),(.875,2.75),(.82,2.56),(.74,2.61),(.675,2.545),(.61,2.63),(.56,2.57)]
  pos=[(s*x,.005,z) for x,z in poly]+[(s*x,.115,z) for x,z in poly];N=len(poly)
  f=[tuple(range(N)),tuple(reversed(range(N,2*N)))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
  o=mesh('Okk | angular cushion leaf ear '+str(s),pos,f,pale);m=o.modifiers.new('Rounded stitched edges','BEVEL');m.width=.041;m.segments=5;m.limit_method='NONE'
 front=shape('Okk | orange cushion hood',smoothed_profile([(1.47,.28,.27,.015),(1.52,.49,.36,.02),(1.66,.66,.46,.026),(1.92,.71,.51,.025),(2.17,.68,.505,.024),(2.39,.62,.47,.024),(2.61,.53,.39,.025),(2.76,.40,.29,.024),(2.81,.24,.16,.025),(2.825,.06,.04,.025)]),coat,2.55)
 pile(B.data.objects['Okk | orange cushion hood'],'Okk | render-only hood pile',upper,4300,.022,lambda p:not(p.y<-.26 and abs(p.x)<.39 and 1.83<p.z<2.52))
 patch('Okk | lemon face insert',[(-.360,1.885),(-.354,1.99),(-.32,2.22),(-.292,2.408),(-.218,2.475),(.178,2.475),(.285,2.43),(.317,2.247),(.362,1.995),(.355,1.90),(.275,1.877),(-.269,1.876)],front,face,.017)
 patch('Okk | frown opening',[(-.265,1.99),(-.242,2.08),(-.176,2.139),(-.105,2.165),(-.007,2.164),(.101,2.167),(.191,2.133),(.242,2.059),(.259,1.995),(.153,2.01),(.02,2.017),(-.125,2.017)],front,black,.032)
 patch('Okk | small tongue',ellipse(-.015,2.017,.086,.034),front,tongue,.043)
 for s in (-1,1):
  patch('Okk | blunt triangular tooth '+str(s),[(s*.056,2.154),(s*.139,2.155),(s*.124,2.080),(s*.099,2.080)],front,tooth,.042)
 seam('Okk | expressive M brow',[(-.25,2.42),(-.052,2.28),(.018,2.242),(.115,2.32),(.217,2.435)],front,brown,.027,.033)
 seam('Okk | downward brow stroke',[(.18,2.391),(.18,2.34),(.182,2.253),(.185,2.199)],front,brown,.020,.034)
def build_welcome():
 gold=mat('Welcome | butter-yellow short pile','FFB328',True);cream=mat('Welcome | pale golden satin piping','FFE095',True);red=mat('Welcome | vermilion plush','E21831',True);dark=mat('Welcome | red boot cloth','CD2536',True);bright=mat('Welcome | bright embroidered vermilion','E60C23',True);black=mat('Welcome | deep brown face stitch','22131E',True);silver=mat('Welcome | ivory gray glove panels','E2E6E4',True)
 front=shape('Welcome | continuous pear-shaped yellow suit',smoothed_profile([(.10,.26,.20,.04),(.16,.50,.32,.04),(.23,.65,.39,.04),(.35,.76,.48,.04),(.56,.825,.56,.04),(.86,.836,.58,.04),(1.18,.80,.58,.04),(1.55,.73,.54,.035),(1.95,.69,.495,.032),(2.23,.67,.44,.03),(2.46,.61,.40,.03),(2.59,.48,.33,.04),(2.67,.25,.19,.035),(2.70,.055,.05,.035)]),gold,2.40)
 for s in (-1,1):
  uv('Welcome | grounded red shoe '+str(s),(s*.37,-.158,.13),(.30,.385,.14),dark,rz=-s*.15)
 # Raise the left palm as on the reference; keep one dedicated relaxed arm.
 for s,pts in [(-1,[(-.60,.035,1.91,.155,.15),(-.72,.02,1.95,.17,.17),(-.87,-.04,2.04,.165,.165),(-.93,-.18,2.19,.15,.15),(-.93,-.28,2.30,.145,.13)]),(1,[(.60,.05,1.58,.188,.17),(.74,.02,1.49,.19,.172),(.83,-.02,1.28,.17,.16),(.89,-.055,1.12,.155,.147),(.924,-.095,.98,.14,.13)])]:
  tube('Welcome | separate flexible sleeve '+str(s),pts,gold)
  p=pts[-1];x,y,z=p[:3];uv('Welcome | scarlet mitten '+str(s),(x,y-.03,z),(.19,.16,.19),red)
  uv('Welcome | pale rounded glove pad '+str(s),(x-.018,y-.146,z-.034),(.123,.081,.111),silver,ry=s*.25)
  uv('Welcome | separate pale thumb '+str(s),(x+.106,y-.05,z+.054),(.081,.072,.118),silver,ry=-s*.48)
 # Side padded striped lobes, separate material panels across the fan.
 for s in (-1,1):
  N,M=96,26; vv=[(0,-.249,0)];ff=[]
  for j in range(1,M):
   a=math.pi*j/M
   for k in range(N):
    t=math.tau*k/N
    vv.append((.48*math.sin(a)*math.cos(t),-.249*math.cos(a),.52*math.sin(a)*math.sin(t)))
  out=len(vv);vv.append((0,.249,0))
  for k in range(N):ff.append((0,1+k,1+(k+1)%N))
  for j in range(M-2):
   u=1+j*N
   for k in range(N):
    kk=(k+1)%N;ff.append((u+k,u+N+k,u+N+kk,u+kk))
  u=1+(M-2)*N
  for k in range(N):ff.append((u+k,out,u+(k+1)%N))
  o=mesh('Welcome | radial fabric-stripe lobe '+str(s),vv,ff,(cream,red),1);o.location=(s*.49,.085,2.69);o.rotation_euler.y=-s*.27
  for q in o.data.polygons:q.material_index=((q.index%N+6)//12)%2
 for s in (-1,1):
  uv('Welcome | vermilion crown fringe '+str(s),(s*.425,-.332,2.438),(.38,.185,.255),red,ry=s*.18)
  uv('Welcome | visible pale crown inset '+str(s),(s*.61,-.374,2.465),(.112,.118,.220),silver,ry=s*.30)
 # Central yellow padded end falls from the top of the crown; broad red/yellow bands.
 tube('Welcome | central overhanging striped crest',[(0,.04,3.19,.018,.025),(0,-.075,3.16,.122,.112),(0,-.197,3.075,.219,.167),(0,-.32,2.957,.249,.175),(0,-.41,2.874,.242,.166),(0,-.48,2.79,.224,.159),(0,-.528,2.711,.195,.144),(0,-.57,2.623,.161,.137),(0,-.598,2.529,.137,.127),(0,-.625,2.411,.131,.131),(0,-.639,2.291,.122,.123),(0,-.643,2.173,.101,.107),(0,-.64,2.12,.043,.05)],(gold,red,cream),bands=[2,1,1,1,2,2,1,1,0,0,0,0])
 for s in (-1,1):
  patch('Welcome | rounded stitched pupil '+str(s),ellipse(s*.23,2.085,.118,.145),front,black,.021)
  seam('Welcome | arched eye seam '+str(s),[(s*.46,2.07),(s*.43,2.18),(s*.34,2.28),(s*.23,2.33),(s*.13,2.34)],front,black,.016,.026)
  patch('Welcome | round cheek mark '+str(s),ellipse(s*.52,1.49,.053,.055),front,red,.024)
 uv('Welcome | rounded red clown nose',(0,front(0,2.01)-.088,2.01),(.121,.116,.120),bright)
 seam('Welcome | oversized red smile',[(-.46,1.92),(-.386,1.852),(-.242,1.744),(-.08,1.691),(0,1.681),(.122,1.699),(.278,1.77),(.422,1.88)],front,red,.077,.035)
 # The split is negative space between two editable embroidered applique islands.
 p=[(-.058,.332),(-.197,.353),(-.356,.48),(-.466,.643),(-.552,.815),(-.571,1.004),(-.54,1.161),(-.431,1.254),(-.305,1.263),(-.201,1.199),(-.135,1.092),(-.097,.972),(-.142,.866),(-.045,.789),(-.149,.628),(-.042,.563),(-.112,.425)]
 patch('Welcome | left broken-heart applique',p,front,red,.024)
 p=[(.084,.322),(.254,.41),(.409,.542),(.52,.708),(.572,.897),(.553,1.06),(.487,1.184),(.374,1.236),(.259,1.205),(.161,1.103),(.09,.972),(.139,.886),(.036,.756),(.128,.685),(.043,.512),(.101,.435)]
 patch('Welcome | right broken-heart applique',p,front,red,.024)
def track(obj,p):obj.rotation_euler=(Vector(p)-obj.location).to_track_quat('-Z','Y').to_euler()
def stage(name):
 sc=B.context.scene
 sc.render.engine='CYCLES';sc.cycles.samples=10;sc.cycles.use_denoising=True
 sc.render.resolution_x=540;sc.render.resolution_y=620;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG'; sc.world=B.data.worlds.new('Neutral studio');sc.world.use_nodes=True
 sc.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.16,.17,.23,1)
 sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.44
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 for n,l,e,s in [('Key',(-3,-5,5.2),550,4.2),('Fill',(3,-3.0,2.8),230,3.8),('Rim',(0,3.4,5),680,3.2)]:
  d=B.data.lights.new(n,'AREA');d.energy=e;d.shape='DISK';d.size=s
  o=B.data.objects.new(n,d);sc.collection.objects.link(o);o.location=l;track(o,(0,0,1.4))
 B.ops.mesh.primitive_plane_add(size=200);o=B.context.object;o.name='Studio floor preview only';o.location.z=-.014;o.data.materials.append(mat('Studio neutral mauve gray','414459'))
 scale=3.58 if name=='Welcome' else 3.38; z=1.56 if name=='Welcome' else 1.47
 for n,pos in [('Front',(0,-9,z)),('ThreeQuarter',(4.9,-7.5,z+.55)),('Side',(9,0,z)),('Back',(0,9,z))]:
  d=B.data.cameras.new(n);d.type='ORTHO';d.ortho_scale=scale
  o=B.data.objects.new(n,d);sc.collection.objects.link(o);o.location=pos;track(o,(0,0,z))
 sc.camera=B.data.objects['Front'];sc['Acceptance']='editable single-photograph candidate; camera and back geometry not photo-calibrated'
 sc['Source']='Studio physical line-up 5251697153671887'
def main(name,render):
 reset()
 (build_okk if name=='Okk' else build_welcome)()
 stage(name)
 # Isolate the editable asset from the presentation setup for append/instancing.
 sc=B.context.scene; asset=B.data.collections.new(name+' | EDITABLE MASCOT');studio=B.data.collections.new('STUDIO | cameras and lighting only')
 sc.collection.children.link(asset);sc.collection.children.link(studio)
 for o in tuple(sc.objects):
  dest=studio if o.type in ('CAMERA','LIGHT') or o.name.startswith('Studio floor') else asset
  for c in list(o.users_collection):c.objects.unlink(o)
  dest.objects.link(o)
 for view in ['Front','ThreeQuarter','Side','Back']:
  assert B.data.objects[view].type=='CAMERA'
 assert not B.data.libraries
 meshes=[o for o in asset.objects if o.type=='MESH'];assert len(meshes)>12
 B.context.preferences.filepaths.save_version=0
 target=P/(name+'-R01.blend');B.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
 B.ops.wm.open_mainfile(filepath=str(target));assert B.data.collections.get(name+' | EDITABLE MASCOT')
 from hashlib import sha256
 (P/(name+'-R01-QA.json')).write_text(json.dumps({'revision':'R01','status':'editable single-photograph candidate','verified_reopen':True,'external_asset_dependencies':0,'meshes':len(meshes),'sha256':sha256(target.read_bytes()).hexdigest(),'physical_reference_camera_calibrated':False,'rear_depth_inferred':True},indent=2))
 if render:
  sc=B.context.scene
  for view in ['Front','ThreeQuarter','Side','Back']:
   sc.camera=B.data.objects[view];sc.render.filepath=str(P/f'{name}-{view}.png');B.ops.render.render(write_still=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
main(args[0], 'render' in args)
