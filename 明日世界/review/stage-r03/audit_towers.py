import bpy,math,json
s=bpy.context.scene
data={}
for i in range(1,9):
 n=f'{i:02}'
 h=bpy.data.objects[f'信号柱 {n} · 旋转头（独立关键帧）']
 beam=bpy.data.objects[f'信号塔 {n} · 摇头投射']
 cover=bpy.data.objects[f'信号塔 {n} · 冠罩与前透镜']
 frames=list(range(s.frame_start,s.frame_end+1,max(1,(s.frame_end-s.frame_start)//16)))
 def sample():
  out=[]
  for f in frames:
   s.frame_set(f)
   d=bpy.context.evaluated_depsgraph_get()
   out.append([h.evaluated_get(d).matrix_world.to_quaternion(),beam.evaluated_get(d).matrix_world.to_quaternion(),beam.evaluated_get(d).data.energy])
  return out
 r=sample()
 deg=[round(math.degrees(max(r[0][j].rotation_difference(row[j]).angle for row in r)),2) for j in (0,1)]
 data[n]={'max_head_beam_delta_deg':deg,'energy_range':[round(min(x[2] for x in r),2),round(max(x[2] for x in r),2)],'cover_parent':cover.parent.name if cover.parent else None,'beam_parent':beam.parent.name if beam.parent else None}
print('TOWERS_QA',json.dumps(data,ensure_ascii=False))
