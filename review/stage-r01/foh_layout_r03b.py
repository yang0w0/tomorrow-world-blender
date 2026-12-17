import bpy,bmesh,json,sys,os
from mathutils import Vector
from collections import Counter
args = sys.argv[sys.argv.index('--')+1:]
assert len(args)==1 and os.path.basename(args[0])!=os.path.basename(bpy.data.filepath)
root=bpy.data.objects['中控台 · 整体移动']
scene=bpy.context.scene
assert 'FOH_layout_r03' not in scene
def bounds(o):
    c=[o.matrix_world @ Vector(x) for x in o.bound_box]
    return tuple(f(v[i] for v in c) for i in range(3) for f in (min,max))
def groupbounds(os):
    vals=[bounds(o) for o in os]
    return tuple(f(v[i] for v in vals) for i,f in enumerate([min,max]*3))
def move(o,x,y):
    w=o.matrix_world.copy()
    w.translation+=Vector((x,y,0))
    o.matrix_world=w
prefix=('侧台 · 调音台与监视器','抛物面天线 / 搪瓷.002','抛物面天线 / 樱粉.002','布光.019','布光.020','布光.032')
small=[o for o in root.children if o.name.startswith(prefix)]
large=[o for o in root.children if o.type=='MESH' and o.name.startswith(('底座 · 分缝铝板','发光字','屏体','天线塔','抛物面天线','LED','铭牌','中控台 · 东侧')) and o not in small and '橡胶铺装' not in o.name and o.name.rsplit('.',1)[-1] not in ('003','004','005','006')]
large_bases=[o for o in large if o.name.startswith('底座 · 分缝铝板')]
assert len(small)==16 and len(large_bases)==4
s0=groupbounds([o for o in small if o.type=='MESH']); l0=groupbounds(large)
rail=bpy.data.objects['内场护栏 · 拉丝钢.003']
rail_y=bounds(rail)[2]
primary_shift=rail_y-groupbounds(large_bases)[2]
assert 5.0<primary_shift<5.4
right_shift=-(s0[0]+s0[1])/2
# Position the small console forward of the large console envelope with a reserved service gap.
towards_stage=primary_shift+l0[3]+1.10-s0[2]
for o in root.children:
    if o in small:
        move(o,right_shift,towards_stage)
    elif o.type=='MESH' and not o.name.startswith(('中控周边','看台 · 分区观众')) or o.type=='LIGHT' and (o.name=='布光' or o.name.split('.')[-1].isdigit() and int(o.name.split('.')[-1])<=33):
        move(o,0,primary_shift)
bpy.context.view_layer.update()
s1=groupbounds([o for o in small if o.type=='MESH']);l1=groupbounds(large)
# Preserve the existing main work floor. Add a narrow separate continuation
# under the small desk rather than widening the whole aisle.
mat=bpy.data.objects['底座 · 分缝铝板 / 橡胶铺装']
old_y=bounds(mat)[3]
pad_min_x,pad_max_x=s1[0]-.55,s1[1]+.55
pad_min_y,pad_max_y=old_y-.025,s1[3]+.55
z0,z1=-.055,.098
verts=[(x,y,z) for z in (z0,z1) for y in (pad_min_y,pad_max_y) for x in (pad_min_x,pad_max_x)]
faces=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
mesh=bpy.data.meshes.new('FOH · small plinth service floor')
mesh.from_pydata(verts,[],faces)
mesh.update()
pad=bpy.data.objects.new('FOH · 小台单独铺装',mesh);mat.users_collection[0].objects.link(pad)
for m in mat.data.materials: mesh.materials.append(m)
def intersects(a,b,m=.0):
    return a[0]<b[1]+m and a[1]>b[0]-m and a[2]<b[3]+m and a[3]>b[2]-m
# Remove entire overlapping connected islands (rail spans, cases, crowd pieces)
# from the candidate only; leave all islands outside the local installation.
clear_counts={}
signal=[o for o in root.children if o.type=='MESH' and (o.name.startswith('信号塔群') or o.name.startswith('抛物面天线') and o.name.rsplit('.',1)[-1] in ('003','004','005','006'))]
assert len(signal)==18
footprints=[s1,l1,groupbounds(signal)]
for o in bpy.data.objects:
    if o.type!='MESH' or not o.name.startswith(('内场护栏','工作区 · 航空箱','内场灯海','中控周边 · 灯海')):
        continue
    if not any(intersects(bounds(o),f,.60) for f in footprints): continue
    bm=bmesh.new(); bm.from_mesh(o.data); seen=set();cut=[]; n=0;w=o.matrix_world
    try:
        for seed in bm.verts:
            if seed in seen:continue
            island=[seed];seen.add(seed); todo=[seed]
            while todo:
                v=todo.pop()
                for e in v.link_edges:
                    q=e.other_vert(v)
                    if q not in seen: seen.add(q);island.append(q);todo.append(q)
            pts=[w@v.co for v in island]
            box=(min(p.x for p in pts),max(p.x for p in pts),min(p.y for p in pts),max(p.y for p in pts))
            if any(intersects(box,f,.60) for f in footprints):
                cut.extend(island);n+=1
        if cut:
            bmesh.ops.delete(bm,geom=cut,context='VERTS')
            if o.data.users!=1:o.data=o.data.copy()
            bm.to_mesh(o.data);o.data.update()
            clear_counts[o.name]={'islands':n,'vertices':len(cut)}
    finally:bm.free()
bpy.context.view_layer.update()
assert abs(groupbounds(large_bases)[2]-rail_y)<.001
assert abs(s1[0]+s1[1])<.001 and s1[2]>l1[3]+1.09
# Assess bridge conservatively by polygon bounds, not overall AABBs of batched objects.
bridge=[o for o in bpy.data.objects if o.type=='MESH' and any(c.name.startswith('10  延伸台') for c in o.users_collection)]
assert len(bridge)>=30
hits=[]
for o in bridge:
    if not intersects(bounds(o),s1,.45): continue
    w=o.matrix_world; pts=[w@v.co for v in o.data.vertices]
    for poly in o.data.polygons:
        vs=[pts[i] for i in poly.vertices]
        bb=(min(v.x for v in vs),max(v.x for v in vs),min(v.y for v in vs),max(v.y for v in vs))
        if intersects(bb,s1,.45): hits.append((o.name,poly.index)); break
assert not hits,hits
payload=dict(rear_datum=rail_y,base_rear=groupbounds(large_bases)[2],small_before=s0,small_after=s1,large_before=l0,large_after=l1,gap=s1[2]-l1[3],small_center=(s1[0]+s1[1])/2,bridge_checked=len(bridge),bridge_xy_polygon_box_hits=hits,removed=clear_counts,modified_small=[o.name for o in small],photo_acceptance='open: double-dish and side-platform matching remain unverified',no_mech_or_stadium_edits=True)
scene['FOH_layout_r03']=json.dumps(payload,ensure_ascii=False)
print('FOH_AUDIT:',json.dumps(payload,ensure_ascii=False))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[0]),compress=True)

