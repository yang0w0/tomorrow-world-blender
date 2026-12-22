import bpy,json,math
from pathlib import Path
from mathutils import Vector
P=Path.cwd();root=bpy.data.collections['R03 · 罗曼101 · 22人终场站位（可编辑）'];assert len(root.children)==22
qa=json.load(open(P/'R03-Lineup-QA.json'));positions=qa['placements']
def look(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for label,idxs in [('Left',range(4,9)),('Right',range(13,18))]:
 s=bpy.data.scenes.new('Original IMAG preview '+label);s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=9;s.cycles.use_denoising=True;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=6;s.render.image_settings.file_format='PNG'
 s.world=bpy.data.worlds.new('Dark neutral live-feed background '+label);s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.018,.008,.028,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.6
 for i in idxs:s.collection.children.link(list(root.children)[i])
 ps=[positions[i] for i in idxs];x=sum(p['x'] for p in ps)/len(ps);z=sum(p['z'] for p in ps)/len(ps)+1.2
 def area(name,loc,energy,color,size):
  d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.color=color;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;look(o,(x,-4.5,z))
 area(label+' soft performer key',(x,-13,z+6),3400,(1.,.87,.91),6)
 area(label+' pink rim',(x+3,-1,z+5),2000,(1.,.19,.50),5)
 area(label+' cold fill',(x-4,-10,z+3),1400,(.51,.62,1.),5)
 d=bpy.data.cameras.new(label+' preview camera');d.lens=45;o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=(x,-22,z+1);look(o,(x,-4.5,z+.15));s.camera=o
 bpy.context.window.scene=s;s.frame_set(165);s.render.filepath=str(P/f'R03-IMAG-{label}-Original.png');print('FEED',label,flush=True);bpy.ops.render.render(write_still=True)
