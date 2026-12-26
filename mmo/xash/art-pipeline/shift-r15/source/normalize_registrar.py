"""Blender-authored distinct VII registrar: exact licensed skin/body retained,
original surface materials and tiny geometry-fitted institutional tally plate.
All body/face/hair anatomy remains original; no mesh generation outside Blender.
"""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
p=Path('.').resolve();out=p/'clerk-native';bpy.ops.wm.open_mainfile(filepath=str(p/'source-import/worker-source.blend'))
t=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');m=next(o for o in bpy.context.scene.objects if o.type=='MESH');t.animation_data_clear()
for b in t.pose.bones:b.matrix_basis=Matrix.Identity(4)
def evalverts():
 bpy.context.view_layer.update();e=m.evaluated_get(bpy.context.evaluated_depsgraph_get());return [e.matrix_world@v.co for v in e.data.vertices]
before=evalverts();mw=m.matrix_world.copy()
bpy.ops.object.select_all(action='DESELECT');t.select_set(True);bpy.context.view_layer.objects.active=t;bpy.ops.object.transform_apply(location=True,rotation=False,scale=False);m.matrix_world=mw
bpy.ops.object.select_all(action='DESELECT');m.select_set(True);bpy.context.view_layer.objects.active=m;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
assert 'Bip01 Footsteps' not in m.vertex_groups
bpy.ops.object.select_all(action='DESELECT');t.select_set(True);bpy.context.view_layer.objects.active=t;bpy.ops.object.mode_set(mode='EDIT');ctl=t.data.edit_bones.get('Bip01 Footsteps')
if ctl:assert not ctl.children;t.data.edit_bones.remove(ctl)
bpy.ops.object.mode_set(mode='OBJECT')
err=max((a-b).length for a,b in zip(before,evalverts()));assert err<.00015,err
assert len(t.data.bones)==80 and len(m.data.vertices)==3925
metadata=[]
def material(mat,path,masked=False,normal=None):
 mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();tex=nt.nodes.new('ShaderNodeTexImage');img=bpy.data.images.load(str(path.resolve()),check_existing=False);img.name=mat.name
 w,h=img.size;scale=min(1,512/max(w,h));img.scale(round(w*scale),round(h*scale));img.filepath_raw=str(out/(mat.name+'.png'));img.file_format='PNG';img.save();img.pack();tex.image=img
 bs=nt.nodes.new('ShaderNodeBsdfPrincipled');bs.inputs['Roughness'].default_value=.75;nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
 if masked:nt.links.new(tex.outputs['Alpha'],bs.inputs['Alpha']);mat.surface_render_method='DITHERED'
 if normal:
  ni=bpy.data.images.load(str(normal.resolve()),check_existing=False);ni.name=mat.name+'_normal';ni.colorspace_settings.name='Non-Color';nw,nh=ni.size;ni.scale(round(nw*min(1,512/max(nw,nh))),round(nh*min(1,512/max(nw,nh))));ni.pack();nn=nt.nodes.new('ShaderNodeTexImage');nn.image=ni;nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.45;nt.links.new(nn.outputs['Color'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],bs.inputs['Normal'])
 surf=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(bs.outputs['BSDF'],surf.inputs['Surface']);metadata.append(dict(name=mat.name,texture=path.name,masked=masked,packed=True))
for mat in m.data.materials:
 n=mat.name;assert n in ('m005_body','m005_head','m005_opacity')
 src=out/('m005_body-authored.png' if n=='m005_body' else n+'-original.png');normal=p/'source'/(n+'_normal.tga');material(mat,src,n=='m005_opacity',normal if normal.exists() else None)
brass=bpy.data.materials.new('registrar_brass');material(brass,out/'registrar_brass.png')
# Exact source torso surface projection. Use bvh of original normalized
# vertices and barycentric skin weights; all authored plaque points lie
# <=12mm from underlying existing cloth. No floating or rigid accessory drift.
m.data.calc_loop_triangles();verts=[v.co.copy() for v in m.data.vertices];tris=[tuple(x.vertices) for x in m.data.loop_triangles];bvh=BVHTree.FromPolygons(verts,tris,all_triangles=True)
vg={g.index:g.name for g in m.vertex_groups};V=[];W=[];F=[];UV=[];fit=[]
def project(x,z,depth):
 start=Vector((x,-.65,z));hit,no,ix,d=bvh.ray_cast(start,Vector((0,1,0)),1.25)
 assert hit is not None,(x,z);tri=m.data.loop_triangles[ix];assert tri.material_index==0,(x,z,tri.material_index)
 A,B,C=[verts[i] for i in tri.vertices];u=B-A;v=C-A;q=hit-A;d00=u.dot(u);d01=u.dot(v);d11=v.dot(v);d20=q.dot(u);d21=q.dot(v);den=d00*d11-d01*d01;b=(d11*d20-d01*d21)/den;c=(d00*d21-d01*d20)/den;a=1-b-c
 assert min(a,b,c)>-.002
 weights={}
 for vi,k in zip(tri.vertices,[a,b,c]):
  for g in m.data.vertices[vi].groups:weights[vg[g.group]]=weights.get(vg[g.group],0)+max(0,k)*g.weight
 # native top 4 weights, normalize; source retains original all weights
 weights=sorted(weights.items(),key=lambda k:k[1],reverse=True)[:4];total=sum(q for _,q in weights);weights=[(n,q/total) for n,q in weights if q>1e-7]
 V.append((hit.x,hit.y-depth,hit.z));W.append(weights);UV.append(((x+.25)/.5,(z-1.1)/.5));fit.append({'pos':[x,z],'surface':list(hit),'depth':depth,'triangle':ix,'weights':weights})
 return len(V)-1
def plate(cx,cz,sx,sz,depth):
 corners=[(cx-sx/2,cz-sz/2),(cx+sx/2,cz-sz/2),(cx+sx/2,cz+sz/2),(cx-sx/2,cz+sz/2)]
 front=[project(x,z,depth) for x,z in corners];back=[project(x,z,.001) for x,z in corners]
 # Front faces: negative Y outward, CCW x,z.
 F.append(tuple(front));F.append(tuple(reversed(back)))
 for i in range(4):j=(i+1)%4;F.append((front[i],back[i],back[j],front[j]))
# Distinct official tally symbol (not copied franchise insignia), actual
# left chest, physically conforming. Small plate 8.7x4.8cm.
plate(-.119,1.373,.087,.048,.008)
for i,z in enumerate([1.36,1.373,1.386]):plate(-.119,z,.044,.005,.012)
mesh=bpy.data.meshes.new('VII registrar tally surface');mesh.from_pydata(V,[],F);mesh.update();ob=bpy.data.objects.new('Original VII tally plate',mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(brass);uv=mesh.uv_layers.new(name='UVMap')
for poly in mesh.polygons:
 for li in poly.loop_indices:uv.data[li].uv=UV[mesh.loops[li].vertex_index]
groups={}
for i,weights in enumerate(W):
 for n,w in weights:
  if n not in groups:groups[n]=ob.vertex_groups.new(name=n)
  groups[n].add([i],w,'REPLACE')
mod=ob.modifiers.new('Actual registrar rig','ARMATURE');mod.object=t
bpy.ops.object.select_all(action='DESELECT');m.select_set(True);ob.select_set(True);bpy.context.view_layer.objects.active=m;bpy.ops.object.join()
assert len(m.data.vertices)==3925+len(V);after=evalverts();origErr=max((a-b).length for a,b in zip(before,after[:3925]));assert origErr<.00015,origErr
m.data.calc_loop_triangles();assert len(m.data.loop_triangles)==7435+len(F)*2
bpy.ops.object.select_all(action='DESELECT');t.select_set(True);m.select_set(True);bpy.context.view_layer.objects.active=t
bpy.ops.export_scene.gltf(filepath=str((out/'worker-reference.glb').resolve()),export_format='GLB',use_selection=True,export_animations=False,export_skins=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'worker-rig.blend'))
(out/'source-materials.json').write_text(json.dumps(dict(materials=metadata,bindNormalizationErrorMeters=err,originalTopologyRetained=True,heightMeters=max(a.z for a in before)-min(a.z for a in before),originalVertexWorldErrorMeters=origErr,blenderVersion=bpy.app.version_string),indent=2)+'\n')
(out/'plaque-fit.proof.json').write_text(json.dumps(dict(status='Blender-authored-surface-fitted-original-plate',originalVertices=3925,originalTriangles=7435,addedVertices=len(V),addedTriangles=len(F)*2,maxConformOffsetM=.012,bodyMaterialOnly=True,rows=fit),indent=2)+'\n')
print('registrar source pass',len(m.data.vertices),len(m.data.loop_triangles),err,origErr)
