"""Bake exact recorded source turn to native 24 FPS and retest actual
weighted garment/sole geometry after sampling. No runtime or role changes.
"""
import bpy,pathlib,sys,json,math,hashlib,struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=pathlib.Path(sys.argv[-1]);bpy.ops.wm.open_mainfile(filepath=str((P/'worker-rig-rocketbox-native-turn-probe.blend').resolve()))
s=bpy.context.scene;m=next(o for o in s.objects if o.type=='MESH');t=next(x.object for x in m.modifiers if x.type=='ARMATURE')
for ob in list(s.objects):
 if ob not in (t,m):bpy.data.objects.remove(ob,do_unlink=True)
old=bpy.data.actions['RB_Rocketbox_Female_Turn_90'];t.animation_data.action=old
proof=json.loads((P/'rocketbox-direct-turn-probe.json').read_text());assert len(proof['rows'])==71 and proof['sourceSHA']=='240d68bd4ef3ab65a7307256fb733b16bd66b8e2c0e6a437d412cd157e1096c9'
poses=[];headings=[]
for f in range(57):
 q=f*1.25;i=math.floor(q);a=q-i;s.frame_set(i,subframe=a);bpy.context.view_layer.update();poses.append({b.name:b.matrix_basis.copy() for b in t.pose.bones})
 h=proof['rows'][i]['headingDeg'];h2=proof['rows'][min(i+1,70)]['headingDeg'];headings.append(h+(h2-h)*a)
headings[0]=0.;assert 89.9<headings[-1]<90.1
act=bpy.data.actions.new('RB_Rocketbox_Female_Turn_90_24fps');act.use_fake_user=True;t.animation_data.action=act;s.render.fps=24;s.render.fps_base=1;s.frame_start=0;s.frame_end=56
for f,pose in enumerate(poses):
 for b in t.pose.bones:
  b.matrix_basis=pose[b.name];b.rotation_mode='QUATERNION';b.keyframe_insert('location',frame=f,group=b.name);b.keyframe_insert('rotation_quaternion',frame=f,group=b.name);b.keyframe_insert('scale',frame=f,group=b.name)
# Correct only interpolated root Z at each 24 FPS sample. Fractional
# source sampling produced one 13.5 mm sole penetration; ground exact
# weighted soles while keeping all joint rotations, source heading and time.
root=t.pose.bones['Bip01 Pelvis'];ground_shift=[]
for f in range(57):
 s.frame_set(f);bpy.context.view_layer.update();e=m.evaluated_get(bpy.context.evaluated_depsgraph_get());sole=min((e.matrix_world@v.co).z for v in e.data.vertices);ground_shift.append(sole);root.matrix=__import__('mathutils').Matrix.Translation(t.matrix_world.inverted().to_3x3()@Vector((0,0,-sole)))@root.matrix;root.keyframe_insert('location',frame=f,group=root.name)
assert max(abs(v) for v in ground_shift)<.02
# Actual skinned garment triangles, both sides of tunic, at each native frame.
m.data.calc_loop_triangles();uv=m.data.uv_layers.active.data;wv=[m.matrix_world@v.co for v in m.data.vertices];A=[];L=[]
for tri in m.data.loop_triangles:
 if m.data.materials[tri.material_index].name!='f152_body':continue
 coords=[uv[l].uv for l in tri.loops];v=list(tri.vertices)
 if max(wv[i].z for i in v)>.955:continue
 if all(.30<q.x<.70 and q.y>.15 for q in coords):A.append(v)
 if all(q.y<.40 and q.x<.33 for q in coords) or all(q.y<.40 and q.x>.67 for q in coords):L.append(v)
rows=[]
for f in range(57):
 s.frame_set(f);bpy.context.view_layer.update();e=m.evaluated_get(bpy.context.evaluated_depsgraph_get());vs=[e.matrix_world@v.co for v in e.data.vertices];b1=BVHTree.FromPolygons(vs,A,all_triangles=True,epsilon=1e-5);b2=BVHTree.FromPolygons(vs,L,all_triangles=True,epsilon=1e-5);pairs=[(i,j) for i,j in b1.overlap(b2) if not set(A[i]).intersection(L[j])];rows.append({'frame':f,'heading':headings[f],'pairs':len(pairs),'soleM':min(v.z for v in vs),'pelvisM':(t.matrix_world@t.pose.bones['Bip01 Pelvis'].head).z})
assert max(x['pairs'] for x in rows)==0,rows
assert max(abs(x['soleM']) for x in rows)<.012,rows
assert min(x['pelvisM'] for x in rows)>.8 and max(x['pelvisM'] for x in rows)<1.02
bpy.ops.object.select_all(action='DESELECT');t.select_set(True);m.select_set(True);bpy.context.view_layer.objects.active=t
out=P/'clean/anim-Rocketbox_Female_Turn_90.glb';bpy.ops.export_scene.gltf(filepath=str(out.resolve()),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,export_skins=True)
raw=out.read_bytes();j=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]]);assert len(j['animations'])==1
anim=j['animations'][0];mins=[j['accessors'][x['input']]['min'][0] for x in anim['samplers']];maxs=[j['accessors'][x['input']]['max'][0] for x in anim['samplers']];duration=max(maxs)-min(mins);assert abs(duration-56/24)<.02
report=json.loads((P/'clean-report.json').read_text());report['clips']=[x for x in report['clips'] if x['source']!='Rocketbox_Female_Turn_90'];report['clips'].append({'source':'Rocketbox_Female_Turn_90','file':out.name,'fps':24,'frames':[0,56],'duration':duration,'sha256':hashlib.sha256(raw).hexdigest(),'provenance':{'dataset':'Microsoft Rocketbox MIT','take':'f_turn_left_90.max.fbx','revision':'0943055db6ec570bcef9f2c8b41c9e5467c808f9','sourceSHA':proof['sourceSHA']}});(P/'clean-report.json').write_text(json.dumps(report,indent=2))
(P/'role-sequences.json').write_text(json.dumps({'turn':'Rocketbox_Female_Turn_90'},indent=2))
(P/'turn-proof.json').write_text(json.dumps({'status':'pass','motion':'rocketbox-female-left-90','duration':duration,'heading':headings,'sourceSHA':proof['sourceSHA'],'frames':[0,56],'scope':'Native 24 fps resampling of actual official source recorded turn, zero tunic-trouser overlap; actor yaw delegated','resampleRootCorrectionM':ground_shift,'samples':rows},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str((P/'worker-rig-rocketbox-native-turn-24fps.blend').resolve()))
print('PASS',duration,'frames',len(rows),'sole',min(x['soleM'] for x in rows),max(x['soleM'] for x in rows),'rows zero overlap',sum(x['pairs'] for x in rows),flush=True)
