"""Import a pinned MIT Rocketbox role candidate without altering
its authored topology or skin weights. This is an asset review gate, not a
native actor replacement. Run with Blender in background; requires only the
FBX and original color maps listed in source.json.
"""
import bpy,sys,pathlib,json,hashlib,struct,math
from mathutils import Vector
source,output=map(pathlib.Path,sys.argv[sys.argv.index('--')+1:])
output.mkdir(parents=True,exist_ok=True)
manifest=json.loads((source/'source.json').read_text());assert manifest['revision']=='0943055db6ec570bcef9f2c8b41c9e5467c808f9' and manifest['license']=='MIT'
for item in manifest['files']:
 path=source/pathlib.Path(item['path']).name
 assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256'],path
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str((source/(manifest['role']+'.fbx')).resolve()),automatic_bone_orientation=True)
arm=next(x for x in bpy.context.scene.objects if x.type=='ARMATURE')
meshes=[x for x in bpy.context.scene.objects if x.type=='MESH']
assert len(meshes)==1,'candidate must have one authored surface; multi-mesh role needs a separate review'
arm.animation_data_clear()
mesh=meshes[0];assert any(x.type=='ARMATURE' and x.object==arm for x in mesh.modifiers)
# Normalize FBX centimetres and Biped orientation on the actual armature,
# while retaining mesh world coordinates. The retargeter's world-delta
# solver requires an identity scale.
def world_vertices():
 bpy.context.view_layer.update()
 evaluated=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return [evaluated.matrix_world@v.co for v in evaluated.data.vertices]
before=world_vertices();world=mesh.matrix_world.copy()
bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);bpy.context.view_layer.objects.active=arm
bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
mesh.matrix_world=world
after=world_vertices()
max_error=max((a-b).length for a,b in zip(before,after))
assert max_error<.0001, max_error
assert all(abs(v-1)<1e-5 for v in arm.scale)

materials=[]
for mat in mesh.data.materials:
 path=source/(mat.name+'_color.tga')
 if not path.exists():
  # The Chef uses f110_A_head -> f110_head_color_a, verified source atlas.
  import re
  alt=re.fullmatch(r'(.+)_([A-Za-z])_head',mat.name)
  if alt:path=source/(alt[1]+'_head_color_'+alt[2].lower()+'.tga')
 assert path.exists(),path
 img=bpy.data.images.load(str(path.resolve()),check_existing=True)
 # Native actor conversion will downsample and use the masked opacity layer.
 # This interchange keeps the full original maps and alpha intact.
 img.pack()
 mat.use_nodes=True
 nodes=mat.node_tree.nodes;nodes.clear()
 tex=nodes.new('ShaderNodeTexImage');tex.image=img
 shader=nodes.new('ShaderNodeBsdfPrincipled');shader.inputs['Roughness'].default_value=.72
 surface=nodes.new('ShaderNodeOutputMaterial')
 mat.node_tree.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
 if mat.name.endswith('_opacity'):
  mat.node_tree.links.new(tex.outputs['Alpha'],shader.inputs['Alpha'])
 mat.node_tree.links.new(shader.outputs['BSDF'],surface.inputs['Surface'])
 materials.append(dict(name=mat.name,source=path.name,width=img.size[0],height=img.size[1],alpha=mat.name.endswith('_opacity')))
mesh.data.calc_loop_triangles()
names={b.name for b in arm.data.bones}
weight_counts=[sum(g.weight>1e-5 and mesh.vertex_groups[g.group].name in names for g in v.groups) for v in mesh.data.vertices]
assert min(weight_counts)>0,'unbound vertices'
corners=[mesh.matrix_world@Vector(c) for c in mesh.bound_box]
height=max(c.z for c in corners)-min(c.z for c in corners);assert 1.5<height<2.1
bpy.ops.wm.save_as_mainfile(filepath=str((output/'worker-source.blend').resolve()))
p=output/'worker-source.glb'
bpy.ops.export_scene.gltf(filepath=str(p.resolve()),export_format='GLB',export_animations=False,export_skins=True)
raw=p.read_bytes();j=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
assert len(j['skins'])==1 and len(j['meshes'])==1
report=dict(status='source-import-pass',role=manifest['role'],source=manifest['revision'],originalTopology=True,bindWorldMaxErrorMeters=max_error,meshCount=len(meshes),vertices=len(mesh.data.vertices),triangles=len(mesh.data.loop_triangles),bones=len(arm.data.bones),skinnedVertices=len(weight_counts),multiweightVertices=sum(n>1 for n in weight_counts),heightMeters=height,materials=materials,glbSha256=hashlib.sha256(raw).hexdigest(),nativeStatus='pending',visualStatus='pending')
(output/'import-report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
