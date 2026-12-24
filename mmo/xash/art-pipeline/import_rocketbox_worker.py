"""Import the pinned MIT Rocketbox respirator-suit candidate without altering
its authored topology or skin weights. This is an asset review gate, not a
native actor replacement. Run with Blender in background; requires only the
FBX and original color maps listed in rocketbox-worker.provenance.json.
"""
import bpy,sys,pathlib,json,hashlib,struct,math
from mathutils import Vector
source,output=map(pathlib.Path,sys.argv[sys.argv.index('--')+1:])
output.mkdir(parents=True,exist_ok=True)
manifest=json.loads((pathlib.Path(__file__).parent/'rocketbox-worker.provenance.json').read_text())
for item in manifest['files']:
 path=source/pathlib.Path(item['path']).name
 assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256'],path
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str((source/'Fire_Male_04.fbx').resolve()))
arm=next(x for x in bpy.context.scene.objects if x.type=='ARMATURE')
meshes=[x for x in bpy.context.scene.objects if x.type=='MESH']
assert len(meshes)==1,'candidate must have one authored surface'
mesh=meshes[0];assert any(x.type=='ARMATURE' and x.object==arm for x in mesh.modifiers)
materials=[]
for mat in mesh.data.materials:
 path=source/(mat.name+'_color.tga')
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
p=output/'worker-source.glb'
bpy.ops.export_scene.gltf(filepath=str(p.resolve()),export_format='GLB',export_animations=False,export_skins=True)
raw=p.read_bytes();j=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
assert len(j['skins'])==1 and len(j['meshes'])==1
report=dict(status='source-import-pass',source=manifest['revision'],originalTopology=True,meshCount=len(meshes),vertices=len(mesh.data.vertices),triangles=len(mesh.data.loop_triangles),bones=len(arm.data.bones),skinnedVertices=len(weight_counts),multiweightVertices=sum(n>1 for n in weight_counts),heightMeters=height,materials=materials,glbSha256=hashlib.sha256(raw).hexdigest(),nativeStatus='pending',visualStatus='pending')
(output/'import-report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
