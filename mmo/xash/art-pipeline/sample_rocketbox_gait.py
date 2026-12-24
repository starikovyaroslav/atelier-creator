import bpy,json,sys,statistics
from pathlib import Path
P=Path(sys.argv[-1]); a=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
a.animation_data.action=bpy.data.actions['RB_Walk_Loop']; lo,hi=map(int,a.animation_data.action.frame_range)
s=[]
for f in range(lo,hi+1):
 bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
 s.append({n:list(a.matrix_world@a.pose.bones[n].head) for n in ['Bip01 L Toe0','Bip01 R Toe0','Bip01 L Foot','Bip01 R Foot']})
print('ranges',[(n,[(min(g[n][i] for g in s),max(g[n][i] for g in s)) for i in range(3)]) for n in s[0]])
(P/'gait-samples.json').write_text(json.dumps(s))
