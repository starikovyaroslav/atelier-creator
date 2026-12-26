"""Bounded original work-trouser cloth seam change in Blender, calibrated from
exact native posed intersection rows. No body anatomy/head/hand/bone edits."""
import bpy,json,math
from pathlib import Path
from mathutils import Matrix
p=Path('.').resolve();o=p/'clerk-native';bpy.ops.wm.open_mainfile(filepath=str(o/'worker-rig.blend'));m=next(x for x in bpy.context.scene.objects if x.type=='MESH');t=next(x for x in bpy.context.scene.objects if x.type=='ARMATURE');coords=[v.co.copy() for v in m.data.vertices];weights=[[(g.group,g.weight) for g in v.groups] for v in m.data.vertices];n=[g.name for g in m.vertex_groups];body=next(i for i,x in enumerate(m.data.materials) if x.name=='m103_body');allowed={i for x in m.data.polygons if x.material_index==body for i in x.vertices};protected={i for x in m.data.polygons if x.material_index!=body for i in x.vertices}
def smooth(a,b,x):q=max(0,min(1,(x-a)/(b-a)));return q*q*(3-2*q)
rows=[]
for v in m.data.vertices:
 if v.index not in allowed or v.index in protected:continue
 x,y,z=coords[v.index];lw=sum(w for i,w in weights[v.index] if n[i].startswith('Bip01 L ') and ('Thigh' in n[i] or 'Calf' in n[i]));rw=sum(w for i,w in weights[v.index] if n[i].startswith('Bip01 R ') and ('Thigh' in n[i] or 'Calf' in n[i]));factor=smooth(.61,.70,z)*(1-smooth(.79,.86,z))*(1-smooth(.035,.085,abs(x)))*smooth(.28,.60,abs(lw-rw));dx=math.copysign(.018*factor,lw-rw)
 if abs(dx)<1e-7:continue
 v.co.x+=dx;rows.append(dict(vertex=v.index,sourcePosition=list(coords[v.index]),deltaX=dx,leftWeight=lw,rightWeight=rw));assert .61<z<.86 and abs(x)<.085
assert 0<len(rows)<100;assert all(tuple(g.weight for g in v.groups)==tuple(w for _,w in weights[v.index]) for v in m.data.vertices);m.data.update();bpy.ops.object.select_all(action='DESELECT');m.select_set(True);t.select_set(True);bpy.context.view_layer.objects.active=t;bpy.ops.export_scene.gltf(filepath=str(o/'worker-reference.glb'),export_format='GLB',use_selection=True,export_animations=False,export_skins=True);bpy.ops.wm.save_as_mainfile(filepath=str(o/'worker-rig.blend'))
(o/'trousers-fit.proof.json').write_text(json.dumps(dict(status='Blender-authored-inner-trouser-seam-only',modifiedVerts=len(rows),maximumDisplacementM=max(abs(x['deltaX']) for x in rows),exactOtherAnatomy=True,exactWeights=True,rows=rows),indent=2));print(len(rows),max(abs(x['deltaX']) for x in rows))
