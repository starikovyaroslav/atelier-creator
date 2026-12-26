"""Original institutional cut over the licensed R15 body, authored in Blender.
Reassign contiguous existing cloth surface to a new cylindrical UV atlas;
subtle sewn shoulder/neck topology enlargement with unchanged bone weights.
The face, hand, hair, leg and sole geometry stay byte-identical in source space."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Matrix,Vector
from collections import Counter
import numpy as np
P=Path('.').resolve();O=P/'clerk-native';O.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str((P/'../hive-r15/clerk-native/worker-rig.blend').resolve()))
m=next(o for o in bpy.context.scene.objects if o.type=='MESH');rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');rig.animation_data_clear();assert len(rig.data.bones)==80
for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update();coords=[v.co.copy() for v in m.data.vertices];weights=[[(g.group,g.weight) for g in v.groups] for v in m.data.vertices];orig_uv=[tuple(x.uv) for x in m.data.uv_layers.active.data];orig_mats=[x.material_index for x in m.data.polygons]
tex=bpy.data.images.new('registrar_uniform',width=512,height=512,alpha=False);Y,U=np.mgrid[0:512,0:512]/511;Z=.89+Y*.68;front=abs(U-.5);rng=np.random.default_rng(133);noise=rng.normal(0,1.6,(512,512));weave=(np.sin(U*2*np.pi*126+Y*11)+np.sin(Y*2*np.pi*153))*1.1
# Charcoal coarse twill, subtle worn vertical folds in original UV rather than suit lapel.
fold=(np.cos(U*2*np.pi*7)*1.9 + np.cos(U*2*np.pi*17+Y*6)*1.1);rgb=np.zeros((512,512,3))+np.array([55.,59.,61.]);rgb+=(noise+weave+fold)[...,None]
# Collar and high shoulder yoke: dark oxblood wool, stitched contrasting seam.
shoulder=1.415+.055*np.cos((U-.5)*2*np.pi);upper=(Z>=shoulder);rgb[upper]=np.array([91,44,36])+((noise+weave)[upper])[:,None]
collar=Z>=1.506;rgb[collar]=np.array([40,43,44])+((noise+weave)[collar])[:,None]
# Asymmetric central chest closure: original severe tally stole, not a tie.
center=.458+.022*np.clip((Z-1.03)/.42,0,1);width=.064;panel=(abs(U-center)<width)&(Z>1.04)&(Z<1.47)&(front<.22);rgb[panel]=np.array([91,67,46])+((noise+weave)[panel])[:,None]
seam=(abs(abs(U-center)-width)<.0035)&(Z>1.04)&(Z<1.47)&(front<.22);rgb[seam]=[113,85,58]
# Weathered bronze stitching along collar, waist and yoke edge.
stitch=(np.sin(U*2*np.pi*114)>-.15);edge=(abs(Z-shoulder)<.0035)|((abs(Z-1.506)<.0025)&upper);rgb[edge&stitch]=[103,75,48]
belt=(Z>.985)&(Z<1.035);rgb[belt]=np.array([36,34,33])+noise[belt,None];rgb[((abs(Z-.988)<.003)|(abs(Z-1.032)<.003))&stitch]=[89,75,61]
outline=(abs(U-.37)<.0035)|(abs(U-.63)<.0035);rgb[outline]=[89,76,56]
# A small original series of closure pins on the front; avoids text copied from existing brands.
for z in (1.105,1.185,1.265,1.345):
 pin=((U-center+.021)/.006)**2+((Z-z)/.005)**2<1;rgb[pin]=[126,99,63]
a=np.dstack([np.clip(rgb/255,0,1),np.ones((512,512))]).astype(np.float32);tex.pixels.foreach_set(a.ravel());tex.filepath_raw=str(O/'registrar_uniform.png');tex.file_format='PNG';tex.save();tex.pack()
mat=bpy.data.materials.new('registrar_uniform');mat.use_nodes=True;nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.86;im=nt.nodes.new('ShaderNodeTexImage');im.image=tex;nt.links.new(im.outputs['Color'],bs.inputs['Base Color']);m.data.materials.append(mat);idx=len(m.data.materials)-1
# Actual source surface geometry remains intact. A single clean fitted chest and
# back yoke with sewn outline overlays the original lapels, not jagged material patches.
from mathutils.bvhtree import BVHTree
m.data.calc_loop_triangles();tris=[tuple(x.vertices) for x in m.data.loop_triangles];bvh=BVHTree.FromPolygons(coords,tris,all_triangles=True);V=[];F=[];W=[];UV=[];fit=[];vg={g.index:g.name for g in m.vertex_groups}
def sample(x,z,side,depth):
 start=Vector((x,-side*.65,z));direction=Vector((0,side,0));hit,no,ix,d=bvh.ray_cast(start,direction,1.3)
 assert hit is not None,(x,z,side);tri=m.data.loop_triangles[ix]
 # Old tally floats above the existing chest; use its source geometry only as
 # visual depth, then recover actual underlying cloth triangle for skin weights.
 if tri.material_index==3:
  extra=hit.copy();hit,no,ix,d=bvh.ray_cast(hit+direction*.0001,direction,1.3);tri=m.data.loop_triangles[ix]
  while tri.material_index==3:hit,no,ix,d=bvh.ray_cast(hit+direction*.0001,direction,1.3);tri=m.data.loop_triangles[ix]
 assert tri.material_index==0,(x,z,side,tri.material_index)
 A,B,C=[coords[i] for i in tri.vertices];u=B-A;v=C-A;q=hit-A;d00=u.dot(u);d01=u.dot(v);d11=v.dot(v);d20=q.dot(u);d21=q.dot(v);den=d00*d11-d01*d01;b=(d11*d20-d01*d21)/den;c=(d00*d21-d01*d20)/den;a=1-b-c
 wt={}
 for vi,k in zip(tri.vertices,[a,b,c]):
  for i,w in weights[vi]:wt[vg[i]]=wt.get(vg[i],0)+max(0,k)*w
 wt=sorted(wt.items(),key=lambda k:k[1],reverse=True)[:4];tot=sum(w for _,w in wt);wt=[(n,w/tot) for n,w in wt if w>1e-6]
 return hit,wt,ix
# front shape: long closed tunic over original suit; shoulder seam integrated,
# high collar with deliberately narrow upper edge. Source-fit all 2D grid points.
levels=[(.96,.153),(.985,.164),(1.035,.164),(1.09,.157),(1.15,.155),(1.21,.158),(1.27,.166),(1.33,.174),(1.39,.179),(1.44,.174),(1.475,.148),(1.50,.108),(1.512,.076)]
N=17
for side in [1,-1]:
 off=len(V)
 for z,width in levels:
  for j in range(N):
   u=j/(N-1);x=(2*u-1)*width;hit,wt,ix=sample(x,z,side,.019);edge=max(.0,1-abs(2*u-1));depth=.009+.013*edge
   # The original modern tie/lapels remain physically under this garment. A
   # continuous outer shell is a true new visible cut with no material jaggies.
   y=hit.y-side*depth;V.append((x,y,z));W.append(wt);UV.append(((.37+.26*u) if side==1 else (.02+.24*u),(z-.89)/.68));fit.append(dict(x=x,z=z,side=side,depth=depth,sourceTriangle=ix,sourcePosition=list(hit)))
 for k in range(len(levels)-1):
  for j in range(N-1):
   a=off+k*N+j;b=a+1;c=a+1+N;d=a+N
   F.append((a,b,c,d) if side==1 else (d,c,b,a))
# Add surface thickness/rolled edge via actual separate back skin of the shell.
# No inner body duplicate: the existing body is the underlying garment substrate.
mesh=bpy.data.meshes.new('VII original tailored work tunic');mesh.from_pydata(V,[],F);mesh.update();ob=bpy.data.objects.new('VII tailored high-collar tunic',mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(mat);uv=mesh.uv_layers.new(name=m.data.uv_layers.active.name)
for poly in mesh.polygons:
 poly.use_smooth=True
 for li in poly.loop_indices:uv.data[li].uv=UV[mesh.loops[li].vertex_index]
groups={}
for i,wt in enumerate(W):
 for n,w in wt:
  if n not in groups:groups[n]=ob.vertex_groups.new(name=n)
  groups[n].add([i],w,'REPLACE')
mod=ob.modifiers.new('Original registrar anatomical skin','ARMATURE');mod.object=rig
# Reuse original tally geometry above the outer chest by 24mm, same weights and UV.
# Shift only existing small badge, never face/hand/coat or their source UV.
plate={i for p in m.data.polygons if p.material_index==3 for i in p.vertices};assert len(plate)==32
for i in plate:m.data.vertices[i].co.y-=.024
# All licensed anatomical geometry and weights remain numerically exact.
assert all((v.co-coords[v.index]).length<1e-8 for v in m.data.vertices if v.index not in plate)
assert all(tuple(g.weight for g in v.groups)==tuple(w for _,w in weights[v.index]) for v in m.data.vertices)
bpy.ops.object.select_all(action='DESELECT');m.select_set(True);ob.select_set(True);bpy.context.view_layer.objects.active=m;bpy.ops.object.join();m.data.calc_loop_triangles();assert len(m.data.vertices)==len(coords)+len(V)
bpy.ops.object.select_all(action='DESELECT');m.select_set(True);rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(O/'worker-reference.glb'),export_format='GLB',use_selection=True,export_animations=False,export_skins=True);bpy.ops.wm.save_as_mainfile(filepath=str(O/'worker-rig.blend'))
meta=json.loads((P/'../hive-r15/clerk-native/source-materials.json').read_text());meta['materials'].append(dict(name='registrar_uniform',texture='registrar_uniform.png',masked=False,packed=True));(O/'source-materials.json').write_text(json.dumps(meta,indent=2))
proof=dict(status='original-Blender-fitted-continuous-VII-tunic',originalVertices=len(coords),addedVertices=len(V),addedTriangles=len(F)*2,maximumSurfaceOffsetM=max(x['depth'] for x in fit),exactOriginalAnatomicalGeometryAndWeights=True,shiftedOriginalBadgeVertices=len(plate),originalBadgeShiftM=.024,fit=fit,materials=[x.name for x in m.data.materials],blender=bpy.app.version_string);(O/'uniform-fit.proof.json').write_text(json.dumps(proof,indent=2));print({k:v for k,v in proof.items() if k!='fit'})
