"""Replace only Rocketbox walk clip with a licensed real human slow walk.
CMU 07_04 source 120Hz; measured 13..48 frame cycle at 24 FPS.
The native actor owns travel; captured hip sway and natural foot displacement
remain. Match endpoints over four frames for a seamless looping clip.
Run: blender -b -t 2 --python this.py -- WORKDIR BVH RETARGET_ADDON
"""
import bpy,sys,pathlib,importlib.util,json,struct,math,hashlib,statistics
from mathutils import Matrix,Vector
P,BVH,ADDON=map(pathlib.Path,sys.argv[sys.argv.index('--')+1:])
assert hashlib.sha256(BVH.read_bytes()).hexdigest()=='320fceb9f8269b8d44f5142385e98e236eccc24cee3728d8227a4933abb82564'
bpy.ops.wm.open_mainfile(filepath=str((P/'worker-rig.blend').resolve()))
t=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
m=next(o for o in bpy.context.scene.objects if o.type=='MESH')
for ob in list(bpy.context.scene.objects):
 if ob not in (t,m):bpy.data.objects.remove(ob,do_unlink=True)
for tr in list(t.animation_data.nla_tracks):t.animation_data.nla_tracks.remove(tr)
t.animation_data.use_nla=False
scene=bpy.context.scene;scene.render.fps=24;scene.render.fps_base=1
idle=bpy.data.actions['RB_Idle_Loop'];t.animation_data.action=idle
scene.frame_set(int(idle.frame_range[0]));bpy.context.view_layer.update()
hands={pb.name:pb.matrix_basis.copy() for pb in t.pose.bones if 'Finger' in pb.name or pb.name.endswith(' Hand')}
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.import_anim.bvh(filepath=str(BVH.resolve()),global_scale=.05,frame_start=1,use_fps_scale=True,update_scene_fps=False,axis_forward='-Z',axis_up='Y')
s=bpy.context.object;assert s.type=='ARMATURE'
a=s.animation_data.action
lo,hi=13,48;a.use_frame_range=True;a.frame_start=lo;a.frame_end=hi
def srcpos(n):return s.matrix_world@s.pose.bones[n].head
def targetpos(n):return t.matrix_world@t.pose.bones[n].head
def knee(p,names):
 v=[p(k) for k in names];return 180-math.degrees((v[0]-v[1]).angle(v[2]-v[1]))
src=[]
for f in range(lo,hi+1):
 scene.frame_set(f);bpy.context.view_layer.update()
 row={'frame':f,'hips':list(srcpos('Hips'))}
 for side,n in [('L','Left'),('R','Right')]:
  row[side]=knee(srcpos,[n+k for k in ['UpLeg','Leg','Foot']])
  row[n+'Toe']=list(srcpos(n+'ToeBase'))
 src.append(row)
dv=Vector(src[-1]['hips'])-Vector(src[0]['hips'])
heading_delta=math.atan2(dv.x,-dv.y)
assert abs(heading_delta)<math.radians(15)
spec=importlib.util.spec_from_file_location('retarget_bake',str((ADDON/'__init__.py').resolve()),submodule_search_locations=[str(ADDON.resolve())])
rb=importlib.util.module_from_spec(spec);sys.modules['retarget_bake']=rb;spec.loader.exec_module(rb);rb.register()
cfg=scene.rb_settings;cfg.source=s;cfg.target=t;cfg.items.clear();cfg.chains.clear()
def mp(a,b,mode='DELTA',loc=False):
 assert a in s.data.bones and b in t.data.bones,(a,b);rb._add_item(cfg,a,b,mode,loc)
mp('Hips','Bip01 Pelvis','DELTA',True)
for a,b in [('LowerBack','Spine'),('Spine','Spine1'),('Spine1','Spine2'),('Neck','Neck'),('Head','Head')]:mp(a,'Bip01 '+b)
for side,name in [('L','Left'),('R','Right')]:
 for a,b,mode in [('Shoulder','Clavicle','DELTA'),('Arm','UpperArm','AIM'),('ForeArm','Forearm','AIM'),('UpLeg','Thigh','AIM'),('Leg','Calf','AIM'),('Foot','Foot','DELTA'),('ToeBase','Toe0','DELTA')]:mp(name+a,'Bip01 '+side+' '+b,mode)
 for up,low,end in [('Thigh','Calf','Foot'),('UpperArm','Forearm','Hand')]:
  c=cfg.chains.add();c.up='Bip01 '+side+' '+up;c.low='Bip01 '+side+' '+low;c.src_end=name+end;c.use=True
cfg.auto_scale=True;cfg.fit_ground=True;cfg.in_place=True;cfg.root_motion=False;cfg.use_ik=True;cfg.set_range=True;cfg.delete_source=False;cfg.action_name='RB_CMU_Walk_07_04'
proof=rb.do_bake(bpy.context,cfg)
act=t.animation_data.action;assert act.name.startswith('RB_CMU_Walk_07_04')
act.use_fake_user=True
root=t.pose.bones['Bip01 Pelvis'];centers=[];samples=[]
for f in range(lo,hi+1):
 scene.frame_set(f);bpy.context.view_layer.update()
 centers.append(targetpos(root.name).copy());samples.append((f,root.matrix.copy()))
center=sum(centers,Vector())/len(centers);rot=Matrix.Rotation(-heading_delta,4,'Z');comp=rot@Matrix.Translation(Vector((-center.x,-center.y,0)))
for f,pose in samples:
 scene.frame_set(f)
 root.matrix=t.matrix_world.inverted()@comp@t.matrix_world@pose
 root.keyframe_insert('location',frame=f);root.keyframe_insert('rotation_quaternion',frame=f)
 for n,basis in hands.items():
  pb=t.pose.bones[n];pb.rotation_mode='QUATERNION';pb.matrix_basis=basis;pb.keyframe_insert('rotation_quaternion',frame=f)
# Record the original retargeted endpoint matrices and use the exact mean
# local pose at both ends; only four boundary frames receive a tapered edit.
names=[it.tgt for it in cfg.items]+list(hands)
poses={}
for f in range(lo,hi+1):
 scene.frame_set(f);bpy.context.view_layer.update()
 poses[f]={n:(t.pose.bones[n].rotation_quaternion.copy(),t.pose.bones[n].location.copy()) for n in names}
for f in list(range(lo,lo+4))+list(range(hi-3,hi+1)):
 scene.frame_set(f);d=min(f-lo,hi-f);weight=(1-d/4)**2
 for n in names:
  pb=t.pose.bones[n];q,p=poses[f][n];q0,p0=poses[lo][n];q1,p1=poses[hi][n]
  qavg=q0.slerp(q1,.5);pavg=p0.lerp(p1,.5)
  pb.rotation_quaternion=q.slerp(qavg,weight);pb.keyframe_insert('rotation_quaternion',frame=f)
  if n==root.name:pb.location=p.lerp(pavg,weight);pb.keyframe_insert('location',frame=f)
# CMU BVH has a zero-height bind Hips, but first motion root holds
# full captured body height. The generic retargeter consequently added
# a duplicate ~1m pelvis translation. Measure the actual skinned boot soles
# and subtract the median sole plane; preserve captured vertical sway.
def sole():
 e=m.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return min((e.matrix_world@v.co).z for v in e.data.vertices)
ground=[]
for f in range(lo,hi+1):
 scene.frame_set(f);bpy.context.view_layer.update();ground.append(sole())
ground_shift=statistics.median(ground)
for f in range(lo,hi+1):
 scene.frame_set(f);bpy.context.view_layer.update()
 root.matrix=t.matrix_world.inverted()@Matrix.Translation(Vector((0,0,-ground_shift)))@t.matrix_world@root.matrix
 root.keyframe_insert('location',frame=f)
ground_corrected=[]
for f in range(lo,hi+1):
 scene.frame_set(f);bpy.context.view_layer.update();ground_corrected.append(sole())
assert max(abs(z) for z in ground_corrected)<.035,ground_corrected
# Frame-by-frame metrics, captured from the actual retargeted target skeleton.
bones=['Bip01 L Toe0','Bip01 R Toe0','Bip01 L Foot','Bip01 R Foot']
g=[];target=[]
for f in range(lo,hi+1):
 scene.frame_set(f);bpy.context.view_layer.update()
 g.append({n:list(targetpos(n)) for n in bones})
 row={'frame':f,'hips':list(targetpos(root.name))}
 for side in ['L','R']:
  row[side]=knee(targetpos,[f'Bip01 {side} {k}' for k in ['Thigh','Calf','Foot']])
 row['torsoIncline']=math.degrees((targetpos('Bip01 Head')-targetpos(root.name)).angle(Vector((0,0,1))))
 target.append(row)
def stats(rows,keys):
 return {k:{'min':round(min(r[k] for r in rows),3),'median':round(statistics.median(r[k] for r in rows),3),'max':round(max(r[k] for r in rows),3)} for k in keys}
end=max((Vector(g[0][n])-Vector(g[-1][n])).length for n in bones)
contact=[]
for n in bones[:2]:
 h=min(r[n][2] for r in g)
 contact.extend((b[n][1]-a[n][1])*24 for a,b in zip(g,g[1:]) if max(a[n][2],b[n][2])<h+.04 and b[n][1]>a[n][1])
assert end<.002,end
assert len(contact)>=10 and .5<=statistics.median(contact)*(hi-lo)/24<=2.4,(len(contact),contact)
for o in list(scene.objects):
 if o not in (t,m):bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT');t.select_set(True);m.select_set(True);bpy.context.view_layer.objects.active=t
scene.frame_start=lo;scene.frame_end=hi;scene.frame_set(lo)
p=P/'clean'/'anim-CMU_Walk_07_04.glb'
bpy.ops.export_scene.gltf(filepath=str(p.resolve()),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,export_skins=True,export_image_format='AUTO')
b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);assert len(j['animations'])==1
duration=max(j['accessors'][z['input']]['max'][0] for z in j['animations'][0]['samplers'])-min(j['accessors'][z['input']]['min'][0] for z in j['animations'][0]['samplers'])
assert abs(duration-(hi-lo)/24)<.04,duration
report=json.loads((P/'clean-report.json').read_text())
report['clips']=[r for r in report['clips'] if r['source']!='Walk_Loop']
report['clips'].append({'source':'Walk_Loop','file':p.name,'frames':[lo,hi],'fps':24,'duration':duration,'sha256':hashlib.sha256(b).hexdigest(),'actualSource':'CMU 07_04 slow walk (120Hz, Motionbuilder-friendly converted BVH)','sourceSha256':hashlib.sha256(BVH.read_bytes()).hexdigest()})
(P/'clean-report.json').write_text(json.dumps(report,indent=2))
(P/'gait-samples.json').write_text(json.dumps(g,indent=2))
result={'status':'pass','source':'CMU 07_04 slow walk','sourceURL':'https://mocap.cs.cmu.edu/search.php?subjectnumber=7','sourceGitBlob':'380e2c7994cfa1d2ac1705f2955bad1a43b805ff','sourceSHA256':hashlib.sha256(BVH.read_bytes()).hexdigest(),'sourceFrames':src,'targetFrames':target,'sourceAngles':stats(src,['L','R']),'targetAngles':stats(target,['L','R','torsoIncline']),'duration':duration,'retarget':proof,'cycleEndpointErrorM':end,'sourceTravelM':math.hypot(dv.x,dv.y),'sourceHeadingCorrectionDeg':math.degrees(heading_delta),'skinnedSoleCorrectionM':ground_shift,'skinnedSoleRangeM':[min(ground_corrected),max(ground_corrected)],'contactSampleCount':len(contact),'contactDerivedStrideM':statistics.median(contact)*(hi-lo)/24,'note':'Source actual capture and actual target bake. End pose averaged over 4 frames; no synthetic motion substitution. Native acceptance separate. Data from mocap.cs.cmu.edu, funded by NSF EIA-0196217. May include in products; no direct data resale.'}
(P/'cmu-walk-proof.json').write_text(json.dumps(result,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str((P/'worker-rig-cmu-walk.blend').resolve()))
print(json.dumps({k:v for k,v in result.items() if k not in ('sourceFrames','targetFrames')},indent=2))
