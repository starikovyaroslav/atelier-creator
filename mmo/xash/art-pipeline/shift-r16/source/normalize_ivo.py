"""Restore exact MIT Construction_Male_04 source through Blender. Existing V56
palette bytes used for the unchanged visual role; no new wardrobe or identity."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Matrix
p=Path('.').resolve();out=p/'clerk-native';out.mkdir(exist_ok=True);bpy.ops.wm.open_mainfile(filepath=str(p/'source-import/worker-source.blend'))
t=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');m=next(o for o in bpy.context.scene.objects if o.type=='MESH');t.animation_data_clear()
for b in t.pose.bones:b.matrix_basis=Matrix.Identity(4)
def evalverts():
 bpy.context.view_layer.update();e=m.evaluated_get(bpy.context.evaluated_depsgraph_get());return [e.matrix_world@v.co for v in e.data.vertices]
before=evalverts();mw=m.matrix_world.copy();bpy.ops.object.select_all(action='DESELECT');t.select_set(True);bpy.context.view_layer.objects.active=t;bpy.ops.object.transform_apply(location=True,rotation=False,scale=False);m.matrix_world=mw
bpy.ops.object.select_all(action='DESELECT');m.select_set(True);bpy.context.view_layer.objects.active=m;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
assert 'Bip01 Footsteps' not in m.vertex_groups
bpy.ops.object.select_all(action='DESELECT');t.select_set(True);bpy.context.view_layer.objects.active=t;bpy.ops.object.mode_set(mode='EDIT');ctl=t.data.edit_bones.get('Bip01 Footsteps')
if ctl:assert not ctl.children;t.data.edit_bones.remove(ctl)
bpy.ops.object.mode_set(mode='OBJECT');err=max((a-b).length for a,b in zip(before,evalverts()));assert err<.00015,err;assert len(t.data.bones)==80
meta=[]
for mat in m.data.materials:
 n=mat.name;assert n in ('m103_tools','m103_body','m103_head','m103_helmet');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();tex=nt.nodes.new('ShaderNodeTexImage');img=bpy.data.images.load(str((p/'native'/(n+'.png')).resolve()),check_existing=False);img.name=n;img.pack();tex.image=img;bs=nt.nodes.new('ShaderNodeBsdfPrincipled');bs.inputs['Roughness'].default_value=.82;nt.links.new(tex.outputs['Color'],bs.inputs['Base Color']);surf=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(bs.outputs['BSDF'],surf.inputs['Surface']);meta.append(dict(name=n,texture=n+'.png',masked=False,packed=True))
bpy.ops.object.select_all(action='DESELECT');t.select_set(True);m.select_set(True);bpy.context.view_layer.objects.active=t;bpy.ops.export_scene.gltf(filepath=str((out/'worker-reference.glb').resolve()),export_format='GLB',use_selection=True,export_animations=False,export_skins=True);bpy.ops.wm.save_as_mainfile(filepath=str(out/'worker-rig.blend'));m.data.calc_loop_triangles()
(out/'source-materials.json').write_text(json.dumps(dict(materials=meta,bindNormalizationErrorMeters=err,originalTopologyRetained=True,heightMeters=max(a.z for a in before)-min(a.z for a in before),blenderVersion=bpy.app.version_string),indent=2));print('Ivo source normalized',len(m.data.vertices),len(m.data.loop_triangles),err)
