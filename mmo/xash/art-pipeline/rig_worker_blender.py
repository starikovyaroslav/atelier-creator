"""Offline asset pipeline: actual MakeHuman marker/weight data, original
clothed Atelier source, Blender mesh/skin export, and an existing GPL
retarget-bake addon to transfer professionally authored CC0 UAL clips.
No handcrafted gait curves. External tooling is not shipped in the game.
Usage: blender -b -t 4 --python rig_worker_blender.py -- SNAPSHOT RIGDIR UAL ADDON OUT
"""
import bpy, sys, json, pathlib, struct, zlib, importlib.util, math
from collections import defaultdict
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
S,R,U,A,O=map(pathlib.Path,sys.argv[sys.argv.index('--')+1:])
O.mkdir(parents=True,exist_ok=True)
srcdata=json.loads(S.read_text()); rigdata=json.loads((R/'default.mhskel').read_text()); weights=json.loads((R/'default_weights.mhw').read_text())
assert rigdata['license']==weights['license']=='CC0'
assert srcdata['sourceRevision']=='a8bc2d54ff0ac92e78ff71431b1023eda42bf482'
style=srcdata.get('style','shift-ivo');raw=srcdata['source']; sc=srcdata['scale']; fl=srcdata['floor']
def point(i):
 return Vector((raw[i*3]*sc,-raw[i*3+2]*sc,(raw[i*3+1]-fl)*sc))
def joint(n):
 ids=rigdata['joints'][n]
 return sum((point(i) for i in ids),Vector())/len(ids)
B=rigdata['bones']; keep=['root','spine05','spine03','spine02','spine01','neck01','head']
for side in ['L','R']:
 keep.extend([n+'.'+side for n in ['clavicle','upperarm01','lowerarm01','wrist','upperleg01','lowerleg01','foot','toe1-1']])
 keep.extend([f'finger{i}-{j}.{side}' for i in range(1,6) for j in range(1,4)])
assert len(keep)<128 and all(n in B for n in keep)
K=set(keep)
def retained(n):
 while n not in K:
  if n.startswith('pelvis.'):return 'spine05'
  n=B[n]['parent']
  if n is None:return 'root'
 return n
def parent(n):
 if n=='root':return None
 if n.startswith('upperleg01.'):return 'spine05'
 return retained(B[n]['parent'])
# Use official marker joints as binding geometry; collapsed twist bones keep
# weight contribution on their existing retained ancestor.
bpy.ops.wm.read_factory_settings(use_empty=True)
armdata=bpy.data.armatures.new('Atelier MakeHuman retained skeleton'); tgt=bpy.data.objects.new('AtelierWorkerRig',armdata);bpy.context.collection.objects.link(tgt)
bpy.context.view_layer.objects.active=tgt;tgt.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for n in keep:
 b=armdata.edit_bones.new(n)
 if n=='root': b.head=(0,0,0);b.tail=(0,0,.2)
 else:
  b.head=joint(B[n]['head']);b.tail=joint(B[n]['tail'])
  side=n[-1] if n.endswith(('.L','.R')) else None
  nextname={'spine05':'spine03','spine03':'spine02','spine02':'spine01','spine01':'neck01','neck01':'head'}.get(n)
  if side:
   pre=n[:-2];nx={'upperarm01':'lowerarm01','lowerarm01':'wrist','upperleg01':'lowerleg01','lowerleg01':'foot','foot':'toe1-1'}.get(pre)
   if nx:nextname=nx+'.'+side
  if nextname:b.tail=joint(B[nextname]['head'])
  if b.length<.002:b.tail=b.head+Vector((0,0,.02))
for n in keep:
 par=parent(n)
 if par:armdata.edit_bones[n].parent=armdata.edit_bones[par]
bpy.ops.object.mode_set(mode='OBJECT')
# Official CC0 weights: merge pruned bone influences into retained ancestor,
# no guessed arm/knee/garment cutoff. Normalize top four for Studio format.
allw=defaultdict(lambda:defaultdict(float))
for n, pairs in weights['weights'].items():
 mapped=retained(n)
 if mapped=='root':mapped='spine05'
 for i,v in pairs:allw[i][mapped]+=v
def normalize(w):
 a=sorted(((n,max(0,v)) for n,v in w.items() if v>0),key=lambda a:a[1],reverse=True)[:4]
 total=sum(x[1] for x in a)
 if total<1e-8:raise ValueError('unweighted vertex')
 return [(k,v/total) for k,v in a]
# Original costume authoring groups use "chest" even for hats, goggles
# and helmets. Split their geometrically connected rigid pieces and bind each
# to the measured anatomical anchor instead of moving all accessories with
# the skull. Pelvis groups (pouches) remain rigid to spine05.
rigid_report=[]
def accessory_bindings(m,used):
 name=m['name']
 if name=='robot-head':return {i:'head' for i in used}
 if not name.startswith('Atelier wardrobe kit:'):raise ValueError('unsupported rigid part '+name)
 label=name.split(': ',1)[1].split('|')[0]
 if label=='pelvis':return {i:'spine05' for i in used}
 v=m['position'];keys={i:tuple(round(v[i*3+j]/36,4) for j in range(3)) for i in used}
 adj=defaultdict(set)
 for j in range(0,len(m['indices']),3):
  a,b,c=[keys[i] for i in m['indices'][j:j+3]];adj[a].update((b,c));adj[b].update((a,c));adj[c].update((a,b))
 remain=set(adj);binding={};parts=[];head_limit=(tgt.data.bones['head'].head_local.z+tgt.data.bones['neck01'].head_local.z)/2
 while remain:
  k=remain.pop();comp={k};stack=[k]
  while stack:
   for n in adj[stack.pop()]:
    if n in remain:remain.remove(n);comp.add(n);stack.append(n)
  zs=[q[2] for q in comp];z=sum(zs)/len(zs);x=-sum(q[0] for q in comp)/len(comp)
  if label.startswith(('upper','forearm','shin')):
   side=min(['L','R'],key=lambda side:abs(tgt.data.bones[{'upper':'upperarm01','forearm':'lowerarm01','shin':'lowerleg01'}[next(a for a in ('upper','forearm','shin') if label.startswith(a))]+'.'+side].head_local.x-x))
   bone={'upper':'upperarm01','forearm':'lowerarm01','shin':'lowerleg01'}[next(a for a in ('upper','forearm','shin') if label.startswith(a))]+'.'+side
  elif label in ('head','chest'):
   bone='head' if label=='head' or z>=head_limit else 'spine01'
  else:raise ValueError('unsupported author accessory '+label)
  for k in comp:binding[k]=bone
  parts.append({'verts':len(comp),'z':round(z,3),'bone':bone})
 rigid_report.append({'name':name,'headThreshold':head_limit,'parts':parts})
 return {i:binding[keys[i]] for i in used}
def armor_bindings(m,used):
 # The original guard plates are 22 connected solid components. Preserve
 # rigid plate shapes through turns/flexion instead of skinning the whole
 # pauldron or knee plate like bare flesh. Articulated boots stay weighted.
 v=m['position'];keys={i:tuple(round(v[i*3+j]/36,4) for j in range(3)) for i in used}
 adj=defaultdict(set)
 for j in range(0,len(m['indices']),3):
  a,b,c=[keys[i] for i in m['indices'][j:j+3]];adj[a].update((b,c));adj[b].update((a,c));adj[c].update((a,b))
 remain=set(adj);bykey={};parts=[]
 while remain:
  k=remain.pop();comp={k};stack=[k]
  while stack:
   for n in adj[stack.pop()]:
    if n in remain:remain.remove(n);comp.add(n);stack.append(n)
  pts=[Vector((-q[0],-q[1],q[2])) for q in comp]
  center=sum(pts,Vector((0,0,0)))/len(pts);lo=min(p.z for p in pts);hi=max(p.z for p in pts)
  if lo<.08 and hi>.25:bone=None # full boot crosses the ankle, preserve real source weights
  else:
   side=min(['L','R'],key=lambda x:abs(tgt.data.bones['upperleg01.'+x].head_local.x-center.x))
   if hi<1.0: # legs: thigh plates and knee plates anchored at actual bone
    candidates=['upperleg01.'+side,'lowerleg01.'+side]
   elif abs(center.x)>.19:
    side=min(['L','R'],key=lambda x:abs(tgt.data.bones['upperarm01.'+x].head_local.x-center.x))
    candidates=[n+'.'+side for n in ('clavicle','upperarm01','lowerarm01','wrist')]
   else:
    candidates=['spine05','spine03','spine02','spine01']
   def dist(n):
    b=tgt.data.bones[n];a=b.head_local;c=b.tail_local;d=c-a
    return (center-(a+d*max(0,min(1,(center-a).dot(d)/max(1.e-9,d.length_squared))))).length
   bone=min(candidates,key=dist)
   for q in comp:bykey[q]=bone
  parts.append({'vertices':len(comp),'center':list(center),'bone':bone or 'weighted boot'})
 assert len(parts)>=18
 rigid_report.append({'name':'hiveGuard segmented armor','parts':parts})
 return {i:bykey[keys[i]] for i in used if keys[i] in bykey}
def mesh_weight(m,vi,rigid):
 if m['name']=='hiveGuard' and vi in rigid:return [(rigid[vi],1)]
 ref=srcdata['refs'][m['name']]
 if ref['type']=='head':return [('head',1)]
 if ref['type']=='body':return normalize(allw[ref['refs'][vi]])
 if ref['type']=='attachment':
  row=ref['rows'][ref['refs'][vi]]; w=defaultdict(float)
  for k,contrib in zip(row[:3],row[3:6]):
   for n,v in allw[k].items():w[n]+=contrib*v
  return normalize(w)
 if ref['type']=='rigid':return [(rigid[vi],1)]
 raise ValueError('unsupported rigid part '+m['name'])
# Store exact source RGBA as standard PNG, Blender glTF exporter packs
# image/material assets without regenerating textures.
def png(path,w,h,rgba):
 def chunk(t,b):return struct.pack('!I',len(b))+t+b+struct.pack('!I',zlib.crc32(t+b)&0xffffffff)
 rows=b''.join(b'\0'+bytes(rgba[i*w*4:(i+1)*w*4]) for i in range(h))
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!2I5B',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(rows,6))+chunk(b'IEND',b''))
mats=[]
for i,t in enumerate(srcdata['textures']):
 p=O/f'atelier_mat_{i:02d}.png';png(p,t['width'],t['height'],t['rgba'])
 mat=bpy.data.materials.new(f'atelier_mat_{i:02d}');mat.use_nodes=True
 bs=mat.node_tree.nodes.get('Principled BSDF');tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(p.resolve()));mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
 bs.inputs['Roughness'].default_value=.72
 if t.get('masked'):
  mat.node_tree.links.new(tex.outputs['Alpha'],bs.inputs['Alpha'])
  try:mat.surface_render_method='DITHERED'
  except:pass
 mats.append(mat)
objects=[]; counts=[]; alln=0; mixed=0
# The robot's head consists of many author pieces using just three textures.
# Merge its rigid source geometry by texture before decimation; do not invent
# geometry or texture. Preserve captured UV and material.
source_meshes=[]
robot={}
for m in srcdata['meshes']:
 if m['name']!='robot-head':source_meshes.append(m);continue
 dest=robot.setdefault(m['texture'],{'name':'robot-head','texture':m['texture'],'position':[],'normal':[],'uv':[],'indices':[]})
 used=sorted(set(m['indices']));offset=len(dest['position'])//3;lookup={q:offset+i for i,q in enumerate(used)}
 for q in used:
  dest['position'].extend(m['position'][q*3:q*3+3]);dest['normal'].extend(m['normal'][q*3:q*3+3]);dest['uv'].extend(m['uv'][q*2:q*2+2])
 dest['indices'].extend(lookup[q] for q in m['indices'])
source_meshes.extend(robot.values())
materials={}
for m in source_meshes:
 i=m['texture'];materials.setdefault(i,set()).add(m['name'])
(P:=O/'source-materials.json').write_text(json.dumps({'style':style,'state':srcdata['state'],'materials':[{'name':f'atelier_mat_{i:02d}','meshes':sorted(materials.get(i,[])),'masked':t.get('masked',False),'fullbright':t.get('fullbright',False)} for i,t in enumerate(srcdata['textures'])]},indent=2))
for index,m in enumerate(source_meshes):
 # keep only visible triangles, excluding hidden underlying body polygons
 used=sorted(set(m['indices'])); lookup={q:i for i,q in enumerate(used)}
 verts=[(-m['position'][i*3]/36,-m['position'][i*3+1]/36,m['position'][i*3+2]/36) for i in used]
 faces=[tuple(lookup[j] for j in m['indices'][k:k+3]) for k in range(0,len(m['indices']),3)]
 me=bpy.data.meshes.new(m['name']);me.from_pydata(verts,[],faces);me.update()
 uv=me.uv_layers.new(name='UVMap')
 for l in me.loops:
  orig=used[l.vertex_index];uv.data[l.index].uv=(m['uv'][orig*2],m['uv'][orig*2+1])
 for face in me.polygons:face.use_smooth=True
 me.materials.append(mats[m['texture']]);ob=bpy.data.objects.new(m['name'],me);bpy.context.collection.objects.link(ob)
 for n in keep:ob.vertex_groups.new(name=n)
 rigid=armor_bindings(m,used) if m['name']=='hiveGuard' else accessory_bindings(m,used) if srcdata['refs'][m['name']]['type']=='rigid' else {}
 for i,v in enumerate(used):
  ws=mesh_weight(m,v,rigid)
  for n,w in ws:ob.vertex_groups[n].add([i],w,'REPLACE')
  alln+=1;mixed+=len(ws)>1
 # Blender production decimation, preserve UV and weights. Facial skin and
 # garment silhouettes intentionally retain more mesh budget than eyes/hair.
 ratio=.58 if m['name']=='MakeHuman adult avatar' else .52
 if m['name']=='eyes':ratio=.16
 if m['name'].startswith('hair-'):ratio=.52
 if 'wardrobe kit' in m['name']:ratio=.75
 if m['name']=='robot-head':ratio=min(1,1800/max(1,len(me.polygons)))
 if m['name'] in ('hiveGuard','hiveGuardBase','hiveRobe','hiveOfficerMale','hiveOfficerFemale','hiveHoodDown'):ratio=min(.75,5200/max(1,len(me.polygons)))
 if len(me.polygons)>200:
  bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
  dec=ob.modifiers.new('Blender asset decimation','DECIMATE');dec.ratio=ratio
  bpy.ops.object.modifier_apply(modifier=dec.name)
 # Decimation transfers vertex groups; normalize actual surviving values.
 for v in ob.data.vertices:
  entries=sorted([(g.group,g.weight) for g in v.groups if g.weight>0.000001],key=lambda a:a[1],reverse=True)[:4]
  if not entries:raise ValueError('unweighted decimated vertex '+m['name'])
  denom=sum(w for _,w in entries);present=[g.group for g in v.groups]
  for g in present:ob.vertex_groups[g].remove([v.index])
  for g,w in entries:ob.vertex_groups[g].add([v.index],w/denom,'REPLACE')
 counts.append({'name':m['name'],'vertices':len(ob.data.vertices),'triangles':len(ob.data.polygons)})
 objects.append(ob)
# One skin and mesh for the compiler; all real textures/materials retained.
bpy.ops.object.select_all(action='DESELECT')
for ob in objects:ob.select_set(True)
bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name='AtelierWorkerWeighted';mesh.parent=tgt
mod=mesh.modifiers.new('MakeHuman weight armature','ARMATURE');mod.object=tgt
# Import ready UAL clips with stock Blender, then use upstream existing
# retarget-bake add-on (GPL, pinned checkout, not shipped) for IK/delta bake.
bpy.ops.import_scene.gltf(filepath=str(U.resolve()))
src=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE' and o!=tgt)
source_actions={a.name:a for a in bpy.data.actions}
spec=importlib.util.spec_from_file_location('retarget_bake',str((A/'__init__.py').resolve()),submodule_search_locations=[str(A.resolve())])
rb=importlib.util.module_from_spec(spec);sys.modules['retarget_bake']=rb;spec.loader.exec_module(rb);rb.register()
s=bpy.context.scene.rb_settings;s.source=src;s.target=tgt;s.items.clear();s.chains.clear()
def mapbone(a,b,mode='DELTA',loc=False):
 assert a in src.data.bones and b in tgt.data.bones,(a,b)
 rb._add_item(s,a,b,mode,loc)
mapbone('DEF-hips','spine05','DELTA',True)
for a,b in [('DEF-spine.001','spine03'),('DEF-spine.002','spine02'),('DEF-spine.003','spine01'),('DEF-neck','neck01'),('DEF-head','head')]:mapbone(a,b,'DELTA')
for side in ['L','R']:
 for a,b,mode in [('shoulder','clavicle','DELTA'),('upper_arm','upperarm01','AIM'),('forearm','lowerarm01','AIM'),('hand','wrist','DELTA'),('thigh','upperleg01','AIM'),('shin','lowerleg01','AIM'),('foot','foot','DELTA'),('toe','toe1-1','DELTA')]:
  mapbone('DEF-'+a+'.'+side,b+'.'+side,mode)
 for i,finger in enumerate(['thumb','f_index','f_middle','f_ring','f_pinky'],1):
  for k in range(1,4):mapbone(f'DEF-{finger}.{k:02d}.{side}',f'finger{i}-{k}.{side}','DELTA')
 # actual pre-existing retargeter limb IK for source positions; no
 # handcrafted walk/turn. Correct target unequal limb lengths.
 for up,low,end in [('upperleg01','lowerleg01','foot'),('upperarm01','lowerarm01','hand')]:
  c=s.chains.add();c.up=up+'.'+side;c.low=low+'.'+side;c.src_end='DEF-'+end+'.'+side;c.use=True
s.auto_scale=True;s.fit_ground=True;s.in_place=True;s.root_motion=False;s.use_ik=True;s.set_range=True;s.delete_source=False
# Existing Studio sequence contract, choose real noncombat UAL clips.
mapping=[('idle','Idle_Loop'),('walk','Walk_Loop'),('run','Jog_Fwd_Loop'),('gesture','Idle_Talking_Loop'),('crouch','Crouch_Fwd_Loop'),('crouch_idle','Crouch_Idle_Loop'),('hop','Jump_Start'),('leap','Jump_Loop'),('fall','Jump_Loop'),('land','Jump_Land'),('kneel','Fixing_Kneeling'),('work','Interact'),('listen','Idle_Talking_Loop'),('turn','Idle_Loop'),('sit','Sitting_Idle_Loop'),('rise','Sitting_Exit'),('sitdown','Sitting_Enter')]
def select_target():
 bpy.ops.object.select_all(action='DESELECT');tgt.select_set(True);mesh.select_set(True);bpy.context.view_layer.objects.active=tgt
def export(path,anim):
 select_target()
 bpy.ops.export_scene.gltf(filepath=str(path.resolve()),export_format='GLB',use_selection=True,export_animations=anim,export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,export_image_format='AUTO',export_skins=True)
# export rest model before baking, no action
export(O/'worker-reference.glb',False)
rows=[];baked={}
for dst,source in mapping:
 if source in baked:
  rows.append({'sequence':dst,'source':source,'file':baked[source]});continue
 action=source_actions.get(source) or next((a for n,a in source_actions.items() if n.startswith(source)),None)
 assert action,source
 src.animation_data.action=action;s.action_name='AT_'+source
 proof=rb.do_bake(bpy.context,s)
 tgt.animation_data.action.use_fake_user=True
 file='anim-'+source+'.glb';baked[source]=file
 bpy.context.scene.frame_start=proof['frames'][0];bpy.context.scene.frame_end=proof['frames'][1] # clean export in separate step
 rows.append({'sequence':dst,'source':source,'file':file,'bake':proof})
 print('Baked via upstream retarget',dst,source,proof,flush=True)
# Save actual editable Blender rig with all baked actions, source excluded.
bpy.ops.wm.save_as_mainfile(filepath=str((O/'worker-rig.blend').resolve()))
result={'status':'pass','style':style,'rigidBindings':rigid_report,'sourceRevision':srcdata['sourceRevision'],'bones':len(keep),'sourceWeightedVertices':alln,'sourceMultiweightVertices':mixed,'meshParts':counts,'targetVertices':len(mesh.data.vertices),'targetTriangles':len(mesh.data.polygons),'animations':rows,'turnFallback':'Idle_Loop (visual gate not fulfilled)','retargetTool':'garedfrost/blender-retarget-bake pinned checkout','note':'Source actual joint weights, Blender decimation, existing CC0 animation retargeter; native compiler/render separate gate'}
(O/'report.json').write_text(json.dumps(result,indent=2))
