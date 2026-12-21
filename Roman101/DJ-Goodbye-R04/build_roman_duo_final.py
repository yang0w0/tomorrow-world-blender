import bpy, math, os, sys, json
from mathutils import Vector
from math import sin,cos,pi,copysign
from pathlib import Path
A=Path(__file__).resolve().parent
which=sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "DJ"
def mat(label,col,rough=.8,frac=.10):
 m=bpy.data.materials.new(label);m.diffuse_color=(*col,1);m.use_nodes=True
 ns=m.node_tree.nodes;lk=m.node_tree.links;p=ns.get("Principled BSDF")
 p.inputs["Base Color"].default_value=(*col,1);p.inputs["Roughness"].default_value=rough
 p.inputs["Specular IOR Level"].default_value=.27
 p.inputs["Sheen Weight"].default_value=frac
 if frac:
  t=ns.new("ShaderNodeTexNoise");t.inputs['Scale'].default_value=143;t.inputs['Detail'].default_value=3
  bump=ns.new("ShaderNodeBump");bump.inputs['Strength'].default_value=.22;bump.inputs["Distance"].default_value=.017
  lk.new(t.outputs["Fac"],bump.inputs["Height"]);lk.new(bump.outputs["Normal"],p.inputs["Normal"])
 return m
def obj(name,v,f,m):
 mesh=bpy.data.meshes.new(name+" • editable");mesh.from_pydata(v,[],f);mesh.update()
 o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o)
 if m: o.data.materials.append(m)
 for p in mesh.polygons:p.use_smooth=True
 return o
def signed(x,e):return copysign(abs(x)**e,x)
def form(name,rows,m,exp=1, n=72):
 # rows are z,xrad,yrad,cx,cy, ordered low to high.
 vs=[(rows[0][3],rows[0][4],rows[0][0])]
 ringrows=[r for r in rows if r[1]>0 and r[2]>0]; 
 for z,rx,ry,cx,cy in ringrows:
  vs.extend((cx+rx*signed(cos(2*pi*i/n),exp),cy+ry*signed(sin(2*pi*i/n),exp),z) for i in range(n))
 vs.append((rows[-1][3],rows[-1][4],rows[-1][0]))
 fs=[(0,1+(i+1)%n,1+i) for i in range(n)]
 for j in range(len(ringrows)-1):
  fs.extend((1+j*n+i,1+j*n+(i+1)%n,1+(j+1)*n+(i+1)%n,1+(j+1)*n+i) for i in range(n))
 h=1+(len(ringrows)-1)*n;fs.extend((len(vs)-1,h+i,h+(i+1)%n) for i in range(n))
 return obj(name,vs,fs,m)
def uv(name,p,s,m, ry=0, seg=40):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=24,location=p)
 o=bpy.context.object;o.name=name;o.scale=s;o.rotation_euler.y=ry;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def plushbox(name,p,sz,m,roundness):
 x,y,z=sz
 bpy.ops.mesh.primitive_cube_add(size=1,location=p)
 o=bpy.context.object;o.name=name;o.dimensions=(x,y,z)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(m)
 b=o.modifiers.new("Sewn rounded edge","BEVEL");b.width=roundness;b.segments=7
 b.affect='EDGES'
 b=o.modifiers.new("Broad faces hold shape","WEIGHTED_NORMAL");b.keep_sharp=True
 for f in o.data.polygons:f.use_smooth=True
 return o
def tube(name,coords,r,m,res=4):
 d=bpy.data.curves.new(name,"CURVE");d.dimensions='3D';d.resolution_u=24;d.bevel_depth=r;d.bevel_resolution=res;d.use_fill_caps=True
 sp=d.splines.new('BEZIER');sp.bezier_points.add(len(coords)-1)
 for p,c in zip(sp.bezier_points,coords): 
  p.co=c;p.handle_left_type=p.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.data.materials.append(m)
 return o
def limb(name,a,b,r1,r2,m):
 v=Vector(b)-Vector(a);center=(Vector(a)+Vector(b))/2
 o=uv(name,center,(r1,r2,v.length*.57),m);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def flatpoly(name,points,y,depth,m):
 n=len(points);vs=[(x,y,z) for x,z in points]+[(x,y+depth,z) for x,z in points]
 fs=[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
 o=obj(name,vs,fs,m)
 for v in o.data.polygons:v.use_smooth=False
 b=o.modifiers.new("Soft felt edge","BEVEL");b.width=min(depth*.26,.022);b.segments=4
 o.modifiers.new("Soft normals","WEIGHTED_NORMAL");return o
def heart(name,p,w,h,depth,m,rot=0):
 # Closed filled fleece panel from polar boundary; fitted y curvature done by p, edge thickness remains editable.
 cx,y,cz=p;pts=[]
 for j in range(96):
  t=2*pi*j/96;x=16*sin(t)**3/32*w;z=(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)+2.5)/29*h
  pts.append((cx+x*cos(rot)+z*sin(rot),cz-x*sin(rot)+z*cos(rot)))
 return flatpoly(name,pts,y,depth,m)
def disc(name,x,y,z,r,depth,m): return uv(name,(x,y,z),(r,depth,r),m)
def clear():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.unit_settings.system='METRIC';s.render.image_settings.file_format='PNG';s.render.film_transparent=False
 return s
def named_collection(n):
 c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
def relocate(o,c):
 for old in list(o.users_collection):old.objects.unlink(o)
 c.objects.link(o)
def point_at(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def cam(n,pos,ctr):
 d=bpy.data.cameras.new(n);d.type='ORTHO';d.ortho_scale=3.84;o=bpy.data.objects.new(n,d)
 s.collection.objects.link(o);o.location=pos;point_at(o,ctr);return o
def light(n,pos,power,size,c):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=c
 o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=pos;point_at(o,(0,0,1.5))
def setup():
 global s
 s=clear()
s=clear();black=mat('Graphite short brushed fabric',(.017,.011,.021),.84,.12);ivory=mat('Textile eyes spark and tooth',(.93,.94,.83),.82,.16)
if which=="DJ":
 red=mat('Vivid orange-red costume velour',(.86,.060,.012),.81,.26);orange=mat('Warm seam edge',(.98,.153,.023),.82,.25)
 yellow=mat('Warm lemon fuzzy felt',(.98,.72,.10),.88,.26);pale=mat('Pale yellow speaker cloth',(.94,.78,.24),.91,.23)
 violet=mat('Lilac leg pile',(.31,.17,.56),.87,.29);lilac=mat('Lilac-magenta sound cassette',(.75,.19,.59),.86,.2);slot=mat('Muted sage embroidered slot',(.35,.33,.19),.9,.22)
 # Front photo originally photographed posing at a tilt. Geometry is the neutral costume, not the pose distortion.
 plushbox('Body • sewn radio cabinet',(0,.035,1.055),(1.27,.68,1.01),red,.123)
 hd=form('Head • continuous radio case, sewn two-tone panel',[(1.535,0,0,0,.014),(1.537,.67,.26,0,.01),(1.577,.765,.319,0,.004),(1.644,.822,.349,0,.002),(1.71,.854,.366,0,0),(1.97,.86,.37,0,0),(2.022,.86,.37,0,0),(2.079,.86,.37,0,0),(2.266,.85,.367,0,0),(2.321,.826,.352,0,.004),(2.389,.763,.319,0,.008),(2.432,.674,.263,0,.013),(2.434,0,0,0,.015)],yellow,.305,96)
 hd.data.materials.append(red)
 for f in hd.data.polygons:
  if f.center.z>=2.022:f.material_index=1
 for sign in [-1,1]:
  x=sign*.407
  limb(f'Antenna loop stem {sign}',(x,.02,2.33),(x+sign*.025,.026,2.833),.145,.12,red)
  # The official three-view identifies a left zigzag and right heart; both are fabric tips.
  xx=x+sign*.035
  if sign==1: heart('Right antenna sewn heart',(xx,-.113,2.918),.238,.205,.190,yellow,-.12)
  else: flatpoly('Left antenna sewn lightning',[(xx-.125,3.003),(xx+.008,3.052),(xx+.005,2.965),(xx+.064,2.972),(xx+.037,2.873),(xx-.082,2.778),(xx-.035,2.910),(xx-.102,2.897)],-.105,.168,yellow)
  for zz in (2.56,2.634,2.708):
   bpy.ops.mesh.primitive_torus_add(major_segments=40,minor_segments=14,location=(xx,.02,zz),major_radius=.112,minor_radius=.022)
   o=bpy.context.object;o.name='Soft padded antenna wrap';o.data.materials.append(orange)
   for f in o.data.polygons:f.use_smooth=True
 flatpoly('Rear understated sewn diamond',[(-.054,.708),(.012,.762),(.068,.710),(.012,.657)],.379,.014,yellow)
 # Dial sizes are intentionally asymmetric, like the source.
 for label,x,z,r in [('Large',-.369,2.119,.237),('Small',.395,2.036,.138)]:
  disc(f'{label} • outer padded bezel',x,-.353,z,r,.074,yellow)
  disc(f'{label} • recessed graphite face',x,-.421,z,r*.61,.018,black)
  n=12
  for j in range(n):
   a=j*2*pi/n
   r0=r*(.365 if j%3==0 else .48)
   xx=x+cos(a)*r0;zz=z+sin(a)*r0
   o=uv(f'{label} dial woven index {j+1}',(xx,-.438,zz),(r*.080,.010,r*(.184 if j%3==0 else .102)),pale,-a+pi/2,24)
  uv(f'{label} hub stitch',(x-r*.048,-.437,z+r*.034),(r*.075,.010,r*.078),orange,0,24)
 plushbox('Short soft sage sound slot',(0.018,-.368,1.970),(.211,.046,.063),slot,.027)
 plushbox('Lilac cassette strip',(0,-.368,1.688),(.733,.077,.156),lilac,.065)
 for x,h in [(-.233,.044),(-.101,.062),(.012,.060),(.117,.079),(.232,.033)]:
  plushbox('Cassette indicator',[x,-.410,1.690],(.051,.016,h),ivory,.007)
 for x in (-.638,.634):disc('Cassette corner embroidery',x,-.359,1.731,.032,.012,lilac)
 for i,z in enumerate((1.40,1.166,.939)):disc(f'Left raised button {i+1}',-.431,-.305,z,.086,.026,pale)
 for sx,tailz in [(-1,1.036),(1,.923)]:
  limb(f'Outer sleeve {sx}',(sx*.51,0,1.374),(sx*.974,-.027,tailz),.181,.166,red)
  uv(f'Yellow fabric mitten {sx}',(sx*.995,-.024,tailz-.015),(.159,.113,.09),yellow,sx*-.33)
 for sx in (-1,1):
  form(f'Lilac lower pile leg {sx}',[(.037,0,0,sx*.279,-.08),(.044,.208,.211,sx*.279,-.083),(.092,.238,.257,sx*.279,-.076),(.255,.213,.222,sx*.277,-.033),(.56,.187,.19,sx*.256,.014),(.74,.19,.179,sx*.235,.008),(.775,0,0,sx*.233,.008)],violet,.8)
  form(f'Red softened DJ footwear {sx}',[(.029,0,0,sx*.283,-.104),(.033,.195,.246,sx*.283,-.104),(.079,.231,.275,sx*.285,-.101),(.151,.214,.253,sx*.284,-.102),(.239,.172,.197,sx*.281,-.090),(.267,0,0,sx*.281,-.077)],red,.73)
else:
 yellow=mat('Deep sunflower long-pile body',(.94,.635,.019),.92,.35); cap=mat('Soft golden-orange cap velour',(.98,.475,.055),.86,.3)
 band=mat('Deeper orange brim band',(.92,.187,.015),.87,.25);spot=mat('Yellow-apricot spot appliqué',(.99,.74,.108),.87,.28);hmat=mat('Warm orange chest heart cloth',(.97,.369,.040),.89,.28)
 form('Yellow plush • continuous face and torso',[(.55,0,0,0,.02),(.59,.211,.252,0,.024),(.745,.361,.317,0,.023),(.99,.497,.344,0,0),(1.225,.517,.365,0,0),(1.49,.475,.355,0,.016),(1.74,.435,.327,0,.024),(1.92,.424,.33,0,.016),(2.083,.463,.312,0,.017),(2.21,.466,.268,0,.017),(2.27,0,0,0,.017)],yellow,.80)
 for sx in (-1,1):
  form(f'Yellow leg {sx}',[(.031,0,0,sx*.238,-.077),(.035,.189,.212,sx*.245,-.085),(.12,.221,.251,sx*.249,-.063),(.376,.205,.209,sx*.245,-.012),(.612,.22,.213,sx*.235,.023),(.85,.238,.223,sx*.216,.015),(1.03,0,0,sx*.208,.015)],yellow,.78)
  form(f'Goodbye warm dark foot {sx}',[(.027,0,0,sx*.25,-.118),(.031,.212,.240,sx*.25,-.118),(.084,.245,.27,sx*.249,-.112),(.152,.215,.239,sx*.247,-.095),(.233,.173,.179,sx*.246,-.071),(.241,0,0,sx*.245,-.066)],band,.81)
  limb(f'Elongated furry mitten sleeve {sx}',(sx*.33,.029,1.842),(sx*1.037,-.12,1.002),.216,.182,yellow)
  uv(f'Orange soft cap-side seed {sx}',(sx*.507,.012,1.938),(.145,.131,.139),hmat)
 # Mushroom top observed broad on the cloth costume. Hidden cap rear/sole remain inferred.
 caprows=[(2.035,0,0,0,.028),(2.038,.35,.31,0,.033),(2.075,.839,.609,0,.03),(2.113,1.011,.690,0,.036),(2.166,1.067,.711,0,.043),(2.218,1.08,.713,0,.050),(2.296,1.023,.696,-.008,.051),(2.382,.885,.608,-.012,.05),(2.535,.643,.473,-.016,.053),(2.684,.378,.321,-.023,.068),(2.782,.181,.184,-.021,.069),(2.811,.03,.036,-.025,.062),(2.814,0,0,-.025,.062)]
 co=form('Broad soft mushroom canopy',caprows,cap,.95);co.data.materials.append(band)
 for f in co.data.polygons:
  if f.center.z<=2.219:f.material_index=1
 # Embroidered spots follow geometric canopy, rather than sitting as separate globes.
 def radius(z):
  for a,b in zip(caprows,caprows[1:]):
   if a[0]<=z<=b[0]:
    t=(z-a[0])/(b[0]-a[0]);return [a[k]*(1-t)+b[k]*t for k in (1,2,3,4)]
  return caprows[-2][1:]
 def capspot(n,title,u,z,uw,zh):
  pts=[(u,z)]+[(u+uw*cos(2*pi*j/n),z+zh*sin(2*pi*j/n)) for j in range(n)]
  verts=[]
  for a,h in pts:
   rx,ry,cx,cy=radius(h)
   verts.append((cx+(rx+.004)*signed(cos(a),.95),cy+(ry+.006)*signed(sin(a),.95),h))
  o=obj(title,verts,[(0,1+j,1+(j+1)%n) for j in range(n)],spot)
  m=o.modifiers.new('Bound textile spot','SOLIDIFY');m.thickness=.004;m.offset=0
 for name,u,z,w,h in [('Left cap patch',-2.36,2.348,.17,.103),('Right cap patch',-.92,2.433,.162,.092),('Upper cap patch',-1.68,2.703,.21,.068),('Side patch inferred',.62,2.395,.143,.083),('Rear patch inferred',2.14,2.45,.163,.071)]:capspot(64,name,u,z,w,h)
 # Top orange heart on sprout and large orange chest patch.
 limb('Top orange sprout neck',(.423,.213,2.632),(.48,.201,2.832),.043,.044,hmat)
 heart('Top padded heart',(.478,.097,2.897),.29,.230,.135,hmat,-.13)
 heart('Orange front heart appliqué',(0,-.373,1.353),.466,.542,.061,hmat,.03)
 flatpoly('Warm yellow embroidered split lightning',[(-.045,1.587),(.053,1.568),(.006,1.449),(.076,1.456),(-.043,1.333),(-.018,1.430),(-.075,1.414)],-.385,.012,spot)
 uv('Small orange rear seam button',(0,.317,.927),(.055,.043,.068),hmat)
 for sx,z in [(-1,1.921),(1,1.941)]:
  x=sx*.214
  uv(f'Embroidered eye {sx}',(x,-.313,z),(.068,.034,.111),black,sx*-.08)
  uv(f'Eye ivory reflection {sx}',(x+.018,-.345,z+.032),(.019,.009,.040),ivory)
  tube(f'Eye lower flick {sx}',[(x-sx*.111,-.325,z+.006),(x-sx*.081,-.340,z-.061),(x-sx*.026,-.347,z-.079)],.010,black)
 uv('Tiny outlined nose',(0,-.338,1.989),(.022,.014,.023),black)
 uv('Nose highlight',(0,-.352,1.990),(.012,.006,.013),spot)
 tube('Fine curved smile',[(-.17,-.338,1.865),(-.067,-.353,1.833),(.066,-.352,1.84),(.169,-.328,1.894)],.014,black)
 flatpoly('Larger visible pale fang',[(-.09,1.853),(-.013,1.837),(-.051,1.736)],-.369,.030,ivory)
 flatpoly('Smaller pale fang • reference styling estimate',[(.011,1.846),(.053,1.853),(.037,1.795)],-.367,.024,ivory)
# QA document, protected object grouping and standalone neutral scene.
sculpt=list(s.objects); c_geo=named_collection(which+' | editable costume')
for o in sculpt:relocate(o,c_geo)
def textile_pile(targets,mat, density, low, high, seed):
 import random,bisect
 rng=random.Random(seed); c=named_collection(which+' | render-only groom')
 chest=[]; theta=.03
 for j in range(48):
  a=2*pi*j/48;x=16*sin(a)**3/32*(.466*1.025);z=(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a)+2.5)/29*(.542*1.025)
  chest.append((x*cos(theta)+z*sin(theta),1.353-x*sin(theta)+z*cos(theta)))
 def inside_panel(x,z):
  if not -0.244<x<0.244 or not 1.035<z<1.69:return False
  return sum((a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0] for a,b in zip(chest,chest[1:]+chest[:1]))%2==1
 curve=bpy.data.curves.new(c.name,'CURVE');curve.dimensions='3D';curve.bevel_depth=.0021;curve.bevel_resolution=0;curve.resolution_u=1
 for source in targets:
  bpy.context.view_layer.update()
  e=source.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=e.to_mesh();mesh.calc_loop_triangles();M=e.matrix_world
  normal_matrix=M.to_3x3().inverted().transposed(); acc=[]; tri=[]
  for face in mesh.loop_triangles:
   v=[M@mesh.vertices[i].co for i in face.vertices]; area=(v[1]-v[0]).cross(v[2]-v[0]).length*.5
   if area>1e-9:acc.append(area+(acc[-1] if acc else 0));tri.append((v,tuple(mesh.vertices[i].normal.copy() for i in face.vertices)))
  if not acc:e.to_mesh_clear();continue
  for _ in range(round(acc[-1]*density)):
   if len(curve.splines)>=40000:break
   vv,nn=tri[bisect.bisect_left(acc,rng.random()*acc[-1])]
   t=math.sqrt(rng.random());u=rng.random();wt=(1-t,t*(1-u),t*u)
   P=sum((v*w for v,w in zip(vv,wt)),Vector());N=(normal_matrix@sum((n*w for n,w in zip(nn,wt)),Vector())).normalized()
   x,y,z=P
   if z<.16 or (which!='DJ' and source.name.startswith('Yellow plush') and y<-.23 and ((abs(x)<.37 and z>1.69) or inside_panel(x,z))):continue
   v=(N*.53+Vector((rng.uniform(-.18,.18),rng.uniform(-.11,.11),-.92))).normalized()
   L=rng.uniform(low,high)
   sp=curve.splines.new('POLY');sp.points.add(2)
   for j,p in enumerate(sp.points):
    q=[P-N*.003,P+N*.009+v*L*.45,P+N*.014+v*L][j];p.co=(*q,1);p.radius=(1,.79,.19)[j]
  e.to_mesh_clear()
 hair=bpy.data.objects.new('Independent directional yarn pile',curve);c.objects.link(hair);curve.materials.append(mat);hair.hide_set(True)
 return len(curve.splines)
if which=='DJ':
 targets=[v for v in sculpt if v.name.startswith('Lilac lower pile leg')]
 pile_count=textile_pile(targets,violet,2900,.018,.043,316)
else:
 targets=[v for v in sculpt if v.name.startswith(('Yellow plush','Yellow leg','Elongated furry'))]
 pile_count=textile_pile(targets,yellow,3400,.027,.079,401)
s['render_pile_strands']=pile_count
s['reference_status']='Official visible frontal photograph; secondary public photos/footage checked where documented. Rear sections and absolute scale are editable estimates; no calibrated photo pass.'
s['assembly']='Portable standalone exact real-world size not claimed. Y negative is front.'
s['scope']='The venue/stage and raw references are intentionally absent.'
s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=True
s.render.resolution_x=538;s.render.resolution_y=594;s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('Neutral warm studio');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.18,.21,.26,1);s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.38
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
light('Large diffuse key',(-3,-4,5),410,5,(1,.94,.84));light('Soft camera fill',(3,-3,3),170,4,(.81,.90,1));light('Cool separation',(1,4,4),350,4,(.91,.95,1))
flo=mat('Neutral textile backdrop',(.10,.13,.18),.92,0)
bpy.ops.mesh.primitive_plane_add(size=250,location=(0,0,.014));bpy.context.object.name='Optional render floor';bpy.context.object.data.materials.append(flo)
ctr=(0,0,1.46)
cams={n:cam(n,p,ctr) for n,p in [('Front',(0,-8,1.49)),('Oblique',(5,-6.7,2.18)),('Side',(8,0,1.53)),('Rear',(0,8,1.53))]}
s.camera=cams['Front']
bpy.ops.object.select_all(action='DESELECT')
rev='R04'
out=A/(which+'-'+rev+'-Editable.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
for n in ['Front','Oblique','Side','Rear']:
 s.camera=cams[n];s.render.filepath=str(A/(which+'-'+rev+'-'+n+'.png'));bpy.ops.render.render(write_still=True)

