"""Pinned MIT Construction_Female_01, Blender original VII work wear/helmet lamp.
Original weighted anatomy untouched; genuine fitted helmet/cloth attachment only."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
P=Path('.').resolve();O=P/'clerk-native';bpy.ops.wm.open_mainfile(filepath=str(P/'source-import/worker-source.blend'));t=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');m=next(o for o in bpy.context.scene.objects if o.type=='MESH');t.animation_data_clear()
for b in t.pose.bones:b.matrix_basis=Matrix.Identity(4)
def ev():
 bpy.context.view_layer.update();e=m.evaluated_get(bpy.context.evaluated_depsgraph_get());return [e.matrix_world@v.co for v in e.data.vertices]
orig=ev();mw=m.matrix_world.copy();bpy.ops.object.select_all(action='DESELECT');t.select_set(True);bpy.context.view_layer.objects.active=t;bpy.ops.object.transform_apply(location=True,rotation=False,scale=False);m.matrix_world=mw;bpy.ops.object.select_all(action='DESELECT');m.select_set(True);bpy.context.view_layer.objects.active=m;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);err=max((a-b).length for a,b in zip(orig,ev()));assert err<.00015 and len(t.data.bones)==80 and len(m.data.vertices)==4371
meta=[]
def mat(name,file,full=False):
 mat=bpy.data.materials.get(name) or bpy.data.materials.new(name);mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();tex=nt.nodes.new('ShaderNodeTexImage');im=bpy.data.images.load(str((O/file).resolve()),check_existing=False);im.name=name;w,h=im.size;sc=min(1,512/max(w,h));im.scale(round(w*sc),round(h*sc));im.filepath_raw=str(O/(name+'.png'));im.file_format='PNG';im.save();im.pack();tex.image=im;bs=nt.nodes.new('ShaderNodeBsdfPrincipled');bs.inputs['Roughness'].default_value=.78;nt.links.new(tex.outputs['Color'],bs.inputs['Base Color']);surf=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(bs.outputs['BSDF'],surf.inputs['Surface']);meta.append(dict(name=name,texture=file,masked=False,packed=True,fullbright=full));return mat
for n,f in [('f101_body','f101_body-authored.png'),('f101_head','f101_head-original.png'),('f101_helmet','f101_helmet-authored.png')]:mat(n,f)
materials=[mat('resident_lamp_housing','resident_lamp_housing.png'),mat('resident_lamp_brass','resident_lamp_brass.png'),mat('resident_lamp_lens','resident_lamp_lens.png',True)]
m.data.calc_loop_triangles();coords=[v.co.copy() for v in m.data.vertices];tris=[tuple(x.vertices) for x in m.data.loop_triangles];bvh=BVHTree.FromPolygons(coords,tris,all_triangles=True);vg={g.index:g.name for g in m.vertex_groups};V=[];W=[];F=[];MI=[];UV=[];fit=[]
def ray(x,z,mi):
 a=Vector((x,-.7,z));h,n,ix,d=bvh.ray_cast(a,Vector((0,1,0)),1.4);assert h is not None and m.data.loop_triangles[ix].material_index==mi,(x,z,mi,ix,m.data.loop_triangles[ix].material_index if ix is not None else None)
 tri=m.data.loop_triangles[ix];A,B,C=[coords[i] for i in tri.vertices];u=B-A;v=C-A;q=h-A;den=u.dot(u)*v.dot(v)-u.dot(v)**2;b=(v.dot(v)*q.dot(u)-u.dot(v)*q.dot(v))/den;c=(u.dot(u)*q.dot(v)-u.dot(v)*q.dot(u))/den;a=1-b-c;wt={}
 for j,k in zip(tri.vertices,[a,b,c]):
  for g in m.data.vertices[j].groups:wt[vg[g.group]]=wt.get(vg[g.group],0)+max(0,k)*g.weight
 wt=sorted(wt.items(),key=lambda z:z[1],reverse=True)[:4];s=sum(x for _,x in wt);wt=[(n,x/s) for n,x in wt if x>1e-6];return h,wt,ix
# Actual helmet front source ray identifies precise housing position; 49mm lens diameter.
center,wt,ti=ray(0,1.66,2);assert sum(v for n,v in wt if n=='Bip01 Head')>.95,wt;fit.append({'type':'helmet-lamp','sourceTriangle':ti,'contact':list(center),'weights':wt});N=16;R=[(.028,.000),(.031,.007),(.031,.023),(.025,.034),(.022,.039)];off=len(V)
for r,d in R:
 for j in range(N):
  a=math.tau*j/N;V.append((center.x+r*math.cos(a),center.y-d,center.z+r*math.sin(a)));W.append(wt);UV.append((.5+.47*math.cos(a),.5+.47*math.sin(a)))
for k in range(len(R)-1):
 for j in range(N):
  a=off+k*N+j;b=off+k*N+(j+1)%N;F.append((a,a+N,b+N,b));MI.append(1 if k==2 or k==3 else 0)
# Cap and modest amber lens, both closed (not dynamic light or ghost beam).
F.append(tuple(reversed(range(off,off+N))));MI.append(0);F.append(tuple(range(off+(len(R)-1)*N,off+len(R)*N)));MI.append(2)
# Real source projection for small VII bronze vest badge and three recessed lines.
def plate(cx,cz,sx,sz,dep,mi):
 xx=[(cx-sx/2,cz-sz/2),(cx+sx/2,cz-sz/2),(cx+sx/2,cz+sz/2),(cx-sx/2,cz+sz/2)];ids=[]
 for d in [dep,.001]:
  for x,z in xx:
   h,w,ix=ray(x,z,0);ids.append(len(V));V.append((x,h.y-d,z));W.append(w);UV.append(((x+.2)/.4,(z-1)/.5));fit.append({'type':'vest-tally','sourceTriangle':ix,'sourceContact':list(h),'depth':d,'weights':w})
 F.extend([tuple(ids[:4]),tuple(reversed(ids[4:]))]);MI.extend([mi,mi]);
 for j in range(4):k=(j+1)%4;F.append((ids[j],ids[j+4],ids[k+4],ids[k]));MI.append(mi)
plate(-.085,1.33,.058,.033,.005,1)
for j in range(3):plate(-.085+(j-1)*.013,1.33,.004,.017,.007,0)
mesh=bpy.data.meshes.new('VII practical resident lamp and tally');mesh.from_pydata(V,[],F);mesh.update();o=bpy.data.objects.new('Original resident helmet lamp and VII tally',mesh);bpy.context.collection.objects.link(o)
for mm in materials:mesh.materials.append(mm)
uv=mesh.uv_layers.new(name=m.data.uv_layers.active.name)
for i,p in enumerate(mesh.polygons):
 p.material_index=MI[i];p.use_smooth=len(p.vertices)==4
 for li in p.loop_indices:uv.data[li].uv=UV[mesh.loops[li].vertex_index]
vg2={}
for i,weights in enumerate(W):
 for n,w in weights:
  if n not in vg2:vg2[n]=o.vertex_groups.new(name=n)
  vg2[n].add([i],w,'REPLACE')
mod=o.modifiers.new('Exact source resident rig','ARMATURE');mod.object=t
bpy.ops.object.select_all(action='DESELECT');m.select_set(True);o.select_set(True);bpy.context.view_layer.objects.active=m;bpy.ops.object.join();assert max((a-b).length for a,b in zip(orig,ev()[:len(orig)]))<.00015;m.data.calc_loop_triangles();assert len(m.data.vertices)==4371+len(V)
bpy.ops.object.select_all(action='DESELECT');m.select_set(True);t.select_set(True);bpy.context.view_layer.objects.active=t;bpy.ops.export_scene.gltf(filepath=str(O/'worker-reference.glb'),export_format='GLB',use_selection=True,export_animations=False,export_skins=True);bpy.ops.wm.save_as_mainfile(filepath=str(O/'worker-rig.blend'));(O/'source-materials.json').write_text(json.dumps({'materials':meta,'bindNormalizationErrorMeters':err,'originalTopologyRetained':True,'originalHeightM':max(a.z for a in orig)-min(a.z for a in orig),'blenderVersion':bpy.app.version_string},indent=2));proof=dict(status='original-Blender-fitted-VII-resident-lamp-tally',originalVertices=4371,originalTriangles=8662,addedVertices=len(V),addedTriangles=len(m.data.loop_triangles)-8662,sourceAnatomyExact=True,helmetLampMaxOffsetM=.039,fit=fit);(O/'attachment-fit.proof.json').write_text(json.dumps(proof,indent=2));print({k:v for k,v in proof.items() if k!='fit'})
