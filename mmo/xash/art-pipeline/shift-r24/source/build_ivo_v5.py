"""R24 V5: source-integrated industrial protection. No intersecting new shell.
Licensed Ivo anatomy preserved; only original clothing surface relief and cap shape changed.
"""
import bpy,math,json,sys
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();S=R.parent/'hive-r16/ivo/clerk-native';O=R/'model-v5';O.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(S/'worker-rig.blend'));m=next(o for o in bpy.context.scene.objects if o.type=='MESH');rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');rig.animation_data_clear()
for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update();coords=[v.co.copy() for v in m.data.vertices];weights=[tuple((g.group,g.weight) for g in v.groups) for v in m.data.vertices];uv=[tuple(x.uv) for x in m.data.uv_layers.active.data];mats=[p.material_index for p in m.data.polygons];bones=[tuple(tuple(a) for a in b.matrix_local) for b in rig.data.bones]
for slot,name in [(0,'m103_body'),(2,'m103_helmet'),(3,'m103_tools')]:
 mat=m.data.materials[slot];node=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE');im=bpy.data.images.load(str(O/(name+'.png')),check_existing=False);im.name=name+'_r24v5';im.pack();node.image=im
members={i:set() for i in range(len(coords))}
for p in m.data.polygons:
 for i in p.vertices:members[i].add(p.material_index)
# Only source bib cloth. Smooth, central raised chest pad and pressed back reinforcement,
# continuous existing topology and original weights. New relief 0–10mm, no loose chest plate.
changed=[];helmet=[]
for v in m.data.vertices:
 i=v.index;x,y,z=v.co
 if members[i]=={0} and abs(x)<.10 and 1.17<z<1.285 and y<-.07:
  # Torso only; excludes all arm/leg and head surfaces even if UV shared.
  assert sum(g.weight for g in v.groups if 'Spine' in m.vertex_groups[g.group].name or 'Pelvis' in m.vertex_groups[g.group].name)>.86
  u=abs(x)/.10;h=(z-1.17)/.115;d=.010*(math.sin(math.pi*h)**1.2)*(math.cos(math.pi*u*.5)**1.7);v.co.y-=d;changed.append((i,d,'front'))
 if members[i]=={0} and abs(x)<.13 and 1.18<z<1.34 and y>.07:
  assert sum(g.weight for g in v.groups if 'Spine' in m.vertex_groups[g.group].name or 'Pelvis' in m.vertex_groups[g.group].name)>.86
  u=abs(x)/.13;h=(z-1.18)/.16;d=.008*(math.sin(math.pi*h)**1.2)*(math.cos(math.pi*u*.5)**1.7);v.co.y+=d;changed.append((i,d,'back'))
 # High sleeve protection integrated into the source cloth, not separate collision-prone props.
 if members[i]=={0} and .19<abs(x)<.29 and 1.40<z<1.49:
  assert sum(g.weight for g in v.groups if 'UpperArm' in m.vertex_groups[g.group].name or 'Clavicle' in m.vertex_groups[g.group].name or 'Spine' in m.vertex_groups[g.group].name)>.85
  q=(abs(x)-.19)/.10;h=(z-1.40)/.09;d=.012*(math.sin(math.pi*q)**.8)*(math.sin(math.pi*h)**.8);v.co.z+=d;changed.append((i,d,'shoulder'))
 if members[i]=={2}:
  fall=max(0,min(1,(z-1.770)/.056))*min(1,abs(x)/.067)*.012
  if fall>1e-6:v.co.z-=fall;helmet.append((i,fall))
ids={x[0] for x in changed+helmet};assert len(changed)>20
assert all((v.co-coords[v.index]).length<1e-8 for v in m.data.vertices if v.index not in ids)
assert weights==[tuple((g.group,g.weight) for g in v.groups) for v in m.data.vertices];assert uv==[tuple(x.uv) for x in m.data.uv_layers.active.data];assert mats==[p.material_index for p in m.data.polygons];assert bones==[tuple(tuple(a) for a in b.matrix_local) for b in rig.data.bones]
# Original purpose-built fitted external cap hardware; each panel conforms to actual cap ray hit.
# No head covering/helmet expansion; existing face remains fully visible.
m.data.calc_loop_triangles();tris=[tuple(t.vertices) for t in m.data.loop_triangles if t.material_index==2];co=[v.co.copy() for v in m.data.vertices];cap=BVHTree.FromPolygons(co,tris,all_triangles=True);V=[];F=[];U=[];fit=[]
for face in ['front','left','right']:
 # Closed octagonal shape, center/edge loops, projected to actual shell. Outer cap bounds strictly retained.
 if face=='front':u0,u1,z0,z1=-.044,.044,1.718,1.756
 else:u0,u1,z0,z1=-.038,.045,1.743,1.777
 outline=[(.14,0),(.86,0),(1,.18),(1,.82),(.86,1),(.14,1),(0,.82),(0,.18)]
 off=len(V)
 for scale,depth in [(1.,.001),(.78,.006)]:
  for a,b in outline:
   u=(u0+u1)/2+(a-.5)*(u1-u0)*scale;z=(z0+z1)/2+(b-.5)*(z1-z0)*scale
   if face=='front':start=Vector((u,-.5,z));direction=Vector((0,1,0));k=1;sgn=-1;uvx=.05+.42*((u-u0)/(u1-u0))
   else:sgn=-1 if face=='left' else 1;start=Vector((sgn*.5,u,z));direction=Vector((-sgn,0,0));k=0;uvx=.55+.40*((u-u0)/(u1-u0))
   hit,normal,ix,d=cap.ray_cast(start,direction,1);assert hit is not None,(face,u,z);pt=hit.copy();pt[k]+=sgn*depth;assert -.10596<=pt.x<=.10596 and -.18099<=pt.y<=.11346 and 1.657<=pt.z<=1.84579,(face,tuple(pt));V.append(tuple(pt));U.append((uvx,.06+.88*((z-z0)/(z1-z0))));fit.append((face,tuple(pt),tuple(hit),depth))
 for i in range(8):
  face_ids=(off+i,off+(i+1)%8,off+8+(i+1)%8,off+8+i);F.append(tuple(reversed(face_ids)) if face=='left' else face_ids)
 face_ids=tuple(off+8+i for i in range(8));F.append(tuple(reversed(face_ids)) if face=='left' else face_ids)
# Faces outward (front normal -Y, left -X, right +X). Recalculate using geometry orientation.
mesh=bpy.data.meshes.new('VII original cap equipment relief');mesh.from_pydata(V,[],F);mesh.update();ob=bpy.data.objects.new('VII forged cap pressure/identity fittings',mesh);bpy.context.collection.objects.link(ob)
mat=bpy.data.materials.new('r24_ivo_capfit');mat.use_nodes=True;nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(O/'r24_ivo_capfit.png'));im.image.pack();nt.links.new(im.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.56;mesh.materials.append(mat);uv=mesh.uv_layers.new(name=m.data.uv_layers.active.name)
for p in mesh.polygons:
 for li in p.loop_indices:uv.data[li].uv=U[mesh.loops[li].vertex_index]
head=bpy.data.objects.get(rig.name).data.bones.get('Bip01 Head');assert head;g=ob.vertex_groups.new(name=head.name);g.add(list(range(len(V))),1,'REPLACE');mod=ob.modifiers.new('Exact cap rigid head skin','ARMATURE');mod.object=rig
bpy.ops.object.select_all(action='DESELECT');m.select_set(True);ob.select_set(True);bpy.context.view_layer.objects.active=m;bpy.ops.object.join();m.data.calc_loop_triangles();assert len(m.data.vertices)==len(coords)+len(V)
bpy.ops.wm.save_as_mainfile(filepath=str(O/'worker-rig.blend'));meta=json.loads((S/'source-materials.json').read_text());meta['materials'].append(dict(name='r24_ivo_capfit',texture='r24_ivo_capfit.png',masked=False,packed=True));(O/'source-materials.json').write_text(json.dumps(meta,indent=2));(O/'capfit.proof.json').write_text(json.dumps(dict(vertices=len(V),faces=len(F),maxDepthM=.006,allInsideOldCapEnvelope=True,originalMounts=fit),indent=2));(O/'workwear-fit.proof.json').write_text(json.dumps(dict(status='source-integrated Blender relief V5',originalTopologyVertices=len(coords),originalWeightUVMaterialBonesExact=True,changedCloth=changed,changedHelmet=helmet,maximumClothReliefM=max(x[1] for x in changed),maximumHelmetM=max(x[1] for x in helmet),blender=bpy.app.version_string),indent=2));print('changed',len(changed),len(helmet))
