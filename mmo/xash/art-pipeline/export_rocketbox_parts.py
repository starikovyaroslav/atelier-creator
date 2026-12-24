"""Separate authored connected surface by original material for native Studio limits.
No weight, vertex positions or UV edits; reject triangle loss."""
import bpy,sys,pathlib,json
from mathutils import Matrix
P=pathlib.Path(sys.argv[-1]);O=P/'parts';O.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str((P/'worker-rig.blend').resolve()))
t=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
m=next(o for o in bpy.context.scene.objects if o.type=='MESH')
t.animation_data_clear()
for b in t.pose.bones:b.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update();m.data.calc_loop_triangles();total=len(m.data.loop_triangles)
bpy.ops.object.select_all(action='DESELECT');m.select_set(True);bpy.context.view_layer.objects.active=m
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.separate(type='MATERIAL');bpy.ops.object.mode_set(mode='OBJECT')
rows=[]
for o in sorted([x for x in bpy.context.scene.objects if x.type=='MESH'],key=lambda x:x.name):
 o.data.calc_loop_triangles()
 used={p.material_index for p in o.data.polygons};assert len(used)==1
 name=o.material_slots[used.pop()].material.name
 assert len(o.data.vertices)<4096
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);t.select_set(True);bpy.context.view_layer.objects.active=t
 p=O/(name+'.glb')
 bpy.ops.export_scene.gltf(filepath=str(p.resolve()),export_format='GLB',use_selection=True,export_animations=False,export_skins=True)
 rows.append(dict(file=p.relative_to(P).as_posix(),material=name,vertices=len(o.data.vertices),triangles=len(o.data.loop_triangles)))
assert total==sum(x['triangles'] for x in rows)
(P/'parts-report.json').write_text(json.dumps(rows,indent=2)+'\n')
print(rows)
