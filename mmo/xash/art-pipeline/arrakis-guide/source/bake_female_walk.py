"""Direct pinned MIT Rocketbox female quarter-turn, role-specific native retarget.
Use source authored pose rotations and root positions, compensate actual measured heading
because Xash owns actor yaw. Exact target rest offsets, no scaled bones or synthetic gait.
"""
import bpy,sys,json,math,hashlib,struct,statistics
from pathlib import Path
from mathutils import Matrix,Vector,Quaternion
P=Path(sys.argv[-2]).resolve();FBX=Path(sys.argv[-1]).resolve();assert hashlib.sha256(FBX.read_bytes()).hexdigest()=='e210c9e34949a4eacad0a85021d4d1a59aab177ca1737e6038309896147ebae2'
bpy.ops.wm.open_mainfile(filepath=str(P/'worker-rig.blend'));t=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');m=next(o for o in bpy.context.scene.objects if o.type=='MESH');t.animation_data_clear();bpy.ops.object.select_all(action='DESELECT');bpy.ops.import_scene.fbx(filepath=str(FBX),automatic_bone_orientation=True);s=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE' and o!=t);a=s.animation_data.action;assert list(a.frame_range)==[1.,38.]
scene=bpy.context.scene;scene.render.fps=24;scene.render.fps_base=1;N=31;names=[b.name for b in t.data.bones];assert len(names)==80 and all(n in s.data.bones for n in names)
Qsw=s.matrix_world.to_quaternion();Qtw=t.matrix_world.to_quaternion();SR={n:Qsw@s.data.bones[n].matrix_local.to_quaternion() for n in names};TR={n:Qtw@t.data.bones[n].matrix_local.to_quaternion() for n in names};pel='Bip01 Pelvis';l='Bip01 L Thigh';r='Bip01 R Thigh';base=t.data.bones[pel].head_local.copy();
def source_frame(fr):
 k=int(math.floor(fr));scene.frame_set(k,subframe=fr-k);bpy.context.view_layer.update();v=s.matrix_world.to_3x3()@(s.pose.bones[l].head-s.pose.bones[r].head);return math.atan2(v.y,v.x),s.matrix_world@s.pose.bones[pel].head,{n:s.matrix_world.to_quaternion()@s.pose.bones[n].matrix.to_quaternion() for n in names},{n:s.matrix_world@s.pose.bones[n].head for n in names}
poses=[source_frame(1+k*37/(N-1)) for k in range(N)];heading0=poses[0][0];heads=[math.atan2(math.sin(v[0]-heading0),math.cos(v[0]-heading0)) for v in poses];assert abs(heads[-1])<.001
r0=poses[0][1];travel=poses[-1][1]-r0;travel.z=0;assert 1.5<travel.length<1.7;ratio=(t.data.bones['Bip01 L Calf'].length+t.data.bones['Bip01 L Foot'].length)/(s.data.bones['Bip01 L Calf'].length+s.data.bones['Bip01 L Foot'].length)/s.scale.x
assert .8<ratio<1.2,ratio
# Bake role rotations in exact own rest hierarchy; target armature already normalized.
soles=[];snap=[]
aim={ 'Bip01 Spine':'Bip01 Spine1','Bip01 Spine1':'Bip01 Spine2','Bip01 Spine2':'Bip01 Neck','Bip01 Neck':'Bip01 Head' }
for side in ['L','R']:
 for one,two in [('Clavicle','UpperArm'),('UpperArm','Forearm'),('Forearm','Hand'),('Hand','Finger2'),('Thigh','Calf'),('Calf','Foot'),('Foot','Toe0')]:aim['Bip01 '+side+' '+one]='Bip01 '+side+' '+two
assert all(a in names and b in names for a,b in aim.items())
for k,(h,pos,sourcePose,sourceHeads) in enumerate(poses):
 scene.frame_set(k);bpy.context.view_layer.update();comp=Quaternion((0,0,1),0);desired={n:comp@sourcePose[n]@SR[n].inverted()@TR[n] for n in names}
 # Motion-only FBX rest frame is the first animated posture, not neutral Biped bind.
 # Aim target major segments at exact world source joint vectors to preserve absolute posture.
 for n,child in aim.items():
  tv=t.matrix_world.to_3x3()@(t.data.bones[child].head_local-t.data.bones[n].head_local);pred=(desired[n]@TR[n].inverted())@tv
  sv=comp@(sourceHeads[child]-sourceHeads[n]);assert pred.length>1e-5 and sv.length>1e-5
  desired[n]=pred.normalized().rotation_difference(sv.normalized())@desired[n]
 for pb in t.pose.bones:
  n=pb.name;pb.rotation_mode='QUATERNION';pb.scale=(1,1,1);pb.location=(0,0,0)
  parent=pb.parent
  if parent:
   rest=TR[parent.name].inverted()@TR[n];basis=rest.inverted()@desired[parent.name].inverted()@desired[n]
  else:basis=TR[n].inverted()@desired[n]
  pb.rotation_quaternion=basis.normalized();pb.keyframe_insert('rotation_quaternion',frame=k)
 root=t.pose.bones[pel];local=(t.matrix_world.to_3x3().inverted()@(comp@((pos-r0-travel*(k/(N-1)))*ratio)));root.location=t.data.bones[pel].matrix_local.to_3x3().inverted()@local;root.keyframe_insert('location',frame=k)
 bpy.context.view_layer.update();e=m.evaluated_get(bpy.context.evaluated_depsgraph_get());sole=min((e.matrix_world@v.co).z for v in e.data.vertices);soles.append(sole);snap.append(root.location.copy())
shift=statistics.median(soles);local=t.data.bones[pel].matrix_local.to_3x3().inverted()@(t.matrix_world.to_3x3().inverted()@Vector((0,0,-shift)))
for k,pos in enumerate(snap):scene.frame_set(k);root.location=pos+local;root.keyframe_insert('location',frame=k)
act=t.animation_data.action;act.name='Guide_Rocketbox_Female_Walk_Neutral';scene.frame_start=0;scene.frame_end=N-1
for o in list(bpy.context.scene.objects):
 if o not in (t,m):bpy.data.objects.remove(o,do_unlink=True)
scene.frame_set(0);bpy.ops.object.select_all(action='DESELECT');t.select_set(True);m.select_set(True);bpy.context.view_layer.objects.active=t
out=P/'clean'/'anim-guide-Rocketbox_Female_Walk_Neutral.glb';bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,export_skins=True)
raw=out.read_bytes();j=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]]);assert len(j['animations'])==1
report=dict(source='Rocketbox_Female_Walk_Neutral',sourceFBX=str(FBX.name),sourceFBXSHA256=hashlib.sha256(FBX.read_bytes()).hexdigest(),sourceGitBlob='94d6f50765e0865eee6dd439b1ab0ca3511c784e',inputFrames=[1,38],inputFps=30,frames=[0,N-1],fps=24,duration=(N-1)/24,file=out.name,sha256=hashlib.sha256(raw).hexdigest(),anatomicalLengthRatio=ratio,measuredSoleMedianShiftM=shift,soleRangeM=[min(soles)-shift,max(soles)-shift],nativeStrideM=travel.length*ratio,sourceTravelM=list(travel),runtimeHeadingDeg=[math.degrees(v) for v in heads]);(P/'female-walk-proof.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
