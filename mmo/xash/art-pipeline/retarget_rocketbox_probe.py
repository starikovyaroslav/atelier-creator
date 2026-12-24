"""Two noncombat motions on the authentic rig. No authored animation.
Gate before a complete native Studio sequence conversion."""
import bpy,sys,pathlib,json,hashlib,importlib.util,math,struct
from mathutils import Vector
P,U,A=map(pathlib.Path,sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=str((P/'worker-source.blend').resolve()))
t=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
m=next(o for o in bpy.context.scene.objects if o.type=='MESH')
scene=bpy.context.scene;scene.render.fps=24;scene.render.fps_base=1
bpy.ops.import_scene.gltf(filepath=str(U.resolve()))
s=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE' and o!=t)
spec=importlib.util.spec_from_file_location('retarget_bake',str((A/'__init__.py').resolve()),submodule_search_locations=[str(A.resolve())])
rb=importlib.util.module_from_spec(spec);sys.modules['retarget_bake']=rb;spec.loader.exec_module(rb);rb.register()
cfg=scene.rb_settings;cfg.source=s;cfg.target=t;cfg.items.clear();cfg.chains.clear()
def mp(src,dst,mode='DELTA',loc=False):
 assert src in s.data.bones and dst in t.data.bones,(src,dst)
 rb._add_item(cfg,src,dst,mode,loc)
mp('DEF-hips','Bip01 Pelvis','DELTA',True)
for a,b in [('DEF-spine.001','Spine'),('DEF-spine.002','Spine1'),('DEF-spine.003','Spine2'),('DEF-neck','Neck'),('DEF-head','Head')]:mp(a,'Bip01 '+b)
for side in ['L','R']:
 for a,b,mode in [('shoulder','Clavicle','DELTA'),('upper_arm','UpperArm','AIM'),('forearm','Forearm','AIM'),('hand','Hand','DELTA'),('thigh','Thigh','AIM'),('shin','Calf','AIM'),('foot','Foot','DELTA'),('toe','Toe0','DELTA')]:
  mp('DEF-'+a+'.'+side,'Bip01 '+side+' '+b,mode)
 for i,f in enumerate(['thumb','f_index','f_middle','f_ring','f_pinky']):
  for k in range(1,4):mp(f'DEF-{f}.{k:02d}.{side}',f'Bip01 {side} Finger{i}'+('' if k==1 else str(k-1)))
 for up,low,end in [('Thigh','Calf','foot'),('UpperArm','Forearm','hand')]:
  c=cfg.chains.add();c.up=f'Bip01 {side} {up}';c.low=f'Bip01 {side} {low}';c.src_end=f'DEF-{end}.{side}';c.use=True
cfg.auto_scale=True;cfg.fit_ground=True;cfg.in_place=True;cfg.root_motion=False;cfg.use_ik=True;cfg.set_range=True;cfg.delete_source=False
rows=[]
for name in ['Idle_Loop','Walk_Loop']:
 s.animation_data.action=bpy.data.actions[name+'_Rig'];cfg.action_name='RB_'+name
 proof=rb.do_bake(bpy.context,cfg);a=t.animation_data.action;a.use_fake_user=True
 lo,hi=map(int,proof['frames']);scene.frame_start=lo;scene.frame_end=hi
 samples=[]
 bones=['Bip01 Pelvis','Bip01 L Foot','Bip01 R Foot','Bip01 L Hand','Bip01 R Hand','Bip01 Head']
 for f in range(lo,hi+1):
  scene.frame_set(f);bpy.context.view_layer.update()
  samples.append({n:list(t.matrix_world@t.pose.bones[n].head) for n in bones})
 assert all(math.isfinite(v) for g in samples for co in g.values() for v in co)
 # Detect catastrophic scale/retarget error before export.
 assert all(-.25<g['Bip01 L Foot'][2]<.75 and -.25<g['Bip01 R Foot'][2]<.75 and .6<g['Bip01 Pelvis'][2]<1.3 for g in samples)
 bpy.ops.object.select_all(action='DESELECT');t.select_set(True);m.select_set(True);bpy.context.view_layer.objects.active=t
 p=P/('probe-'+name+'.glb')
 bpy.ops.export_scene.gltf(filepath=str(p.resolve()),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,export_skins=True)
 raw=p.read_bytes();j=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]]);assert len(j['animations'])==1
 duration=max(j['accessors'][v['input']]['max'][0] for v in j['animations'][0]['samplers'])-min(j['accessors'][v['input']]['min'][0] for v in j['animations'][0]['samplers'])
 assert abs(duration-(hi-lo)/24)<.05
 rows.append(dict(clip=name,frames=[lo,hi],duration=duration,sha256=hashlib.sha256(raw).hexdigest(),retarget=proof,range={n:{'min':[min(g[n][i] for g in samples) for i in range(3)],'max':[max(g[n][i] for g in samples) for i in range(3)]} for n in bones}))
for ob in list(scene.objects):
 if ob not in (t,m):bpy.data.objects.remove(ob,do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=str((P/'worker-retarget-probe.blend').resolve()))
(P/'retarget-probe.json').write_text(json.dumps(dict(status='motion-import-pass',sourceSha256=hashlib.sha256(U.read_bytes()).hexdigest(),clips=rows,nativeStatus='pending',visualStatus='pending'),indent=2)+'\n')
print('two motions exported',[(x['clip'],x['duration']) for x in rows])
