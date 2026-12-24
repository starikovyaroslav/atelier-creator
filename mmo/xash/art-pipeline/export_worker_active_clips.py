"""Re-export the actual retargeter's baked actions one at a time with
Blender's standard glTF SCENE mode, exact action range and no source NLA.
Prevents ACTIVE_ACTIONS from merging unrelated strips into a 5.17s clip.
"""
import bpy,sys,pathlib,json,struct,math
from mathutils import Vector
P=pathlib.Path(sys.argv[-1]);O=P/'clean';O.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str((P/'worker-rig.blend').resolve()))
t=bpy.data.objects['AtelierWorkerRig'];m=bpy.data.objects['AtelierWorkerWeighted']
# Completely isolate the target in its own scene collection; source is
# not exported and no other actions are evaluated.
for ob in list(bpy.context.scene.objects):
 if ob not in (t,m):bpy.data.objects.remove(ob,do_unlink=True)
for tr in list(t.animation_data.nla_tracks):t.animation_data.nla_tracks.remove(tr)
t.animation_data.use_nla=False
bpy.ops.object.select_all(action='DESELECT');t.select_set(True);m.select_set(True);bpy.context.view_layer.objects.active=t
scene=bpy.context.scene;fps=scene.render.fps/scene.render.fps_base
actions={a.name:a for a in bpy.data.actions if a.name.startswith('AT_')}
rows=[]
for name,action in actions.items():
 t.animation_data.action=action
 lo,hi=map(lambda x:int(round(x)),action.frame_range);scene.frame_start=lo;scene.frame_end=hi
 # Preserve pose action and source playback duration. Sample actual target
 # ankle/toe, hip and elbow joint positions; no new animation curves.
 samples=[]
 for f in range(lo,hi+1):
  scene.frame_set(f);bpy.context.view_layer.update()
  samples.append({n:list(t.pose.bones[n].head) for n in ['foot.L','foot.R','toe1-1.L','toe1-1.R','spine05','upperarm01.L','lowerarm01.L','wrist.L','upperleg01.L','lowerleg01.L']})
 p=O/('anim-'+name[3:]+'.glb')
 bpy.ops.export_scene.gltf(filepath=str(p.resolve()),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,export_skins=True,export_image_format='AUTO')
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+n])
 assert len(d['skins'])==1 and len(d['animations'])==1
 a=d['animations'][0]
 # Check actual exported timing, not merely action name.
 duration=max(d['accessors'][z['input']]['max'][0] for z in a['samplers'])-min(d['accessors'][z['input']]['min'][0] for z in a['samplers'])
 expected=(hi-lo)/fps
 if abs(duration-expected)>.045:raise RuntimeError(f'{name} wrong exported duration {duration} expected {expected}')
 rows.append({'source':name[3:],'file':p.name,'frames':[lo,hi],'fps':fps,'duration':duration,'samples':samples})
 print('Clean clip',name,hi-lo+1,'frames',duration,flush=True)
(P/'clean-report.json').write_text(json.dumps({'status':'pass','clips':rows},indent=2))
