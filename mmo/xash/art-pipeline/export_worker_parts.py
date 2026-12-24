"""Export actual rig as independently bounded Studio body parts.
Blender's original mesh/weight decimation, existing retarget action GLBs unchanged.
The native engine has per-submodel vertex limits and a separate WASM memory envelope.
"""
import bpy,sys,pathlib,json
P=pathlib.Path(sys.argv[-1]);O=P/'parts';O.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str((P/'worker-rig.blend').resolve()))
t=bpy.data.objects['AtelierWorkerRig'];m=bpy.data.objects['AtelierWorkerWeighted']
for ob in list(bpy.context.scene.objects):
 if ob not in (t,m):bpy.data.objects.remove(ob,do_unlink=True)
t.animation_data_clear()
for img in bpy.data.images:
 if img.size[0]>256 or img.size[1]>256:
  w,h=img.size;factor=min(256/w,256/h);img.scale(round(w*factor),round(h*factor))
  img.pack()
bpy.ops.object.select_all(action='DESELECT');m.select_set(True);bpy.context.view_layer.objects.active=m
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.separate(type='MATERIAL');bpy.ops.object.mode_set(mode='OBJECT')
parts=[] 
for j,mesh in enumerate(sorted([x for x in bpy.context.scene.objects if x.type=='MESH'],key=lambda x:x.name)):
 bpy.ops.object.select_all(action='DESELECT');mesh.select_set(True);bpy.context.view_layer.objects.active=mesh
 # Keep silhouette and UVs, avoid exceeding native per-part resource budget.
 if len(mesh.data.polygons)>2500:
  dec=mesh.modifiers.new('Bounded Studio mesh','DECIMATE');dec.ratio=2500/len(mesh.data.polygons);bpy.ops.object.modifier_apply(modifier=dec.name)
 # The original mask must stay associated with each part.
 for slot in reversed(range(len(mesh.material_slots))):
  if not any(p.material_index==slot for p in mesh.data.polygons):
   mesh.active_material_index=slot;bpy.ops.object.material_slot_remove()
 for v in mesh.data.vertices:
  es=sorted([(g.group,g.weight) for g in v.groups if g.weight>1e-6],key=lambda x:x[1],reverse=True)[:4]
  assert es
  old=[g.group for g in v.groups]
  for k in old:mesh.vertex_groups[k].remove([v.index])
  total=sum(x[1] for x in es)
  for k,x in es:mesh.vertex_groups[k].add([v.index],x/total,'REPLACE')
 t.select_set(True);bpy.context.view_layer.objects.active=t
 f=O/f'body-{j}.glb'
 bpy.ops.export_scene.gltf(filepath=str(f.resolve()),export_format='GLB',use_selection=True,export_animations=False,export_skins=True,export_image_format='AUTO')
 parts.append({'file':str(f.relative_to(P)),'vertices':len(mesh.data.vertices),'triangles':len(mesh.data.polygons)})
print(parts)
(P/'parts-report.json').write_text(json.dumps(parts,indent=2))
