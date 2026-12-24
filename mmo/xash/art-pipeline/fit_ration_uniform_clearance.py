"""Offline probe: fit bounded rest-space cloth offsets to real weighted
pose constraints, rather than hand-tuned radial inflation. No candidate
geometry is saved unless requested separately after measurable success."""
import bpy,sys,pathlib,json,math,statistics
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P=pathlib.Path(sys.argv[-1]);bpy.ops.wm.open_mainfile(filepath=str((P/'worker-rig-cmu-planted.blend').resolve()))
s=bpy.context.scene;t=next(o for o in s.objects if o.type=='ARMATURE');m=next(o for o in s.objects if o.type=='MESH');m.data.calc_loop_triangles();uv=m.data.uv_layers.active.data;world=m.matrix_world;inv=world.inverted().to_3x3();base=[v.co.copy() for v in m.data.vertices];wv=[world@v for v in base];A=[];L=[];apron=set()
for tri in m.data.loop_triangles:
 if m.data.materials[tri.material_index].name!='f152_body':continue
 coords=[uv[l].uv for l in tri.loops];v=list(tri.vertices)
 if all(.30<q.x<.70 and q.y>.15 for q in coords):apron.update(v)
 if max(wv[i].z for i in v)>.955:continue
 if all(.30<q.x<.70 and q.y>.15 for q in coords):A.append(v)
 if all(q.y<.40 and q.x<.33 for q in coords) or all(q.y<.40 and q.x>.67 for q in coords):L.append(v)
editable={i for i in apron if .74<wv[i].z<.94};groups={i:[(m.vertex_groups[g.group].name,g.weight) for g in m.data.vertices[i].groups] for i in editable};weights={};constraints=[];clips=['RB_CMU_Walk_07_04_Planted','RB_Interact','RB_Fixing_Kneeling','RB_Idle_Loop'];neighbors={i:set() for i in editable}
for face in A:
 for i in face:
  if i in editable:neighbors[i].update(j for j in face if j in editable and j!=i)
# Tie duplicate seam vertices to identical offsets; no split border artifacts.
coincident={}
for i in editable:coincident.setdefault(tuple(round(a,5) for a in wv[i]),[]).append(i)

def evaluated():
 bpy.context.view_layer.update();e=m.evaluated_get(bpy.context.evaluated_depsgraph_get());return [e.matrix_world@v.co for v in e.data.vertices]
def matrices():
 return {p.name:(t.matrix_world@p.matrix@p.bone.matrix_local.inverted()@t.matrix_world.inverted()).to_3x3() for p in t.pose.bones}
def matrix_for(i,mats):
 return sum((mats[b]*w for b,w in groups[i] if b in mats),Matrix(((0,0,0),(0,0,0),(0,0,0))))
# Validate the actual armature directional derivative against Blender skin.
act=bpy.data.actions[clips[0]];t.animation_data.action=act;s.frame_set(12);a=evaluated();mats=matrices();idx=sorted(editable)[len(editable)//2];delta=Vector((.003,.004,.002));m.data.vertices[idx].co=base[idx]+inv@delta;m.data.update();b=evaluated();err=(b[idx]-a[idx]-matrix_for(idx,mats)@delta).length;m.data.vertices[idx].co=base[idx];m.data.update();assert err<.0002,err;print('LBS derivative error',err,flush=True)
for clip in clips:
 act=bpy.data.actions[clip];t.animation_data.action=act;lo,hi=map(int,act.frame_range)
 for f in range(lo,hi+1,2):
  s.frame_set(f);vs=evaluated();tree=BVHTree.FromPolygons(vs,L,all_triangles=True);mats=matrices()
  # Face-centroid and edge-midpoint constraints catch crossings whose
  # vertices are individually outside the trousers.
  mm={i:matrix_for(i,mats) for i in editable}
  samples=[((i,1.),) for i in editable]
  samples += [tuple((i,w) for i,w in zip(face,bary) if w>0) for face in A for bary in ((1/3,1/3,1/3),(.5,.5,0),(.5,0,.5),(0,.5,.5))]
  for sample in samples:
   v=sum((vs[i]*w for i,w in sample),Vector());pos,norm,j,d=tree.find_nearest(v);signed=norm.dot(v-pos)
   if d<.09 and signed<.009:
    terms=[(i,(mm[i].transposed()@norm)*w) for i,w in sample if i in editable]
    if terms:constraints.append((terms,.009-signed))
print('constraints',len(constraints),'vertices',len({i for terms,b in constraints for i,a in terms}),flush=True)
# Solve capped minimum rest offset with adjacency smoothing. Reproject
# violated half-spaces, regularize toward coherent neighbor displacements.
results=[]
for cap in [.015]:
 ds={i:Vector((0,0,0)) for i in editable}
 for it in range(25):
  for terms,b in constraints:
   residual=b-sum(a.dot(ds[i]) for i,a in terms);denom=sum(a.length_squared for i,a in terms)
   if residual>0 and denom>1e-8:
    for i,a in terms:
     v=ds[i];v+=a*(residual/denom*.7)
     if v.length>cap:v*=cap/v.length
  ds={i:(v*.75+sum((ds[j] for j in neighbors[i]),Vector())*(.25/len(neighbors[i])) if neighbors[i] else v) for i,v in ds.items()}
  for ids in coincident.values():
   if len(ids)>1:
    avg=sum((ds[i] for i in ids),Vector())/len(ids)
    for i in ids:ds[i]=avg.copy()
 for i,d in ds.items():m.data.vertices[i].co=base[i]+inv@d
 m.data.update();r={'capM':cap,'maxAppliedM':max(d.length for d in ds.values()),'medianAppliedM':statistics.median(d.length for d in ds.values()),'constraintsSatisfied':sum(sum(a.dot(ds[i]) for i,a in terms)>=b-1e-4 for terms,b in constraints),'totalConstraints':len(constraints)}
 for clip in clips:
  act=bpy.data.actions[clip];t.animation_data.action=act;lo,hi=map(int,act.frame_range);rows=[]
  for f in range(lo,hi+1):
   s.frame_set(f);vs=evaluated();b1=BVHTree.FromPolygons(vs,A,all_triangles=True,epsilon=1e-5);b2=BVHTree.FromPolygons(vs,L,all_triangles=True,epsilon=1e-5);rows.append(len([(i,j) for i,j in b1.overlap(b2) if not set(A[i]).intersection(L[j])]))
  r[clip]={'maxPairs':max(rows),'medianPairs':statistics.median(rows),'totalPairs':sum(rows)}
 print(r,flush=True);results.append(r)
 assert all(r[clip]['maxPairs']==0 for clip in clips),(r,'full frame collision gate')
 actual=[world@v.co for v in m.data.vertices]
 assert max((actual[i]-wv[i]).length for i in range(len(wv)) if i not in editable)<1e-8
 assert max((actual[i]-wv[i]).length for i in editable)<=.015001
 (P/'uniform-clearance-offsets.json').write_text(json.dumps({str(i):list(d) for i,d in ds.items()},indent=2))
 # Native part export will read this adjusted rig only; motion GLBs remain
 # byte-identical and no bone weights or action curves are changed.
 bpy.ops.wm.save_as_mainfile(filepath=str((P/'worker-rig-uniform-clearance.blend').resolve()))
(P/'uniform-clearance-full-proof.json').write_text(json.dumps({'derivativeErrorM':err,'results':results},indent=2))
