"""Measure actual authored UAL and baked Rocketbox walk angles at each
24fps frame. Offline anatomy comparison, not gameplay acceptance."""
import bpy,sys,pathlib,math,json,statistics
from mathutils import Vector
P,U,O=map(pathlib.Path,sys.argv[sys.argv.index('--')+1:]);bpy.ops.wm.open_mainfile(filepath=str((P/'worker-rig.blend').resolve()))
t=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');t.animation_data.action=bpy.data.actions['RB_Walk_Loop'];ts=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(U.resolve()));s=next(o for o in ts.objects if o.type=='ARMATURE' and o!=t);s.animation_data.action=bpy.data.actions['Walk_Loop_Rig']
def position(o,n):return o.matrix_world@o.pose.bones[n].head
def values(o,names):
 v=[position(o,k) for k in names];return 180-math.degrees((v[0]-v[1]).angle(v[2]-v[1]))
def gather(o,kind):
 result=[];action=o.animation_data.action;lo,hi=map(int,action.frame_range)
 for f in range(lo,hi+1):
  ts.frame_set(f);bpy.context.view_layer.update()
  row={'f':f}
  for side in ['L','R']:
   n=[f'Bip01 {side} {k}' for k in ['Thigh','Calf','Foot']] if kind=='target' else [f'DEF-{k}.{side}' for k in ['thigh','shin','foot']]
   row[side]=values(o,n)
  hip=position(o,'Bip01 Pelvis' if kind=='target' else 'DEF-hips');head=position(o,'Bip01 Head' if kind=='target' else 'DEF-head')
  delta=head-hip;row['torsoIncline']=math.degrees(delta.angle(Vector((0,0,1))))
  result.append(row)
 return result
target=gather(t,'target');source=gather(s,'source')
s.animation_data.action=bpy.data.actions['Walk_Formal_Loop_Rig'];formal=gather(s,'source')
def summary(rows):return {k:{'min':min(a[k] for a in rows),'median':statistics.median(a[k] for a in rows),'max':max(a[k] for a in rows)} for k in ['L','R','torsoIncline']}
j=dict(scope='Offline actual joint angles; 0deg knee is straight, positive flexion; includes actual source animation and target bake',target=summary(target),source=summary(source),targetFrames=target,sourceFrames=source,formalSource=summary(formal),formalSourceFrames=formal)
O.write_text(json.dumps(j,indent=2)+'\n');print(json.dumps({k:j[k] for k in ['target','source','formalSource']},indent=2))
