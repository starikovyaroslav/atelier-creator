"""Preserve original role geometry and weights; normalize object translation and native material budget."""
import bpy,sys,pathlib,json
P=pathlib.Path('.').resolve();O=P/'worker-native'
bpy.ops.wm.open_mainfile(filepath=str(P/'source-import/worker-source.blend'))
t=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');m=next(o for o in bpy.context.scene.objects if o.type=='MESH')
from mathutils import Matrix

def verts():
 bpy.context.view_layer.update();e=m.evaluated_get(bpy.context.evaluated_depsgraph_get());return [e.matrix_world@v.co for v in e.data.vertices]
before=verts();mw=m.matrix_world.copy()
bpy.ops.object.select_all(action='DESELECT');t.select_set(True);bpy.context.view_layer.objects.active=t;bpy.ops.object.transform_apply(location=True,rotation=False,scale=False);m.matrix_world=mw
bpy.ops.object.select_all(action='DESELECT');m.select_set(True);bpy.context.view_layer.objects.active=m;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
assert 'Bip01 Footsteps' not in m.vertex_groups
bpy.ops.object.select_all(action='DESELECT');t.select_set(True);bpy.context.view_layer.objects.active=t;bpy.ops.object.mode_set(mode='EDIT');control=t.data.edit_bones.get('Bip01 Footsteps')
if control:assert not control.children;t.data.edit_bones.remove(control)
bpy.ops.object.mode_set(mode='OBJECT')
err=max((a-b).length for a,b in zip(before,verts()));assert err<.00015,err
meta=[]
for mat in m.data.materials:
 name=mat.name; source=O/(name+'-authored.png'); img=bpy.data.images.load(str(source),check_existing=False);img.name=name;w,h=img.size;f=min(1,512/max(w,h));img.scale(round(w*f),round(h*f));img.filepath_raw=str(O/(name+'.png'));img.file_format='PNG';img.save();img.pack();tex=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE');tex.image=img;[mat.node_tree.links.remove(link) for link in list(mat.node_tree.links) if link.to_socket.name=='Alpha'];meta.append(dict(name=name,masked=False,width=img.size[0],height=img.size[1]))
bpy.ops.object.select_all(action='DESELECT');t.select_set(True);m.select_set(True);bpy.context.view_layer.objects.active=t
bpy.ops.export_scene.gltf(filepath=str(O/'worker-reference.glb'),export_format='GLB',use_selection=True,export_animations=False,export_skins=True)
bpy.ops.wm.save_as_mainfile(filepath=str(O/'worker-rig.blend'))
(O/'source-materials.json').write_text(json.dumps(dict(materials=meta,bindNormalizationErrorMeters=err,originalTopology=True,heightMeters=max(a.z for a in before)-min(a.z for a in before)),indent=2))
