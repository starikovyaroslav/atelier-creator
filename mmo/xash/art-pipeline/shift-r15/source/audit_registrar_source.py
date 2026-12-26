import bpy,sys,json,hashlib
from pathlib import Path
p=Path(sys.argv[sys.argv.index('--')+1]);bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(p/'Business_Male_01.fbx'))
rows=[];rigs=[]
for ob in bpy.context.scene.objects:
 if ob.type=='MESH':
  ob.data.calc_loop_triangles();w=[sum(g.weight for g in v.groups) for v in ob.data.vertices];ms=[]
  for i,m in enumerate(ob.data.materials):
   ts=[t for t in ob.data.loop_triangles if t.material_index==i];ms.append({'index':i,'name':m.name,'tris':len(ts),'images':[n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image] if m.use_nodes else []})
  vs=[ob.matrix_world@v.co for v in ob.data.vertices]
  rows.append({'name':ob.name,'verts':len(vs),'tris':len(ob.data.loop_triangles),'materials':ms,'uv':len(ob.data.uv_layers),'groups':len(ob.vertex_groups),'weightMinMax':[min(w),max(w)],'bounds':[[min(c[i] for c in vs),max(c[i] for c in vs)] for i in range(3)],'shapeKeys':len(ob.data.shape_keys.key_blocks) if ob.data.shape_keys else 0})
 elif ob.type=='ARMATURE':
  rigs.append({'name':ob.name,'bones':len(ob.data.bones),'boneNames':[b.name for b in ob.data.bones], 'objectScale':list(ob.scale),'objectRotation':list(ob.rotation_euler)})
proof={'status':'source-inspection-only','sourceSha256':hashlib.sha256((p/'Business_Male_01.fbx').read_bytes()).hexdigest(),'meshes':rows,'armatures':rigs}
(p/'source-audit.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof));bpy.ops.wm.save_as_mainfile(filepath=str(p/'registrar-original-import.blend'))
