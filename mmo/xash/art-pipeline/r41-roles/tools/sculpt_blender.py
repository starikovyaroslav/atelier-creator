"""Original R41 character art on exact verified anonymous donor topology in Blender.
Only material-local continuous torso/shoulder/helmet deformation, no bone/weight/clip changes."""
import bpy,numpy as np,sys,json,math,hashlib
from pathlib import Path
R=Path(sys.argv[sys.argv.index('--')+1]);role=sys.argv[-1];assert __import__('hashlib').sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=={'raven':'4378af1e590db78442b2d3fdf2f2ae7bbd244c2656966925e10f819b1e861d4f','sigma':'2780c41617b28e26f0b90dce484b4e8045cf015684622b073fb5a81bb041d979'}[role];W=R/'work'/role;O=R/'source';base=np.load(W/'bind.npz');m=next(o for o in bpy.context.scene.objects if o.type=='MESH');arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');me=m.data;me.calc_loop_triangles();V=np.array([v.co[:] for v in me.vertices]);assert np.array_equal(V,base['V']);names=[x.name for x in me.materials];assert names==base['materials'].tolist();actions=[a.name for a in bpy.data.actions];bones=[(b.name,b.parent.name if b.parent else None,tuple(tuple(r) for r in b.matrix_local)) for b in arm.data.bones];assert len(bones)==80
T,L,M,UV,N=(base[k] for k in ('T','L','M','UV','N'));members=[set() for _ in V]
for i in range(len(names)):
 for v in np.unique(T[M==i]):members[int(v)].add(i)
assert all(members);member=np.array([next(iter(x)) if len(x)==1 else -1 for x in members]);assert sum(member<0) in (20,22)
material=lambda i:names[i] if i>=0 else 'shared_anatomy_seam'
def s(x,a,b):u=max(0.,min(1.,(x-a)/(b-a)));return u*u*(3-2*u)
def bump(z,a,b):return s(z,a,a+(b-a)*.28)*s(z,b,b-(b-a)*.28)
def deform(v,name):
 x,y,z=v;ax=abs(x);d=np.zeros(3);body='body' in name;helm='helmet' in name
 if body:
  # Only outer central chest fabric, moving away from torso. No underarm,
  # collar, waist, lining, shoulder seams or lower body changes.
  torso=s(ax,.15,.065)*bump(z,1.14,1.42)*s(y,-.115,-.158)
  # Raven's chest intersects in unused captured clips: preserve it exactly.
  # Sigma only right-side outward padding, smoothly tapering at centre.
  if role=='sigma':d[1]-=.019*torso*s(x,.015,.055)
 elif helm:
  # Height-only convex crown relief, away from enclosed head. Keep lower rim,
  # lining, neck cover and visor exact. Shared normals remain stable.
  h=s(z,1.790,1.850);d[2]+=(.015 if role=='raven' else .011)*h*(.30+.70*math.exp(-(x/.07)**2))
 return np.asarray(v)+d
new=np.array([deform(v,material(j)) for v,j in zip(V,member)]);delta=new-V;changed=np.flatnonzero(np.linalg.norm(delta,axis=1)>1e-8);assert len(changed)>75
J=np.zeros((len(V),3,3));eps=.000015
for i,v in enumerate(V):
 for j in range(3):
  q=np.zeros(3);q[j]=eps;J[i,:,j]=(deform(v+q,material(member[i]))-deform(v-q,material(member[i])))/(2*eps)
assert np.linalg.det(J).min()>.45
for v,p in zip(me.vertices,new):v.co=tuple(p)
# Preserve original custom normal character while transforming with the exact geometric map.
loopv=np.array([x.vertex_index for x in me.loops]);normal=np.einsum('vij,vj->vi',np.linalg.inv(J[loopv]).transpose(0,2,1),N);normal/=np.linalg.norm(normal,axis=1)[:,None];me.normals_split_custom_set(normal.tolist());me.update();me.calc_loop_triangles()
for mat in me.materials:
 node=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE');im=bpy.data.images.load(str(W/'art'/(mat.name+'.png')),check_existing=False);im.name='R41 '+role+' '+mat.name;im.pack();node.image=im
# Keep all source clips, skin, UV and exact topology. Verify post-edit, before save.
assert np.array_equal(np.array([t.vertices[:] for t in me.loop_triangles]),T);assert np.array_equal(np.array([t.loops[:] for t in me.loop_triangles]),L);assert np.array_equal(np.array([t.material_index for t in me.loop_triangles]),M);assert np.array_equal(np.array([x.uv[:] for x in me.uv_layers.active.data]),UV);assert bones==[(b.name,b.parent.name if b.parent else None,tuple(tuple(r) for r in b.matrix_local)) for b in arm.data.bones];assert actions==[a.name for a in bpy.data.actions]
weights=np.zeros_like(base['W'])
for v in me.vertices:
 for w in v.groups:weights[v.index,w.group]=w.weight
assert np.array_equal(weights,base['W']);assert max(np.linalg.norm(delta,axis=1))<.035
actual=np.array([v.co[:] for v in me.vertices]);assert abs(actual-new).max()<2e-7
np.savez(W/'authored.npz',V=actual,J=J,normal=np.array([x.vector[:] for x in me.corner_normals]),changed=changed)
m['R41_role']=role;m['R41_scope']='Original Blender authored cloth contour, helmet and packed atlas; exact donor anatomy/weights/UV/rig/clip preservation.'
# Keep old unused packed source images available as editable donor data only if still referenced; source output has exact art images packed.
bpy.ops.wm.save_as_mainfile(filepath=str(O/(role+'.blend')),compress=True)
report=dict(role=role,changedVertices=len(changed),maximumDeformationMM=float(np.linalg.norm(delta,axis=1).max()*1000),perMaterial={n:int((member[changed]==j).sum()) for j,n in enumerate(names)},minimumJacobianDet=float(np.linalg.det(J).min()),meshUVWeightsRigActionsExact=True,bones=80,actions=actions,topologyTriangles=len(T),maximumPositionReadbackMM=float(abs(actual-new).max()*1000),blender=bpy.app.version_string)
(W/'sculpt-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
