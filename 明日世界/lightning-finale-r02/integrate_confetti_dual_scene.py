"""
Editable continuous Lightning-finale confetti in Blender (no add-ons or auto-execution needed).

Standalone:
    blender -b --python-exit-code 1 -P lightning_confetti.py -- --out Lightning-Confetti.blend
Stage integration:
    blender -b STAGE.blend --python-exit-code 1 -P lightning_confetti.py -- \
        --out STAGE-with-confetti.blend --start 420 --end 820 \
        --sources sources.json --count 3600
The JSON is a list of {"xyz":[x,y,z],"aim":[vx,vy,vz]}, in scene units and units/s.
Optional per nozzle: "spread":[x,y], "delay":seconds, "colors":["rose","pearl",...].
No stage scene/camera/timeline settings are changed in integration mode.
"""
import argparse, hashlib, json, math, os, random, sys
from pathlib import Path
import bpy
from mathutils import Vector

def parse():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True)
    p.add_argument("--sources")
    p.add_argument("--start", type=int, default=1)
    p.add_argument("--end", type=int)
    p.add_argument("--count", type=int, default=3000)
    p.add_argument("--motion-scale", type=float, default=1.0)
    p.add_argument("--sheet-scale",type=float,default=1.0)
    p.add_argument("--seed", type=int, default=52101)
    p.add_argument("--fps", type=float)
    p.add_argument("--preview", action="store_true", help="Standalone camera/light preview")
    p.add_argument("--qa", help="JSON test output")
    p.add_argument("--preview-frames", help="Render comma-separated frame numbers")
    return p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])

LABEL="Lightning Finale | Rectangles & Hearts"
VARIANTS="Lightning Finale | Paper masters"
ROOT="Lightning Confetti | Emitter points"
PALETTE=[
("rose",(0.95,0.10,0.33,1)), ("gold",(1.0,0.58,0.11,1)),
("violet",(0.44,0.24,0.93,1)), ("pearl",(0.94,0.95,1.0,1)),
("ice",(0.31,0.83,0.95,1)), ("coral",(1.0,0.33,0.20,1)),
]

class Nodes:
    def __init__(self, name):
        self.g=bpy.data.node_groups.new(name,'GeometryNodeTree')
        self.col={}
    def node(self, t, col, label=""):
        n=self.g.nodes.new(t); n.label=label
        y=self.col.get(col,0);self.col[col]=y-245
        n.location=(230*col,y)
        return n
    def w(self, socket, v):
        if isinstance(v,bpy.types.NodeSocket): self.g.links.new(v,socket)
        else: socket.default_value=v
    def math(self, op, a, b=0, col=2, label=""):
        n=self.node("ShaderNodeMath",col,label); n.operation=op
        self.w(n.inputs[0],a); self.w(n.inputs[1],b);return n.outputs[0]
    def vec(self, op, a, b, col=2, label=""):
        n=self.node("ShaderNodeVectorMath",col,label);n.operation=op
        self.w(n.inputs[0],a); self.w(n.inputs["Scale"] if op=="SCALE" else n.inputs[1],b)
        return n.outputs["Vector"]
    def attr(self,name,t):
        n=self.node("GeometryNodeInputNamedAttribute",0,name); n.data_type=t
        n.inputs["Name"].default_value=name
        return n.outputs["Attribute"]

def paper_shapes(shape):
    if shape=="Rectangle":
        # Slight curl along the long axis, with rounded edge lighting from the material.
        vs=[(x,y,0.21*x*x) for x in (-.50,-.33,0,.33,.50) for y in (-.21,.21)]
        fs=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(4)]
        return vs,fs
    # Counterclockwise analytic heart; triangulated as a fan around a guaranteed interior point.
    # Heart dimensions and the long edge of rectangle both span approximately 1 unit.
    ring=[]
    for i in range(40):
        t=-i*2*math.pi/40
        ring.append((.5*math.sin(t)**3, (13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)+2.5)/31,
                     .10*math.sin(t)**2))
    vs=[(0,.02,0)]+ring
    fs=[(0,i+1,1+(i+1)%40) for i in range(40)]
    return vs,fs

def mats():
    out=[]
    for key,rgba in PALETTE:
        m=bpy.data.materials.new("Finale Paper | "+key); m.diffuse_color=rgba; m.use_nodes=True
        bs=m.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value=rgba
        bs.inputs["Roughness"].default_value=.45
        bs.inputs["Metallic"].default_value=.06
        bs.inputs["Emission Color"].default_value=rgba
        bs.inputs["Emission Strength"].default_value=.12
        out.append(m)
    return out

def surface(e, material, label, coords, faces, n):
    me=bpy.data.meshes.new(label);me.from_pydata(coords,[],faces);me.update()
    me.materials.append(material)
    o=bpy.data.objects.new(label,me)
    e.objects.link(o)
    o.location.x=50000+n*5
    # Masters are outside any stage or preview camera. Collection Info resets child transforms.
    return o

def attr_store(me,name,typ,values):
    a=me.attributes.new(name,typ,'POINT')
    if typ=='FLOAT_VECTOR':
        a.data.foreach_set("vector",[v for vs in values for v in vs])
    else: a.data.foreach_set("value",values)

def nozzle_defaults(scale):
    xyz=[(-10,-2,.22),(-5,-1,.22),(5,-1,.22),(10,-2,.22),(-8,3,.25),(8,3,.25)]
    vel=[(5,1,13),(2,2,15),(-2,2,15),(-5,1,13),(4,-2,13),(-4,-2,13)]
    return [dict(xyz=[v*scale for v in a],aim=[v*scale for v in b]) for a,b in zip(xyz,vel)]

def build(sc,a,nzs,fps):
    for label in [LABEL,VARIANTS]:
        c=bpy.data.collections.get(label)
        if c: raise RuntimeError(f"Collection '{label}' already exists. Run against a clean baseline.")
    c=bpy.data.collections.new(LABEL);sc.collection.children.link(c)
    e=bpy.data.collections.new(VARIANTS);c.children.link(e)
    masters=[]
    materials=mats()
    for i,typ in enumerate(("Rectangle","Heart")):
        coords,faces=paper_shapes(typ)
        for j,m in enumerate(materials):
            masters.append(surface(e,m,f"{i:02}-{j:02} {typ} | {PALETTE[j][0]}",coords,faces,len(masters)))
    me=bpy.data.meshes.new("Seeded point domains, flight parameters")
    obj=bpy.data.objects.new(ROOT,me);c.objects.link(obj)
    obj["design"]="Seeded repeated cascades with gravity/tumble and late replenishment"
    obj["start_frame"]=a.start;obj["end_frame"]=a.end;obj["nominal_fps"]=fps
    obj["nozzles"]=json.dumps(nzs)
    rng=random.Random(a.seed)
    pos=[];v=[];phase=[];life=[];period=[];spin=[];base=[];variant=[];size=[]
    norm=a.motion_scale
    for i in range(a.count):
        j=i%len(nzs);nn=nzs[j]
        p=nn["xyz"];aim=nn["aim"]
        spx,spy=nn.get("spread",(3.0*norm,3.4*norm))
        cids=[k for k,(name,_) in enumerate(PALETTE) if name in nn.get("colors",[t[0] for t in PALETTE])]
        if not cids: raise ValueError("Unknown colors in nozzle")
        v0=Vector((aim[0]+rng.uniform(-spx,spx), aim[1]+rng.uniform(-spy,spy),
                   aim[2]*rng.uniform(.72,1.17)))
        life0=min(8.0,max(0.0,2*v0.z/(norm*4.2)-rng.uniform(.11,.26)))
        life.append(life0)
        phase.append(nn.get("delay",j*.13)+rng.uniform(.015,1.60)+rng.uniform(0,3.8)*(rng.random()<.24))
        period.append(life0+rng.uniform(.22,2.15))
        pos.append((p[0]+rng.uniform(-.14,.14)*norm,p[1]+rng.uniform(-.14,.14)*norm,p[2]))
        v.append(v0)
        spin.append([rng.uniform(-5,5) for _ in range(3)])
        base.append([rng.uniform(0,math.tau) for _ in range(3)])
        idx=rng.choice(cids)+6*(rng.random()<.235)
        variant.append(idx)
        size.append(a.sheet_scale*norm*rng.uniform(.125,.300)*(1.0 if idx<6 else .91))
    me.from_pydata(pos,[],[]);me.update()
    for nm,tp,vals in [
      ("cf_velocity","FLOAT_VECTOR",v),("cf_delay","FLOAT",phase),("cf_life","FLOAT",life),
      ("cf_cycle","FLOAT",period),("cf_spin","FLOAT_VECTOR",spin),("cf_euler","FLOAT_VECTOR",base),
      ("cf_variant","INT",variant),("cf_size","FLOAT",size)
    ]: attr_store(me,nm,tp,vals)
    n=Nodes("Lightning Confetti | time, flight and light paper")
    n.g.interface.new_socket(name="Geometry",in_out="INPUT",socket_type="NodeSocketGeometry")
    n.g.interface.new_socket(name="Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry")
    gi=n.node("NodeGroupInput",0,"Editable launch points")
    go=n.node("NodeGroupOutput",10)
    st=n.node("GeometryNodeInputSceneTime",1,"Timeline only — no simulation caches")
    elapsed=n.math("SUBTRACT",st.outputs["Frame"],a.start,2,"Frames since cue")
    sec=n.math("DIVIDE",elapsed,fps,3)
    local=n.math("SUBTRACT",sec,n.attr("cf_delay","FLOAT"),4,"Delay")
    age=n.math("FLOORED_MODULO",local,n.attr("cf_cycle","FLOAT"),5,"Repeat independent staggered cascades")
    # Slightly ease horizontal launch drift while keeping physically interpretable vertical motion.
    vel=n.attr("cf_velocity","FLOAT_VECTOR")
    travel=n.vec("SCALE",vel,age,6,"Linear velocity")
    age_sq=n.math("MULTIPLY",age,age,6)
    accel=n.math("MULTIPLY",age_sq,-2.10*norm,7,"Gravity /2")
    vz=n.node("ShaderNodeCombineXYZ",8,"Gravity and crosswind")
    n.w(vz.inputs["Z"],accel)
    n.w(vz.inputs["X"],n.math("MULTIPLY",n.math("SINE",n.math("MULTIPLY",age,1.4,6),0,7),.88*norm,7))
    n.w(vz.inputs["Y"],n.math("MULTIPLY",n.math("SINE",n.math("MULTIPLY",age,1.75,6),0,7),.61*norm,7))
    shift=n.vec("ADD",travel,vz.outputs[0],8)
    setpos=n.node("GeometryNodeSetPosition",8);n.w(setpos.inputs["Geometry"],gi.outputs["Geometry"]);n.w(setpos.inputs["Offset"],shift)
    # Remove before launch, after landing, and outside the show cue.
    inside=n.math("LESS_THAN",st.outputs["Frame"],a.end+1,5)
    after=n.math("GREATER_THAN",local,-.001,5)
    within=n.math("LESS_THAN",age,n.attr("cf_life","FLOAT"),6)
    on=n.math("MULTIPLY",n.math("MULTIPLY",inside,after,7),within,8)
    trim=n.node("GeometryNodeDeleteGeometry",8,"No baked/piled paper beyond shot cue")
    trim.domain='POINT'
    n.w(trim.inputs["Geometry"],setpos.outputs["Geometry"])
    n.w(trim.inputs["Selection"],n.math("LESS_THAN",on,.5,8))
    seeds=n.node("GeometryNodeCollectionInfo",6,"12 variants — two forms x six colors")
    seeds.inputs["Collection"].default_value=e
    seeds.inputs["Separate Children"].default_value=True
    seeds.inputs["Reset Children"].default_value=True
    tumble=n.vec("ADD",n.attr("cf_euler","FLOAT_VECTOR"),n.vec("SCALE",n.attr("cf_spin","FLOAT_VECTOR"),age,6),7)
    rot=n.node("FunctionNodeEulerToRotation",8,"Varying paper tumble")
    n.w(rot.inputs["Euler"],tumble)
    inst=n.node("GeometryNodeInstanceOnPoints",9,"Native instances; lightweight viewport")
    n.w(inst.inputs["Points"],trim.outputs["Geometry"])
    n.w(inst.inputs["Instance"],seeds.outputs["Instances"])
    inst.inputs["Pick Instance"].default_value=True
    n.w(inst.inputs["Instance Index"],n.attr("cf_variant","INT"))
    n.w(inst.inputs["Scale"],n.attr("cf_size","FLOAT"))
    n.w(inst.inputs["Rotation"],rot.outputs["Rotation"])
    n.w(go.inputs["Geometry"],inst.outputs["Instances"])
    mod=obj.modifiers.new("Lightning flight and paper","NODES");mod.node_group=n.g
    return obj,c

def point_object(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()

def preview_setup(sc,a):
    # Only for standalone deliverables. Never alters a stage's camera or light rig.
    s=a.motion_scale
    camd=bpy.data.cameras.new("Show preview camera"); cam=bpy.data.objects.new(camd.name,camd)
    sc.collection.objects.link(cam);sc.camera=cam
    cam.location=(25*s,-52*s,19*s);point_object(cam,(0,1*s,8*s))
    camd.lens=47;camd.type='ORTHO';camd.ortho_scale=47*s
    for name,kind,loc,pow_,color,size in [
       ("Soft front","AREA",(2,-24,28),12000,(.90,.90,1),16),
       ("Warm edge","AREA",(-16,13,17),18000,(1,.46,.27),13),
       ("Cool edge","AREA",(20,13,14),16000,(.17,.48,1),13)
    ]:
        ld=bpy.data.lights.new(name,kind);ld.energy=pow_*s*s;ld.color=color;ld.size=size*s
        lt=bpy.data.objects.new(name,ld);sc.collection.objects.link(lt);lt.location=tuple(v*s for v in loc);point_object(lt,(0,0,8*s))
    if sc.world is None:sc.world=bpy.data.worlds.new("Stand-in nighttime environment")
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get("Background").inputs[0].default_value=(.028,.035,.09,1)
    sc.world.node_tree.nodes.get("Background").inputs[1].default_value=.40
    sc.render.engine="CYCLES";sc.cycles.samples=12;sc.cycles.use_denoising=True
    sc.render.resolution_percentage=100;sc.render.resolution_x=1152;sc.render.resolution_y=648

def evaluate(sc,obj,frames):
    # QA: an ephemeral Realize Instances makes native instanced geometry measurable without storing bloated output.
    g=obj.modifiers[0].node_group
    out=next(n for n in g.nodes if n.bl_idname=="NodeGroupOutput")
    sock=out.inputs["Geometry"].links[0].from_socket
    realized=g.nodes.new("GeometryNodeRealizeInstances")
    g.links.new(sock,realized.inputs["Geometry"]);g.links.new(realized.outputs["Geometry"],out.inputs["Geometry"])
    per=[]
    try:
        for frame in frames:
            sc.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get()
            evaluated=obj.evaluated_get(dg);m=evaluated.to_mesh()
            vc=len(m.vertices) if m else 0
            bz=[v.co.z for v in m.vertices] if m else []
            material_names=sorted({m.materials[p.material_index].name for p in m.polygons if p.material_index<len(m.materials) and m.materials[p.material_index]}) if m else []
            # Representative vertex geometries distinguish many identical bbox/frozen-frame outputs.
            q=sorted((round(v.co.x,4),round(v.co.y,4),round(v.co.z,4)) for v in m.vertices[:300]) if m else []
            per.append({"frame":frame,"vertices":vc,"min_z":round(min(bz),3) if bz else None,"max_z":round(max(bz),3) if bz else None,
                        "materials":material_names,"geometry_hash":hashlib.sha256(repr(q).encode()).hexdigest()})
            evaluated.to_mesh_clear()
    finally:
        g.links.new(sock,out.inputs["Geometry"]);g.nodes.remove(realized)
    return per

def main():
    a=parse()
    if a.preview:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    fps=a.fps or sc.render.fps/sc.render.fps_base
    a.end=a.end if a.end is not None else (a.start+int(fps*16)-1 if a.preview else sc.frame_end)
    if not(a.end > a.start and a.count>35 and a.motion_scale>0 and a.sheet_scale>0):raise ValueError("Bad timeline or scale")
    nzs=json.loads(Path(a.sources).read_text()) if a.sources else nozzle_defaults(a.motion_scale)
    if not(nzs and all(len(v["xyz"])==len(v["aim"])==3 and v["aim"][2]>0 for v in nzs)):raise ValueError("No valid nozzles")
    current=sc.frame_current
    obj,c=build(sc,a,nzs,fps)
    if not a.preview:
        for other in bpy.data.scenes:
            if other!=sc and c.name not in other.collection.children:
                other.collection.children.link(c)
        assert all(obj.name in other.objects for other in bpy.data.scenes), 'effect must be visible to both render scenes'
    if a.preview:
        preview_setup(sc,a);sc.frame_start=a.start;sc.frame_end=a.end;current=a.start+round(fps*4)
    if a.qa:
        tests=[a.start-1,a.start+min(round(fps*2),a.end-a.start),
               a.start+min(round(fps*6),a.end-a.start),a.start+min(round(fps*11),a.end-a.start),a.end,a.end+1]
        per=evaluate(sc,obj,tests)
        assert per[0]['vertices']==per[-1]['vertices']==0,per
        assert all(p['vertices']>0 for p in per[1:-1]),per
        assert len({x["geometry_hash"] for x in per[1:-1]})>1,per
        assert len(per[2]["materials"])>=3,per
        assert all(x["min_z"]>=min(y["xyz"][2] for y in nzs)-.20*a.sheet_scale*a.motion_scale for x in per[1:-1]),per
        Path(a.qa).write_text(json.dumps(dict(effect=LABEL,points=a.count,seed=a.seed,fps=fps,source_count=len(nzs),
                                  both_scenes_linked=all(obj.name in scene.objects for scene in bpy.data.scenes), stage_reference_validation=False, variant_counts={str(i):sum(v.value==i for v in obj.data.attributes["cf_variant"].data) for i in range(12)},frames=per),indent=2))
    sc.frame_set(current)
    bpy.context.preferences.filepaths.save_version=0
    target=Path(a.out).resolve()
    assert not target.exists(), 'Do not overwrite earlier output'
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    if a.preview_frames:
        for f in map(int,a.preview_frames.split(',')):
            sc.frame_set(f);sc.render.filepath=str(Path(a.out).resolve().parent/f"Lightning-Confetti-F{f:04}.png")
            bpy.ops.render.render(write_still=True)
main()

