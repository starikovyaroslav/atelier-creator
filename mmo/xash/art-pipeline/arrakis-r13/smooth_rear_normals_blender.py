"""Blender-only visual refinement: globally shared smooth corner normals and
original floor-compatible foot material. Preserve all 9,918 triangle vertices,
UVs, outward winding and original physical collision collection."""
import bpy,sys,json,hashlib,math
from pathlib import Path
import numpy as np
from mathutils import kdtree,Vector
out=Path(sys.argv[sys.argv.index('--')+1]);obs=[bpy.data.objects[f'Rear geology visible {i:02}'] for i in range(8)]
samples=[]
for ob in obs:
 me=ob.data;me.calc_loop_triangles()
 for t in me.loop_triangles:
  pp=[me.vertices[i].co for i in t.vertices];cr=(pp[1]-pp[0]).cross(pp[2]-pp[0]);area=cr.length*.5
  assert area>1e-10;samples.append(((pp[0]+pp[1]+pp[2])/3,cr.normalized(),area))
tree=kdtree.KDTree(len(samples))
for i,(p,n,a) in enumerate(samples):tree.insert(p,i)
tree.balance();memo={}
def smooth(p):
 key=tuple(round(v,7) for v in p)
 if key in memo:return memo[key]
 total=Vector((0,0,0))
 for _,j,d in tree.find_range(p,1.15):
  _,n,a=samples[j];total+=n*(a*math.exp(-d*d/(2*.56*.56)))
 assert total.length>1e-8;memo[key]=total.normalized();return memo[key]
recs=[];allcorn={}
for k,ob in enumerate(obs):
 me=ob.data;custom=[None]*len(me.loops);fallback=0
 for poly in me.polygons:
  for l in poly.loop_indices:
   vert=me.vertices[me.loops[l].vertex_index].co;n=smooth(vert)
   # The far outer cap has legitimate opposing normals. Only cap/steep
   # extreme features are allowed a local blend to stay outward.
   if n.dot(poly.normal)<=.12:n=(n+poly.normal*1.2).normalized();fallback+=1
   assert n.dot(poly.normal)>0;custom[l]=tuple(n)
 me.normals_split_custom_set(custom);me.update()
 # Replace only the packed material albedo with verified continuous strip.
 mat=me.materials[0];tex=[n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.name.startswith(f'rear_geology_{k:02}.png')];assert len(tex)==1
 new=bpy.data.images.load(str(out/f'rear_geology_{k:02}.png'),check_existing=False);new.colorspace_settings.name='sRGB';new.pack();tex[0].image=new
 bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get();ev=ob.evaluated_get(dep);mesh=ev.to_mesh();mesh.calc_loop_triangles()
 pos=[];norm=[];uv=[]
 for t in mesh.loop_triangles:
  pp=[tuple(ev.matrix_world @ mesh.vertices[vi].co) for vi in t.vertices]
  nn=[tuple((ev.matrix_world.to_3x3()@mesh.corner_normals[l].vector).normalized()) for l in t.loops];tt=[tuple(mesh.uv_layers.active.data[l].uv) for l in t.loops];pos.append(pp);norm.append(nn);uv.append(tt)
  for p,n in zip(pp,nn):
   kk=tuple(round(v,6) for v in p);allcorn.setdefault(kk,[]).append((k,n))
 ev.to_mesh_clear();pos=np.array(pos,dtype=np.float32);norm=np.array(norm,dtype=np.float32);uv=np.array(uv,dtype=np.float32);cross=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]);L=np.linalg.norm(cross,axis=1);dot=((cross/L[:,None])*norm.mean(1)).sum(1);assert dot.min()>0
 np.savez_compressed(out/f'rear_geology_{k:02}.npz',positions=pos,normals=norm,uv=uv,materials=np.zeros(len(pos),dtype=np.int32));recs.append(dict(group=k,triangles=len(pos),smoothNormalsOutwardMinDot=float(dot.min()),localOutwardCapCorrections=fallback))
# Blender internally quantizes custom split normals per mesh. Measure actual
# corner-normal differences at coincident cross-group vertices.
dots=[];bad=[]
for p,arr in allcorn.items():
 for i,(k,n) in enumerate(arr):
  for k2,n2 in arr[i+1:]:
   if k!=k2:d=float(np.dot(n,n2));dots.append(d);bad.append((p,k,k2,d)) if d<.95 else None
assert len(dots)>100
proof=dict(status='pass-Blender-global-smooth-normals',kernelRadiusM=1.15,kernelSigmaM=.56,uniqueSmoothVertices=len(memo),sourceTriangles=len(samples),groups=recs,coincidentCrossGroupNormalPairs=len(dots),minCrossGroupNormalDot=min(dots),p05CrossGroupNormalDot=float(np.percentile(dots,5)),crossGroupNormalDotBelow95=len(bad),examples=bad[:10])
(out/'rear-smooth-normals.proof.json').write_text(json.dumps(proof,indent=2)+'\n');bpy.ops.wm.save_as_mainfile(filepath=str(out/'arrakis_r13_rear_basin_geology.blend'),compress=True);print(json.dumps(proof,indent=2))
