"""Use actual CC0 Poly Haven props, Blender native import/UV-aware decimation,
with a single rigid Studio bone for independent static renderer slots.
No new procedural substitute mesh. Separate from production map until QA."""
import bpy,sys,json,pathlib,hashlib
from mathutils import Vector
R,O=map(pathlib.Path,sys.argv[-2:]);O.mkdir(parents=True,exist_ok=True)
PARTS=[
 ('ph_gate','large_iron_gate',None,5200,False),
 ('ph_cabinet','GothicCabinet_01',None,3300,False),
 ('ph_hanging','caged_hanging_light',None,2800,False),
 ('ph_sconce','industrial_caged_sconce',['industrial_caged_sconce_c'],2500,True),
 ('ph_pipe','modular_industrial_pipes_01',['modular_industrial_pipes_01_pipe02'],850,True),
 ('ph_valve','modular_industrial_pipes_01',['modular_industrial_pipes_01_pipe08'],2000,True),
]
if '--extra' in sys.argv:
 PARTS=[
  ('ph_saint','gothic_statue',None,6500,False),
  ('ph_cart','industrial_storage_cart',None,4000,False),
  ('ph_barrel','barrel_03',None,2300,False),
 ]
if '--gallery' in sys.argv:
 PARTS=[
  ('ph_toolchest','metal_tool_chest',None,3500,False),
  ('ph_commode','GothicCommode_01',None,3500,False),
 ]
rows=[]
for id,asset,names,budget,recenter in PARTS:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 root=R/asset;prov=json.loads((root/'provenance.json').read_text());assert prov['license']=='CC0'
 for e in prov['files']:
  b=(root/e['file']).read_bytes();assert len(b)==e['bytes'] and hashlib.sha256(b).hexdigest()==e['sha256']
 bpy.ops.import_scene.gltf(filepath=str((root/(asset+'_1k.gltf')).resolve()))
 meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and (names is None or o.name in names)]
 assert meshes and (names is None or len(meshes)==len(names))
 for ob in list(bpy.context.scene.objects):
  if ob not in meshes:bpy.data.objects.remove(ob,do_unlink=True)
 # Use actual GLTF geometry and UVs. For source modular overview, select
 # real single source part and remove only its catalog display offset.
 if recenter:
  assert len(meshes)==1
  meshes[0].location=(0,0,0)
 bpy.ops.object.select_all(action='DESELECT')
 for o in meshes:o.select_set(True)
 bpy.context.view_layer.objects.active=meshes[0];bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);bpy.ops.object.join()
 mesh=bpy.context.object;mesh.name=id
 old=sum(max(0,len(p.vertices)-2) for p in mesh.data.polygons)
 if old>budget:
  d=mesh.modifiers.new('Source UV preserving optimization','DECIMATE');d.ratio=budget/old;bpy.ops.object.modifier_apply(modifier=d.name)
 for image in bpy.data.images:
  if image.size[0]>512 or image.size[1]>512:
   w,h=image.size;f=min(512/w,512/h);image.scale(max(1,round(w*f)),max(1,round(h*f)));image.pack()
 # Studio uses a single rigid bind for static objects, not character motion.
 arm=bpy.data.armatures.new('PropBind');rig=bpy.data.objects.new('PropBind',arm);bpy.context.collection.objects.link(rig)
 bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
 bone=arm.edit_bones.new('root');bone.head=(0,0,0);bone.tail=(0,0,.2);bpy.ops.object.mode_set(mode='OBJECT')
 vg=mesh.vertex_groups.new(name='root');vg.add(list(range(len(mesh.data.vertices))),1,'REPLACE');mesh.parent=rig
 mod=mesh.modifiers.new('Static rigid bind','ARMATURE');mod.object=rig
 mesh.select_set(True);d=O/id;d.mkdir(exist_ok=True);ref=d/'ref.glb'
 bpy.ops.export_scene.gltf(filepath=str(ref.resolve()),export_format='GLB',use_selection=True,export_animations=False,export_skins=True,export_image_format='AUTO')
 pb=rig.pose.bones['root'];pb.rotation_mode='QUATERNION';s=bpy.context.scene;s.frame_start=1;s.frame_end=2
 for f in [1,2]:
  s.frame_set(f);pb.rotation_quaternion=(1,0,0,0);pb.keyframe_insert('rotation_quaternion',frame=f)
 bpy.ops.export_scene.gltf(filepath=str((d/'idle.glb').resolve()),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,export_skins=True,export_image_format='AUTO')
 coords=[v.co for v in mesh.data.vertices];bounds=[[min(v[i] for v in coords) for i in range(3)],[max(v[i] for v in coords) for i in range(3)]]
 rows.append({'id':id,'asset':asset,'source':prov['source'],'license':'CC0','sourceFiles':prov['files'],'vertices':len(mesh.data.vertices),'triangles':sum(max(0,len(p.vertices)-2) for p in mesh.data.polygons),'sourceTriangles':old,'boundsBlenderMeters':bounds,'selectedNodes':names})
 print('Actual source prop',id,rows[-1]['triangles'],bounds,flush=True)
(O/'props-export.json').write_text(json.dumps(rows,indent=2))
