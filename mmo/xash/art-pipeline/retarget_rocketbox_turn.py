"""Bake a real recorded CMU 69_17 quarter-turn on Rocketbox with the pinned existing
Retarget Bake addon. Clip range measured on the imported 120Hz BVH at
Blender's 24 FPS. Compensate captured heading on the root: native actor yaw
already owns heading. The actual source joint trajectory / foot lifting is
kept, not procedurally invented. Use original UAL idle palm/finger pose
because CMU did not capture body-wide finger articulation.
Usage: blender -b -t 3 --python ... -- WORKDIR BVH RETARGET_ADDON
"""
import bpy,sys,pathlib,importlib.util,json,struct,math
from mathutils import Matrix,Vector
P,BVH,ADDON=map(pathlib.Path,sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=str((P/'worker-rig.blend').resolve()))
t=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');m=next(o for o in bpy.context.scene.objects if o.type=='MESH')
for ob in list(bpy.context.scene.objects):
 if ob not in (t,m):bpy.data.objects.remove(ob,do_unlink=True)
for tr in list(t.animation_data.nla_tracks):t.animation_data.nla_tracks.remove(tr)
t.animation_data.use_nla=False
# Palm and fingers from professionally authored UAL idle, not CMU's
# unmeasured synthetic hand channels.
scene=bpy.context.scene;scene.render.fps=24;scene.render.fps_base=1
idle=bpy.data.actions['RB_Idle_Loop'];t.animation_data.action=idle
scene.frame_set(int(idle.frame_range[0]));bpy.context.view_layer.update()
hands={pb.name:pb.matrix_basis.copy() for pb in t.pose.bones if 'Finger' in pb.name or pb.name.endswith(' Hand')}
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.import_anim.bvh(filepath=str(BVH.resolve()),global_scale=.05,frame_start=1,use_fps_scale=True,update_scene_fps=False,axis_forward='-Z',axis_up='Y')
s=bpy.context.object;assert s.type=='ARMATURE'
a=s.animation_data.action
# Empirical observed source heading -93.7 to +3 degrees, 15..57.
lo,hi=15,57;a.use_frame_range=True;a.frame_start=lo;a.frame_end=hi
assert a.frame_range[0]==lo and round(a.frame_range[1])==hi,a.frame_range[:]
spec=importlib.util.spec_from_file_location('retarget_bake',str((ADDON/'__init__.py').resolve()),submodule_search_locations=[str(ADDON.resolve())])
rb=importlib.util.module_from_spec(spec);sys.modules['retarget_bake']=rb;spec.loader.exec_module(rb);rb.register()
cfg=scene.rb_settings;cfg.source=s;cfg.target=t;cfg.items.clear();cfg.chains.clear()
def mp(a,b,mode='DELTA',loc=False):assert a in s.data.bones and b in t.data.bones,(a,b);rb._add_item(cfg,a,b,mode,loc)
mp('Hips','Bip01 Pelvis','DELTA',True)
for a,b in [('LowerBack','Spine'),('Spine','Spine1'),('Spine1','Spine2'),('Neck','Neck'),('Head','Head')]:mp(a,'Bip01 '+b)
for side,name in [('L','Left'),('R','Right')]:
 for a,b,mode in [('Shoulder','Clavicle','DELTA'),('Arm','UpperArm','AIM'),('ForeArm','Forearm','AIM'),('UpLeg','Thigh','AIM'),('Leg','Calf','AIM'),('Foot','Foot','DELTA'),('ToeBase','Toe0','DELTA')]:mp(name+a,'Bip01 '+side+' '+b,mode)
 for up,low,end in [('Thigh','Calf','Foot'),('UpperArm','Forearm','Hand')]:
  c=cfg.chains.add();c.up='Bip01 '+side+' '+up;c.low='Bip01 '+side+' '+low;c.src_end=name+end;c.use=True
cfg.auto_scale=True;cfg.fit_ground=True;cfg.in_place=True;cfg.root_motion=False;cfg.use_ik=True;cfg.set_range=True;cfg.delete_source=False;cfg.action_name='RB_CMU_Turn_90'
proof=rb.do_bake(bpy.context,cfg)
act=t.animation_data.action;assert act.name.startswith('RB_CMU_Turn_90')
# Do not read poses after each inserted root key: collect all retargeted poses
# first, then apply exact heading compensation and the existing idle palms.
samples=[];root=t.pose.bones['Bip01 Pelvis'];rest=root.bone.matrix_local.copy()
for f in range(lo,hi+1):
 scene.frame_set(f);bpy.context.view_layer.update()
 side=t.pose.bones['Bip01 L UpperArm'].head-t.pose.bones['Bip01 R UpperArm'].head
 forward=side.cross(Vector((0,0,1)));heading=math.atan2(forward.y,forward.x)
 center=t.pose.bones['Bip01 Pelvis'].head.copy()
 samples.append((f,heading,center,root.matrix.copy()))
ref=samples[0][1];base=samples[0][2]
deltas=[];root.rotation_mode='QUATERNION'
for f,heading,center,pose in samples:
 # Exact inverse recorded turn, pivot around the actual retargeted pelvis.
 # Horizontal translation is delegated to the game; preserve hip height.
 d=math.atan2(math.sin(heading-ref),math.cos(heading-ref));deltas.append(math.degrees(d))
 rot=Matrix.Rotation(-d,4,'Z');p=Vector((center.x,center.y,0));q=Vector((base.x,base.y,0))
 transform=Matrix.Translation(q)@rot@Matrix.Translation(-p)
 scene.frame_set(f);root.matrix=transform@pose
 root.keyframe_insert('location',frame=f);root.keyframe_insert('rotation_quaternion',frame=f)
 for n,basis in hands.items():
  pb=t.pose.bones[n];pb.rotation_mode='QUATERNION';pb.matrix_basis=basis;pb.keyframe_insert('rotation_quaternion',frame=f)
# Rotation is compensated in the clip, so native actor yaw can follow the
# recorded progression with one fixed calibrated phase, without doubling.
assert 65<abs(deltas[-1])<125,deltas[-1]
for ob in list(bpy.context.scene.objects):
 if ob not in (t,m):bpy.data.objects.remove(ob,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT');t.select_set(True);m.select_set(True);bpy.context.view_layer.objects.active=t
scene.frame_start=lo;scene.frame_end=hi;scene.frame_set(lo)
p=P/'clean'/'anim-CMU_Turn_90.glb'
bpy.ops.export_scene.gltf(filepath=str(p.resolve()),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,export_skins=True,export_image_format='AUTO')
b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+n]);assert len(d['animations'])==1
dur=max(d['accessors'][z['input']]['max'][0] for z in d['animations'][0]['samplers'])-min(d['accessors'][z['input']]['min'][0] for z in d['animations'][0]['samplers'])
assert abs(dur-(hi-lo)/24)<.04,dur
report=json.loads((P/'clean-report.json').read_text());report['clips']=[a for a in report['clips'] if a['source']!='CMU_Turn_90'];report['clips'].append({'source':'CMU_Turn_90','file':p.name,'frames':[lo,hi],'fps':24,'duration':dur,'sourceHeadingDegrees':deltas,'provenance':{'dataset':'CMU Graphics Lab Motion Capture','take':'69_17','url':'https://mocap.cs.cmu.edu/','converter':'cgspeed MotionBuilder BVH 2010','sourceBlob':'fb4768e19c63f63373cb7de1455b96a959929439'}})
(P/'clean-report.json').write_text(json.dumps(report,indent=2))
(P/'turn-proof.json').write_text(json.dumps({'status':'pass','frames':[lo,hi],'duration':dur,'heading':deltas,'addon':proof,'note':'In-place captured turn, heading delegated to native yaw, no authored gait curve'},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str((P/'worker-rig-turn.blend').resolve()))
print('Native source turn',dur,deltas[-1],proof)
