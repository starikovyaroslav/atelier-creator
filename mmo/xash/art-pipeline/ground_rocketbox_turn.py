"""Rebase the actual weighted mesh's captured CMU 69_17 turn to the floor.
BVH Hips bind is zero but recorded world hip height is not; older generic
retarget duplicated ~1 m. Keep every joint rotation and captured heading.
"""
import bpy,sys,pathlib,json,math,statistics,hashlib,struct
from mathutils import Matrix,Vector
P=pathlib.Path(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath=str((P/'worker-rig-turn.blend').resolve()))
s=bpy.context.scene
t=next(o for o in s.objects if o.type=='ARMATURE')
m=next(o for o in s.objects if o.type=='MESH')
original=t.animation_data.action;assert original.name=='RB_CMU_Turn_90'
act=original.copy();act.name='RB_CMU_Turn_90_Grounded';t.animation_data.action=act
lo,hi=map(int,act.frame_range);assert (lo,hi)==(15,57)
root=t.pose.bones['Bip01 Pelvis']
def sole():
 e=m.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return min((e.matrix_world@v.co).z for v in e.data.vertices)
def joints():
 return {b.name:b.matrix.to_quaternion().copy() for b in t.pose.bones}
before=[];positions=[];poses=[];rot=[]
for f in range(lo,hi+1):
 s.frame_set(f);bpy.context.view_layer.update()
 before.append(sole());positions.append((t.matrix_world@root.head).copy());poses.append(root.matrix.copy());rot.append(joints())
shift=statistics.median(before)
assert .7<shift<1.3,shift
center=sum(positions,Vector())/len(positions)
comp=Matrix.Translation(Vector((-center.x,-center.y,-shift)))
for f,pose in zip(range(lo,hi+1),poses):
 s.frame_set(f);root.matrix=t.matrix_world.inverted()@comp@t.matrix_world@pose;root.keyframe_insert('location',frame=f)
after=[];deviation=[];afterPositions=[]
for i,f in enumerate(range(lo,hi+1)):
 s.frame_set(f);bpy.context.view_layer.update()
 after.append(sole());afterPositions.append(list(t.matrix_world@root.head))
 for n,q in joints().items():
  a=math.degrees(q.rotation_difference(rot[i][n]).angle);deviation.append(min(a,360-a))
assert max(abs(x) for x in after)<.035 and max(deviation)<.1,(after,max(deviation))
bpy.ops.object.select_all(action='DESELECT');t.select_set(True);m.select_set(True);bpy.context.view_layer.objects.active=t
s.frame_start=lo;s.frame_end=hi;s.frame_set(lo)
p=P/'clean'/'anim-CMU_Turn_90_Grounded.glb'
bpy.ops.export_scene.gltf(filepath=str(p.resolve()),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,export_skins=True,export_image_format='AUTO')
b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n])
assert len(j['animations'])==1
duration=max(j['accessors'][z['input']]['max'][0] for z in j['animations'][0]['samplers'])-min(j['accessors'][z['input']]['min'][0] for z in j['animations'][0]['samplers'])
assert abs(duration-(hi-lo)/24)<.04
r=json.loads((P/'clean-report.json').read_text())
for item in r['clips']:
 if item['source']=='CMU_Turn_90':
  item.update(file=p.name,duration=duration,sha256=hashlib.sha256(b).hexdigest())
(P/'clean-report.json').write_text(json.dumps(r,indent=2))
r=json.loads((P/'turn-proof.json').read_text());heading=r['heading'];assert 65<heading[-1]<125
result={'status':'pass','scope':'Real recorded turn, only root translation recalibrated from actual weighted mesh soles','duration':duration,'frames':[lo,hi],'heading':heading,'originalSoleRangeM':[min(before),max(before)],'groundedSoleRangeM':[min(after),max(after)],'rootShiftM':list(comp.translation),'maxJointRotationDifferenceDeg':max(deviation),'rootPositionsM':afterPositions}
(P/'turn-ground-proof.json').write_text(json.dumps(result,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str((P/'worker-rig-turn-grounded.blend').resolve()))
print(json.dumps({k:v for k,v in result.items() if k not in ('heading','rootPositionsM')},indent=2))
