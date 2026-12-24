"""Extend a compiled role using official CC0 Quaternius UAL2 Standard.
No authored movement curves: import and bake through the pinned retargeter.
Usage: blender -b -t 2 --python FILE -- WORKDIR UAL2_GLB ADDON CLIP
"""
import bpy,sys,json,pathlib,importlib.util,struct,hashlib,math
P,U,A=map(pathlib.Path,sys.argv[sys.argv.index('--')+1:-1]);clip=sys.argv[-1]
assert clip in ('Idle_FoldArms_Loop','Yes','Chest_Open','Idle_No_Loop')
source_sha=hashlib.sha256(U.read_bytes()).hexdigest()
source_editions={
 '0815dd05531cae9bc313fc9c0ba81330bc72f8e19ec45f73738e74ddc5796a43':'original-pinned-OGA',
 # Author's Standard v2.2 CC0 pack. Only the four explicitly noncombat
 # clips above are permitted, each still passes duration/retarget QA.
 '8cee20ab1bc55130092447e810e26df22dd2803eccc54f52137a7d54d7ab88a8':'standard-v2.2',
}
assert source_sha in source_editions,'unexpected source edition'
bpy.ops.wm.open_mainfile(filepath=str((P/'worker-rig-turn.blend').resolve()))
t=bpy.data.objects['AtelierWorkerRig'];m=bpy.data.objects['AtelierWorkerWeighted']
for ob in list(bpy.context.scene.objects):
 if ob not in (t,m):bpy.data.objects.remove(ob,do_unlink=True)
for tr in list(t.animation_data.nla_tracks):t.animation_data.nla_tracks.remove(tr)
t.animation_data.use_nla=False
scene=bpy.context.scene;scene.render.fps=24;scene.render.fps_base=1
bpy.ops.import_scene.gltf(filepath=str(U.resolve()))
src=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE' and o!=t)
action=bpy.data.actions[clip+'_Armature'];src.animation_data.action=action
for tr in list(src.animation_data.nla_tracks):src.animation_data.nla_tracks.remove(tr)
src.animation_data.use_nla=False
spec=importlib.util.spec_from_file_location('retarget_bake',str((A/'__init__.py').resolve()),submodule_search_locations=[str(A.resolve())])
rb=importlib.util.module_from_spec(spec);sys.modules['retarget_bake']=rb;spec.loader.exec_module(rb);rb.register()
cfg=scene.rb_settings;cfg.source=src;cfg.target=t;cfg.items.clear();cfg.chains.clear()
def mp(a,b,mode='DELTA',loc=False):
 assert a in src.data.bones and b in t.data.bones,(a,b)
 rb._add_item(cfg,a,b,mode,loc)
mp('pelvis','spine05','DELTA',True)
for a,b in [('spine_01','spine03'),('spine_02','spine02'),('spine_03','spine01'),('neck_01','neck01'),('Head','head')]:mp(a,b)
for short,side in [('l','L'),('r','R')]:
 for a,b,mode in [('clavicle','clavicle','DELTA'),('upperarm','upperarm01','AIM'),('lowerarm','lowerarm01','AIM'),('hand','wrist','DELTA'),('thigh','upperleg01','AIM'),('calf','lowerleg01','AIM'),('foot','foot','DELTA'),('ball','toe1-1','DELTA')]:mp(a+'_'+short,b+'.'+side,mode)
 for i,finger in enumerate(('thumb','index','middle','ring','pinky'),1):
  for k in range(1,4):mp(f'{finger}_{k:02d}_{short}',f'finger{i}-{k}.{side}')
 for up,low,end in [('upperleg01','lowerleg01','foot'),('upperarm01','lowerarm01','hand')]:
  c=cfg.chains.add();c.up=up+'.'+side;c.low=low+'.'+side;c.src_end=end+'_'+short;c.use=True
cfg.auto_scale=True;cfg.fit_ground=True;cfg.in_place=True;cfg.root_motion=False;cfg.use_ik=True;cfg.set_range=True;cfg.delete_source=False;cfg.action_name='AT_UAL2_'+clip
proof=rb.do_bake(bpy.context,cfg);target_action=t.animation_data.action
lo,hi=map(int,proof['frames']);assert hi>lo
samples=[]
for f in range(lo,hi+1):
 scene.frame_set(f);bpy.context.view_layer.update()
 samples.append({n:list(t.pose.bones[n].head) for n in ['foot.L','foot.R','toe1-1.L','toe1-1.R','spine05','upperarm01.L','lowerarm01.L','wrist.L','wrist.R','upperleg01.L','lowerleg01.L']})
assert all(math.isfinite(v) for a in samples for co in a.values() for v in co)
for ob in list(scene.objects):
 if ob not in (t,m):bpy.data.objects.remove(ob,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT');t.select_set(True);m.select_set(True);bpy.context.view_layer.objects.active=t
scene.frame_start=lo;scene.frame_end=hi;scene.frame_set(lo)
p=P/'clean'/('anim-UAL2_'+clip+'.glb')
bpy.ops.export_scene.gltf(filepath=str(p.resolve()),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,export_skins=True,export_image_format='AUTO')
b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+n]);assert len(d['animations'])==1
dur=max(d['accessors'][z['input']]['max'][0] for z in d['animations'][0]['samplers'])-min(d['accessors'][z['input']]['min'][0] for z in d['animations'][0]['samplers'])
assert abs(dur-(hi-lo)/24)<.04,dur
report=json.loads((P/'clean-report.json').read_text());report['clips']=[x for x in report['clips'] if x['source']!='UAL2_'+clip]
report['clips'].append(dict(source='UAL2_'+clip,file=p.name,frames=[lo,hi],fps=24,duration=dur,samples=samples,
 provenance=dict(source='Quaternius Universal Animation Library 2: Standard',license='CC0',sha256=source_sha,edition=source_editions[source_sha]),addon=proof))
(P/'clean-report.json').write_text(json.dumps(report,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str((P/('worker-rig-role-'+clip+'.blend')).resolve()))
print('ROLE CLIP PASS',clip,dur,proof)
