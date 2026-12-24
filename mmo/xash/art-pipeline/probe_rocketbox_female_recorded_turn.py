"""Probe actual Rocketbox female quarter-turn on matching licensed rig.
The source FBX rest pose is idle, so world orientations (not zero deltas)
are mapped using named anatomical joints. Native yaw owns heading.
"""
import bpy,pathlib,sys,json,math,hashlib,statistics
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
P,F=map(pathlib.Path,sys.argv[-2:]);assert hashlib.sha256(F.read_bytes()).hexdigest()=='240d68bd4ef3ab65a7307256fb733b16bd66b8e2c0e6a437d412cd157e1096c9';bpy.ops.wm.open_mainfile(filepath=str((P/'worker-rig-cmu-planted.blend').resolve()))
s=bpy.context.scene;t=next(o for o in s.objects if o.type=='ARMATURE');m=next(o for o in s.objects if o.type=='MESH');
for ob in list(s.objects):
 if ob not in (t,m):bpy.data.objects.remove(ob,do_unlink=True)
# Apply exact accepted 15 mm geometry offsets only for measurement.
for i,d in json.loads((P/'uniform-clearance-offsets.json').read_text()).items():m.data.vertices[int(i)].co += m.matrix_world.inverted().to_3x3()@Vector(d)
m.data.update();m.data.calc_loop_triangles();uv=m.data.uv_layers.active.data;wv=[m.matrix_world@v.co for v in m.data.vertices];A=[];L=[]
for tri in m.data.loop_triangles:
 if m.data.materials[tri.material_index].name!='f152_body':continue
 coords=[uv[l].uv for l in tri.loops];v=list(tri.vertices)
 if max(wv[i].z for i in v)>.955:continue
 if all(.30<q.x<.70 and q.y>.15 for q in coords):A.append(v)
 if all(q.y<.40 and q.x<.33 for q in coords) or all(q.y<.40 and q.x>.67 for q in coords):L.append(v)
assert len(A)>100 and len(L)>400
# Import FBX at its own 30 Hz; sample original exact frame range.
bpy.ops.import_scene.fbx(filepath=str(F.resolve()),automatic_bone_orientation=True)
a=next(o for o in s.objects if o.type=='ARMATURE' and o!=t);action=a.animation_data.action
lo,hi=map(int,action.frame_range);assert (lo,hi)==(1,71)
root='Bip01 Pelvis';names=[root]+['Bip01 '+n for n in ('Spine','Spine1','Spine2','Neck','Head')]
for side in ('L','R'):
 names += [f'Bip01 {side} {n}' for n in ('Clavicle','UpperArm','Forearm','Hand','Thigh','Calf','Foot','Toe0')]
 for k in range(5):
  for i in range(3):names.append(f'Bip01 {side} Finger{k}'+('' if i==0 else str(i)))
assert all(n in t.pose.bones and n in a.pose.bones for n in names)
# Preserve neutral facial channels and all target dimensions. Use original
# source global rotations, with heading removed from the actor pose.
idle=bpy.data.actions['RB_Idle_Loop'];t.animation_data.action=idle;s.frame_set(0);bpy.context.view_layer.update();idle_basis={b.name:b.matrix_basis.copy() for b in t.pose.bones};root_ref=t.matrix_world@t.pose.bones[root].head
# Source FBX idle and target bind use different bone axes for head/hands.
# Calibrate these orientations to the target proven neutral pose while
# preserving the actual captured world delta; body/legs remain direct.
calibrated={n for n in names if n=='Bip01 Head' or ' Hand' in n or ' Finger' in n}
target_neutral={n:(t.matrix_world@t.pose.bones[n].matrix).to_quaternion() for n in calibrated};source_neutral=None
act=bpy.data.actions.new('RB_Rocketbox_Female_Turn_90');act.use_fake_user=True
rows=[];heading0=None;inverse=t.matrix_world.to_quaternion().inverted();s.render.fps=30;s.render.fps_base=1
for f in range(lo,hi+1):
 # Evaluate source independently, then target without re-evaluating the
 # source animation. Target channels inserted at a new clip frame.
 t.animation_data.action=None;s.frame_set(f);bpy.context.view_layer.update()
 l=a.pose.bones['Bip01 L Thigh'];r=a.pose.bones['Bip01 R Thigh'];lr=a.matrix_world.to_3x3()@(l.head-r.head);heading=math.atan2(lr.y,lr.x)
 if heading0 is None:heading0=heading;srcz=(a.matrix_world@a.pose.bones[root].head).z
 theta=math.atan2(math.sin(heading-heading0),math.cos(heading-heading0));qy=Quaternion((0,0,1),-theta)
 source_world={n:(a.matrix_world@a.pose.bones[n].matrix).to_quaternion() for n in names}
 if source_neutral is None:source_neutral={n:source_world[n].copy() for n in calibrated}
 rotations={n:(inverse@qy@(source_world[n]@source_neutral[n].inverted()@target_neutral[n] if n in calibrated else source_world[n])).normalized() for n in names}
 for b in t.pose.bones:b.matrix_basis=idle_basis[b.name]
 bpy.context.view_layer.update()
 for n in names:
  b=t.pose.bones[n];q=rotations[n];head=b.head.copy()
  if n==root:head=t.matrix_world.inverted()@Vector((root_ref.x,root_ref.y,root_ref.z+(a.matrix_world@a.pose.bones[root].head).z-srcz))
  b.matrix=Matrix.Translation(head)@q.to_matrix().to_4x4();bpy.context.view_layer.update()
 # Ground exact skinned sole mesh, retaining all source orientations.
 def vertices():
  bpy.context.view_layer.update();e=m.evaluated_get(bpy.context.evaluated_depsgraph_get());return [e.matrix_world@v.co for v in e.data.vertices]
 vs=vertices();sole=min(v.z for v in vs);b=t.pose.bones[root];b.matrix=Matrix.Translation(t.matrix_world.inverted().to_3x3()@Vector((0,0,-sole)))@b.matrix;vs=vertices()
 b1=BVHTree.FromPolygons(vs,A,all_triangles=True,epsilon=1e-5);b2=BVHTree.FromPolygons(vs,L,all_triangles=True,epsilon=1e-5);pairs=[(i,j) for i,j in b1.overlap(b2) if not set(A[i]).intersection(L[j])]
 # Save resolved basis channels, including arms/fingers, without changing
 # source skeleton, target weights or any other actions.
 t.animation_data.action=act
 for b in t.pose.bones:
  b.rotation_mode='QUATERNION';b.keyframe_insert('location',frame=f-lo,group=b.name);b.keyframe_insert('rotation_quaternion',frame=f-lo,group=b.name);b.keyframe_insert('scale',frame=f-lo,group=b.name)
 rows.append({'frame':f-lo,'headingDeg':math.degrees(theta),'intersectionPairs':len(pairs),'soleMinM':min(v.z for v in vs),'pelvisZ':(t.matrix_world@t.pose.bones[root].head).z,'handL':list(t.matrix_world@t.pose.bones['Bip01 L Hand'].head),'footL':list(t.matrix_world@t.pose.bones['Bip01 L Foot'].head)})
print('native turn probe',len(rows),'heading',rows[0]['headingDeg'],rows[-1]['headingDeg'],'max pairs',max(x['intersectionPairs'] for x in rows),'pelvis',min(x['pelvisZ'] for x in rows),max(x['pelvisZ'] for x in rows),flush=True)
(P/'rocketbox-direct-turn-probe.json').write_text(json.dumps({'source':'Microsoft Rocketbox f_turn_left_90.max.fbx','revision':'0943055db6ec570bcef9f2c8b41c9e5467c808f9','license':'MIT','sourceSHA':hashlib.sha256(F.read_bytes()).hexdigest(),'headAndHandsCalibratedToNeutral':True,'sourceFrames':[lo,hi],'fps':30,'duration':(hi-lo)/30,'rows':rows},indent=2));
bpy.ops.wm.save_as_mainfile(filepath=str((P/'worker-rig-rocketbox-native-turn-probe.blend').resolve()))
