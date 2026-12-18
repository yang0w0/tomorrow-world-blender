"""Reference traced side mark for the smaller FOH console, Stage R01 baseline."""
import bpy, json, sys
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
s=bpy.context.scene
assert 'FOH_side_panel_r02' not in s
assert 'FOH_layout_r03' in s
o=bpy.data.objects['侧台 · 调音台与监视器 / 酒红构件']
p=[o.matrix_world@v.co for v in list(o.data.vertices)[:8]]
x=max(v.x for v in p)
lo,hi=[f(v.y for v in p) for f in (min,max)]
bot,top=[f(v.z for v in p) for f in (min,max)]
assert 4<x<4.3 and 9<hi-lo<10 and 7.5<top-bot<8.0
r=bpy.data.objects['中控台 · 整体移动']
ca=bpy.data.collections.new('R02 · 小台侧面原图剪影');s.collection.children.link(ca)
def attach(obj):
 ca.objects.link(obj)
 bpy.context.view_layer.update()
 obj.parent=r
 obj.matrix_parent_inverse=r.matrix_world.inverted()
def mat(name,rgb,emit):
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
 node=m.node_tree.nodes.get('Principled BSDF');node.inputs['Base Color'].default_value=(*rgb,1)
 node.inputs['Roughness'].default_value=.66
 node.inputs['Emission Color'].default_value=(*rgb,1);node.inputs['Emission Strength'].default_value=emit
 return m
silhouette=mat('R02 · 侧台剪影 / near black',(.012,.008,.013),0)
pink=mat('R02 · 侧台剪影细光边',(.94,.47,.71),2.1)
# Manually traced from 307083, upper contour confirmed in 307087 and 307090.
# The audience/rail obscures the lower-right in the new image; 307087 provides the smooth return.
pts=[(.11,.19),(.17,.205),(.215,.245),(.23,.283),(.253,.294),(.252,.325),(.213,.354),(.219,.388),(.249,.432),(.255,.456),(.227,.468),(.213,.501),(.236,.546),(.26,.563),(.239,.582),(.218,.616),(.225,.653),(.252,.681),(.297,.698),(.307,.747),(.336,.784),(.39,.792),(.447,.786),(.482,.777),(.542,.773),(.589,.788),(.624,.782),(.65,.737),(.676,.693),(.683,.653),(.665,.612),(.626,.566),(.615,.541),(.662,.507),(.712,.456),(.744,.410),(.755,.374),(.724,.335),(.698,.303),(.644,.267),(.613,.231),(.565,.199),(.468,.186),(.321,.180),(.19,.174),(.124,.178)]
uv=[Vector(p) for p in pts];curve=[]
for i,b in enumerate(uv):
 a=uv[i-1];c=uv[(i+1)%len(uv)];d=uv[(i+2)%len(uv)]
 for k in range(4):
  t=k/4
  curve.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
# The original grille and three decorative horizontal tubes lie in front of the
# observed continuous display. Inset only those known legacy components.
for suffix, start, end in [('消光黑',446,1454),('阳极铝',228,340),('阳极铝',816,832),('桃红灯管',0,48)]:
 old=bpy.data.objects['侧台 · 调音台与监视器 / '+suffix]
 inv=old.matrix_world.inverted()
 assert end<=len(old.data.vertices)
 selected=list(old.data.vertices)[start:end]
 assert all(4.18<(old.matrix_world@v.co).x<4.46 and -63.3<(old.matrix_world@v.co).y<-54 and .5<(old.matrix_world@v.co).z<7 for v in selected)
 for v in selected:
  w=old.matrix_world@v.co;w.x-=.38;v.co=inv@w
 old.data.update()
x=4.247
lo,hi=-63.351,-54.041
bot,top=.31,7.45
def world(uv,off):
 u,v=uv;v=.02+(v-.174)*1.26;return Vector((x+off,lo+u*(hi-lo),bot+v*(top-bot)))
# Full, thin independent panel covers the old black panel, not the loose cases.
base=mat('R02 · 侧台偏洋红显示面',(.36,.019,.154),.52)
display=bpy.data.meshes.new('Reference facade face')
display.from_pydata([(x+.006,lo,bot),(x+.006,hi,bot),(x+.006,hi,top),(x+.006,lo,top)],[],[(0,1,2,3)])
display.materials.append(base);display.update()
panel=bpy.data.objects.new('侧台 · 洋红显示面（+X 面）',display);attach(panel)
poly=[world(u,.012) for u in curve]
faces=tessellate_polygon([poly])
index={tuple(v):i for i,v in enumerate(poly)}
mesh=bpy.data.meshes.new('Traced planar silhouette');mesh.from_pydata(poly,[],[tuple(v if isinstance(v,int) else index[tuple(v)] for v in f) for f in faces]);mesh.materials.append(silhouette);mesh.update()
fill=bpy.data.objects.new('侧台 · 实拍剪影（+X 面）',mesh);attach(fill)
cu=bpy.data.curves.new('Traced signal pink edge','CURVE');cu.dimensions='3D';cu.bevel_depth=.026;cu.bevel_resolution=2;cu.resolution_u=1
sp=cu.splines.new('POLY');sp.points.add(len(curve)-1)
for q,v in zip(sp.points,curve):q.co=(*world(v,.027),1)
sp.use_cyclic_u=True;cu.materials.append(pink)
rim=bpy.data.objects.new('侧台 · 粉白细描边（+X 面）',cu);attach(rim)
audit={'wall_width':hi-lo,'wall_height':top-bot,'face_grille_inset':True,'main_wall_width':13.2,'main_wall_height':13.6,'relative_width':(hi-lo)/13.2,'relative_height':(top-bot)/13.6,'primary_photo':'307083.jpg, checked against 307087.jpg, 307090.jpg and overhead 307068.jpg','scope':'facing +X display recessed obsolete grille; dark artwork and luminous fine outline added as individually editable surface objects; no non-observed mirrored copy and no location, cover hardware or venue edits','outline_local_uv':pts,'pending':'exact evidence matching for large tower dishes and signal-tower ensemble; uncertain lower edge remains candidate'}
s['FOH_side_panel_r02']=json.dumps(audit,ensure_ascii=False)
out=Path(sys.argv[sys.argv.index('--')+1]);assert not out.exists()
out.with_suffix('.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
print('FOH_SIDE_R02_OK',len(poly),len(faces))
