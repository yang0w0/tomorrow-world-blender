import bpy, math, random, pathlib, sys
from mathutils import Vector
from math import sin,cos,pi
root=pathlib.Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
R=random.Random(1717)
# Baseline: RabbitTwo-R02 SHA256 fa7f375a97f2ecd5cb835cb11b796d667ee793f8522b17bf104c659e4377dbeb
def group(name):
 c=bpy.data.collections.new(name); S.collection.children.link(c); return c
M=group("01 Rabbit Two | plush shell & limbs")
F=group("02 Rabbit Two | front motifs")
A=group("03 Rabbit Two | design-only secondary details")
G=group("04 Rabbit Two | procedural pile")
V=group("05 Review cameras and lights")
def move(o,c):
 for ol in list(o.users_collection):ol.objects.unlink(o)
 c.objects.link(o); return o
def mat(name,col,rough=.7,cloth=True, sheen=.42):
 m=bpy.data.materials.new(name); m.diffuse_color=(*col,1); m.use_nodes=True
 n=m.node_tree.nodes; b=n.get("Principled BSDF")
 b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough
 if cloth:
  b.inputs["Sheen Weight"].default_value=sheen
  tex=n.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value=205; tex.inputs["Detail"].default_value=2.5
  bump=n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.28; bump.inputs["Distance"].default_value=.014
  m.node_tree.links.new(tex.outputs["Fac"],bump.inputs["Height"]);m.node_tree.links.new(bump.outputs["Normal"],b.inputs["Normal"])
 return m
blue=mat("Cyan-blue plush",(.015,.28,.36))
bluepile=mat("Blue pile fibers",(.022,.34,.41), sheen=.57)
mint=mat("Pale mint embroidered face",(.42,.88,.70))
green=mat("Mint-green plush trim",(.036,.65,.33))
white=mat("Off-white plush patches",(.89,.96,.90))
carbon=mat("Deep navy embroidery",(.012,.033,.044),rough=.61)
pink=mat("Fuchsia plush antenna tips",(.71,.036,.24))
pinkpile=mat("Pink pile fibers",(.84,.067,.32),sheen=.55)
palepink=mat("Pink appliqué details",(.90,.13,.39))
def finalize(o,name,m,collection):
 o.name=name; o.data.materials.append(m);move(o,collection)
 if o.type=="MESH":
  for q in o.data.polygons:q.use_smooth=True
 return o
def blob(name,at,sizes,m,col=M):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,location=at)
 o=bpy.context.object; o.scale=sizes
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return finalize(o,name,m,col)
def box(name,at,dims,r,m,col=M):
 bpy.ops.mesh.primitive_cube_add(size=1,location=at);o=bpy.context.object;o.scale=dims
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 q=o.modifiers.new("Upholstered radius","BEVEL");q.width=r;q.segments=6
 bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=q.name)
 q=o.modifiers.new("Stable flat panel normals","WEIGHTED_NORMAL");q.keep_sharp=True;q.weight=30
 return finalize(o,name,m,col)
def stroke(name,points,r,m,col=F):
 data=bpy.data.curves.new(name,"CURVE"); data.dimensions="3D"; data.bevel_depth=r;data.bevel_resolution=3;data.resolution_u=12;data.use_fill_caps=True
 sp=data.splines.new("POLY");sp.points.add(len(points)-1)
 for p,p0 in zip(sp.points,points):p.co=(*p0,1)
 o=bpy.data.objects.new(name,data);o.data.materials.append(m);col.objects.link(o);return o
def seam(name,xyz,m=blue):
 return stroke(name,xyz,.007,m,A)
def ellcurve(name,path,sc,m,col=M):
 # Round cross-sections taper across a single manifold mesh; each cloth limb is independently editable.
 N=24
 verts=[]; faces=[]
 for j,(x,y,z,a,d) in enumerate(path):
  if j==0:t=Vector(path[1][:3])-Vector(path[0][:3])
  elif j==len(path)-1:t=Vector(path[-1][:3])-Vector(path[-2][:3])
  else:t=Vector(path[j+1][:3])-Vector(path[j-1][:3])
  t.normalize(); forward=Vector((0,1,0)); u=t.cross(forward).normalized(); v=u.cross(t).normalized()
  p=Vector((x,y,z))
  for i in range(N):
   k=2*pi*i/N;verts.append(tuple(p+u*a*cos(k)+v*d*sin(k)))
 for j in range(len(path)-1):
  for i in range(N): faces.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
 faces.append(tuple(range(N-1,-1,-1)));faces.append(tuple((len(path)-1)*N+i for i in range(N)))
 d=bpy.data.meshes.new(name);d.from_pydata(verts,[],[tuple(reversed(f)) for f in faces]);d.update()
 o=bpy.data.objects.new(name,d);col.objects.link(o);o.data.materials.append(m)
 sub=o.modifiers.new("Soft cloth curvature","SUBSURF");sub.levels=2
 for q in d.polygons:q.use_smooth=True
 return o
def applique(name,outline,y,depth,m,col=F):
 # Upright XY drawing treated as an XZ cloth appliqué.
 n=len(outline)
 v=[(a,Y,z) for Y in (y,y+depth) for a,z in outline]
 f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
 f.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update()
 import bmesh
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free();o=bpy.data.objects.new(name,d);col.objects.link(o);d.materials.append(m)
 b=o.modifiers.new("Stitched edge radius","BEVEL");b.width=min(depth*.25,.012);b.segments=3
 for q in d.polygons:q.use_smooth=True
 return o
def heart(name,x,y,z,w,h,col=A):
 outline=[(x+w*(16*sin(a)**3)/32,z+h*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))/34) for a in [i*2*pi/48 for i in range(48)]]
 return applique(name,outline,y,.020,palepink,col)
body=box("Blue rectangular main body", (0,0,1.51),(1.05,.39,1.27),.080,blue)
display=box("Mint lower monitor fabric inset",(0,-.204,1.253),(.700,.058,.368),.026,mint,F)
# Heartbeat line approximated from the visible physical graphic rather than replacing it with a sine wave.
P=[(-.410,0),(-.301,0),(-.232,.072),(-.168,-.116),(-.092,-.045),(-.080,-.069),(-.014,.021),(.044,.107),(.018,-.109),(.103,-.027),(.157,-.070),(.238,.010),(.318,-.015),(.410,-.015)]
stroke("Dark appliquéd ECG trace",[(x*.82,-.239,1.252+z) for x,z in P],.011,carbon)
blob("Pale mint forehead patch",(0,-.211,1.959),(.330,.047,.136),mint,F)
for k in (-1,1):
 blob("Forehead outer mint tabs "+str(k),(.243*k,-.211,1.947),(.100,.045,.108),mint,F)
 blob("Cream orbital fabric "+str(k),(.157*k,-.225,1.704),(.132,.035,.133),white,F)
 blob("Soft cream cheek "+str(k),(.377*k,-.219,1.496),(.084,.034,.077),white,F)
 box("Embroidery horizontal "+str(k),(.157*k,-.263,1.705),(.168,.022,.039),.012,carbon,F)
 if k<0:box("Embroidery vertical crest",(.157*k,-.265,1.705),(.039,.025,.167),.015,carbon,F)
stroke("Narrow mouth line", [(-.227,-.223,1.526),(-.12,-.231,1.530),(0,-.235,1.529),(.115,-.231,1.527),(.221,-.223,1.531)],.012,carbon)
for x in (-.125,.112):
 applique("Ivory cloth fang",[(x-.031,1.525),(x+.030,1.525),(x+.021,1.467),(x+.002,1.446),(x-.019,1.465)],-.230,.033,white)
parts=[(body,16500,bluepile,.022),(bpy.data.objects["Pale mint forehead patch"],1800,mint,.013)]
for k in (-1,1):
 arms=[(.45*k,.026,1.404,.083,.088),(.58*k,.022,1.312,.112,.101),(.665*k,.018,1.205,.097,.091),(.736*k,.003,1.095,.075,.076),(.785*k,-.019,1.019,.080,.076),(.825*k,-.039,.965,.095,.073),(.852*k,-.058,.905,.060,.047),(.856*k,-.059,.878,.023,.022)]
 o=ellcurve("Connected arm / mitten "+str(k),arms,(0,0,0),blue);parts.append((o,4100,bluepile,.019))
 o=blob("Seafoam wrist cuff "+str(k),(.772*k,.006,1.033),(.111,.091,.079),green,F);o.rotation_euler.y=-k*.35;parts.append((o,1800,green,.018))
 for i in range(3):
  o=blob("Rounded cloth digit %s / %s"%(k,i),((.806+i*.041)*k,-.058,.909+abs(1-i)*.017),(.029,.042,.057),blue);o.rotation_euler.y=-k*.33
  parts.append((o,600,bluepile,.011))
 def boot_leg(k):
  # One continuous cloth shell. Horizontal cross-sections avoid a floating cap at the ankle.
  rings=[(0,.275,-.104,.165,.184,3.7),(.012,.275,-.104,.178,.195,3.65),(.044,.274,-.104,.187,.207,3.55),(.084,.273,-.091,.189,.210,3.15),(.129,.271,-.063,.181,.192,2.85),(.177,.268,-.023,.162,.166,2.55),(.234,.267,.001,.146,.141,2.23),(.320,.265,.005,.140,.136,2.15),(.489,.254,.009,.141,.136,2.12),(.680,.251,.009,.161,.146,2.15),(.865,.246,.008,.180,.157,2.25),(.968,.247,.007,.165,.146,2.25)]
  N=64; vv=[];ff=[]
  for z,x,y,a,b,p in rings:
   for i in range(N):
    t=2*pi*i/N; cv,sv=cos(t),sin(t)
    vv.append((k*x+a*math.copysign(abs(cv)**(2/p),cv),y+b*math.copysign(abs(sv)**(2/p),sv),z))
  for j in range(len(rings)-1):
   for i in range(N):
    a=j*N+i;b=j*N+(i+1)%N
    ff.append((a,b,b+N,a+N))
  ff.append(tuple(range(N-1,-1,-1)));ff.append(tuple((len(rings)-1)*N+i for i in range(N)))
  name="Continuous cloth trouser and foot "+str(k)
  d=bpy.data.meshes.new(name);d.from_pydata(vv,[],ff);d.update()
  o=bpy.data.objects.new(name,d);M.objects.link(o);d.materials.append(blue)
  for q in d.polygons:q.use_smooth=len(q.vertices)==4
  return o
 o=boot_leg(k);parts.append((o,8200,bluepile,.015))
 for i in range(3):
  x=(.174+i*.096)*k;z=.077
  blob("Small pale toe mark %s / %s"%(k,i),(x,-.297,z),(.025,.014,.022),white,F)
 if k<0:
  applique("Left leg pink hallmark | PDF photo", [(-.326,.625),(-.268,.690),(-.285,.571),(-.243,.601),(-.306,.462),(-.288,.557),(-.318,.536)],-.138,.016,pink,A)
 else:heart("Right leg heart | design card only",.259,-.142,.566,.152,.166)
 pole_top=Vector((k*.309,-.009,2.453))
 o=ellcurve("Flexible blue plush antenna "+str(k),[(k*.216,.006,2.102,.045,.041),(k*.233,.002,2.200,.047,.041),(k*.268,-.008,2.343,.043,.039),(*pole_top,.039,.034)],(0,0,0),blue);parts.append((o,1500,bluepile,.015))
 # Pixel silhouette interpreted as a single cushion with non-uniform lobes, not long anatomical rabbit ears.
 x,z=pole_top.x,pole_top.z
 o=applique("Pixel puff of antenna "+str(k),[(x+a,z+b) for a,b in [(-.120,-.033),(-.120,.056),(-.079,.056),(-.079,.113),(-.018,.113),(-.018,.077),(.019,.077),(.019,.113),(.075,.113),(.075,.056),(.119,.056),(.119,-.032),(.056,-.032),(.056,-.076),(-.054,-.076),(-.054,-.033)]],-.081,.138,pink,M);parts.append((o,4000,pinkpile,.020))
 box("Side fuchsia inset | design card "+str(k),(k*.528,.01,1.982),(.04,.081,.161),.019,palepink,A)
box("Design-card rear upper seafoam applique",(0,.196,1.974),(.426,.024,.130),.014,mint,A)
rear=heart("Design-card lower rear emblem",0,.202,1.035,.094,.095);rear.hide_render=False
# PDF p45 (printed 144), left photograph: body H~236px, visible legs H~100px.
# Dimensions target body 1.27, visible lower limbs .51. Preserve feet ground.
def mapped(o, p):
 x,y,z=p
 n=o.name
 if n.startswith(("Continuous cloth trouser","Small pale toe","Left leg pink","Right leg heart")):
  return Vector((x,y,z*.61))
 if n.startswith(("Flexible blue plush antenna","Pixel puff of antenna")):
  # Photo shows folded/low-profile pink top cushions; drawn extended pose does not control shape.
  return Vector((x,y,2.145+(z-2.145)*.22-.36))
 if n.startswith(("Connected arm","Seafoam wrist","Rounded cloth digit")):
  # Arm placement ambiguous (partial occlusion); keep geometry, reduced splay for neutral review pose.
  x=math.copysign(.45+(abs(x)-.45)*.65,x) if abs(x)>.45 else x
 return Vector((x,y,z-.36))
bpy.context.view_layer.update()
for o in list(bpy.data.objects):
 if o.type=="MESH":
  m=o.matrix_world.copy(); inv=m.inverted()
  for v in o.data.vertices:v.co=inv@mapped(o,m@v.co)
  o.data.update()
 elif o.type=="CURVE":
  m=o.matrix_world.copy(); inv=m.inverted()
  for sp in o.data.splines:
   for v in sp.points:
    q=inv@mapped(o,m@v.co.to_3d());v.co=(*q,v.co[3])
# Build distributed directional physical strands; merge per material into a few curve objects.

def fibers(name,m,rows):
 c=bpy.data.curves.new(name,"CURVE");c.dimensions="3D";c.resolution_u=1;c.bevel_depth=.00175;c.bevel_resolution=0;c.materials.append(m)
 for a,b,d,base in rows:
  sp=c.splines.new("POLY");sp.points.add(2)
  for p,q,r in zip(sp.points,[a,b,d],[1,.59,.15]):p.co=(*q,1);p.radius=r*base
 o=bpy.data.objects.new(name,c);G.objects.link(o)
 o.hide_set(True)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); out={}
for o,count,m,l in parts:
 ev=o.evaluated_get(dg); mesh=ev.to_mesh()
 mesh.calc_loop_triangles(); Mx=o.matrix_world
 ts=list(mesh.loop_triangles)
 weights=[]; w=0
 for t in ts:w+=t.area;weights.append(w)
 if w<=0:ev.to_mesh_clear();continue
 for t in R.choices(ts,cum_weights=weights,k=count):
  a,b,c=[Mx@mesh.vertices[i].co for i in t.vertices];u=R.random();v=R.random()
  if u+v>1:u=1-u;v=1-v
  P=a+u*(b-a)+v*(c-a)
  N=(b-a).cross(c-a).normalized()
  if P.z<.045:continue
  if o==body and P.y<-.173 and abs(P.x)<.455 and (.665<P.z<1.090 or 1.257<P.z<1.723 or (.115<abs(P.x)<.46 and 1.039<P.z<1.210)):
   continue
  length=l*R.uniform(.58,1.42)
  Q=P+N*length*.68+Vector((R.uniform(-.005,.005),R.uniform(-.003,.003),-length*.36))
  W=Q+N*length*.29+Vector((R.uniform(-.004,.004),R.uniform(-.003,.003),-length*.21))
  out.setdefault(m,[]).append((P,Q,W,R.uniform(.65,1.16)))
 ev.to_mesh_clear()
for m,l in out.items():fibers("Directional pile | "+m.name,m,l)
def look(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
def camera(name,at):
 c=bpy.data.cameras.new(name); c.type="ORTHO"; c.ortho_scale=2.45
 o=bpy.data.objects.new(name,c);o.location=at;V.objects.link(o);look(o,(0,0,.95));return o
for name,at in [("Front",(0,-10,.95)),("Three quarter",(5.3,-9,3.30)),("Side",(10,0,.95)),("Rear",(0,10,.95))]:camera(name,at)
S.camera=bpy.data.objects["Front"]
def light(name,at,power,shape,size,c):
 n=bpy.data.lights.new(name,"AREA");n.energy=power;n.shape=shape;n.size=size;n.color=c
 o=bpy.data.objects.new(name,n);o.location=at;V.objects.link(o);look(o,(0,0,1.4))
light("Neutral key",(-3,-4,6),270,"DISK",5,(1,.96,.91))
light("Cool fill",(3,-2,2.6),100,"DISK",3,(.74,.89,1))
light("Plush fibre rim",(1.4,2.4,4.3),290,"DISK",4,(.90,.97,1))
S.world=bpy.data.worlds.new("Neutral soft environment");S.world.use_nodes=True
S.world.node_tree.nodes["Background"].inputs[0].default_value=(.14,.19,.24,1)
S.world.node_tree.nodes["Background"].inputs[1].default_value=.63
S.render.engine='CYCLES';S.cycles.samples=12;S.cycles.use_denoising=True;S.render.film_transparent=False
S.render.resolution_x=540;S.render.resolution_y=580;S.render.resolution_percentage=100
S.view_settings.view_transform='AgX'
scene_text=bpy.data.texts.new("README | Rabbit Two R02")
scene_text.write("Reference-based editable candidate; NOT photo calibrated. User PDF global page 45, printed page 144, photograph left is primary; design drawings front/back/side supplement hidden geometry only. Collection 03 is independently editable and can be hidden if live footage disagrees. Front is -Y; scene units are relative. Original references are not embedded. Render-only pile curves are hidden in the viewport.")
S["reference_lock"]="Uncalibrated: user PDF p45 photograph for visible shape and cloth, adjacent drawings for inferred hidden geometry. No web photo used."
S["source_reference"]="PRIVATE user PDF p45 (printed 144): photograph and adjacent design drawings; no media embedded."

for o in bpy.context.selected_objects:o.select_set(False)
bpy.context.view_layer.objects.active=body
dest=root/"RabbitTwo-R02.blend"
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
import hashlib,json
hash_=hashlib.sha256(dest.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(dest))
assert all(name in bpy.data.objects for name in ("Blue rectangular main body","Dark appliquéd ECG trace","Front","Side","Rear"))
assert not bpy.data.libraries
assert not bpy.data.images
assert len([o for o in bpy.data.objects if o.name.startswith("Pixel puff")])==2
meshcount=len([o for o in bpy.data.objects if o.type=="MESH"])
assert meshcount>=25
for k in (-1,1):
 o=bpy.data.objects["Continuous cloth trouser and foot "+str(k)]
 assert len([v for v in o.data.vertices if abs((o.matrix_world@v.co).z)<1e-7])==64
assert len([o for o in bpy.data.objects if o.name.startswith("Directional pile")])>=3
j={"revision":"RabbitTwo R02","reopened":True,"file_sha256":hash_,"mesh_objects":meshcount,"editable_cameras":["Front","Three quarter","Side","Rear"],"external_file_dependencies":[],"physical_photo_acceptance":"not passed: PDF photo covers near-front; no calibrated side/rear or independent holdout","design_only_collection":"03 Rabbit Two | design-only secondary details","root_contact":"continuous cloth feet end on z=0 flats"}
(root/"RabbitTwo-R02-QA.json").write_text(json.dumps(j,ensure_ascii=False,indent=2))


