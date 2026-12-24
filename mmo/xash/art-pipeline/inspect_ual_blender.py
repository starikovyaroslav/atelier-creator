"""Validate the CC0 animation library using Blender's existing glTF importer.
This is a source asset proof, not in-game or a retarget acceptance test.
blender -b -t 2 --python inspect_ual_blender.py -- /path/to/library.gltf report.json
"""
import bpy, sys, json, hashlib, pathlib
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
src,out=map(pathlib.Path,args)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src.resolve()))
rigs=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
assert len(rigs)==1
rig=rigs[0]
wanted=['Idle_Loop','Walk_Loop','Walk_Formal_Loop','Jog_Fwd_Loop','Crouch_Fwd_Loop','Crouch_Idle_Loop','Idle_Talking_Loop','Interact','Fixing_Kneeling','Sitting_Enter','Sitting_Idle_Loop','Sitting_Exit']
actions={a.name:a for a in bpy.data.actions}
names=['DEF-hips','DEF-upper_arm.L','DEF-forearm.L','DEF-hand.L','DEF-thigh.L','DEF-shin.L','DEF-foot.L','DEF-thigh.R','DEF-shin.R','DEF-foot.R','DEF-head']
assert all(n in rig.pose.bones for n in names)
if not rig.animation_data:rig.animation_data_create()
for tr in rig.animation_data.nla_tracks:tr.mute=True
rows=[]
for key in wanted:
    action=actions.get(key) or next((a for n,a in actions.items() if n.startswith(key)),None)
    assert action, key
    rig.animation_data.action=action
    lo,hi=action.frame_range
    samples=[]
    for i in range(9):
        frame=lo+(hi-lo)*i/8
        bpy.context.scene.frame_set(int(frame),subframe=frame-int(frame))
        bpy.context.view_layer.update()
        points={n:[round(v,5) for v in (rig.matrix_world@rig.pose.bones[n].head)] for n in names}
        samples.append({'frame':round(frame,3),'jointWorld':points})
    maxdelta=max((Vector(samples[i]['jointWorld'][n])-Vector(samples[0]['jointWorld'][n])).length for i in range(1,len(samples)) for n in names)
    assert maxdelta>0.002,(key,maxdelta)
    rows.append({'clip':key,'frameRange':[lo,hi],'sampleCount':len(samples),'maxJointMotion':maxdelta,'samples':samples})
result={'status':'pass','sourceOnly':True,'rigBones':len(rig.data.bones),'actions':rows,'gltfSha256':hashlib.sha256(src.read_bytes()).hexdigest(),'binSha256':hashlib.sha256(src.with_suffix('.bin').read_bytes()).hexdigest(),'blender':bpy.app.version_string}
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2))
print('Imported',len(rig.data.bones),'bones and',len(rows),'noncombat source clips')
