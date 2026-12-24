"""Diagnose actual short tunic vs trouser surface intersection in the
Rocketbox ration worker. Identify separate texture UV islands and source
triangle topology, then inspect the fully skinned mesh in actual clips.
This is geometry evidence, not an edited render or clothing simulation.
"""
import bpy,sys,pathlib,json,statistics,math
from mathutils.bvhtree import BVHTree
P=pathlib.Path(sys.argv[-1]);bpy.ops.wm.open_mainfile(filepath=str((P/'worker-rig-cmu-planted.blend').resolve()))
s=bpy.context.scene
t=next(o for o in s.objects if o.type=='ARMATURE')
m=next(o for o in s.objects if o.type=='MESH')
m.data.calc_loop_triangles();uv=m.data.uv_layers.active.data
world=m.matrix_world
A=[];L=[];base=[world@v.co for v in m.data.vertices]
for tri in m.data.loop_triangles:
 if m.data.materials[tri.material_index].name!='f152_body':continue
 coords=[uv[l].uv for l in tri.loops];v=list(tri.vertices)
 if max(base[i].z for i in v)>.955:continue
 if all(.30<q.x<.70 and q.y>.15 for q in coords):A.append(v)
 if all(q.y<.40 and q.x<.33 for q in coords) or all(q.y<.40 and q.x>.67 for q in coords):L.append(v)
assert len(A)>20 and len(L)>20,(len(A),len(L))
print('Tunic bounds:',[(min(base[i][j] for v in A for i in v),max(base[i][j] for v in A for i in v)) for j in range(3)])
print('Trouser bounds:',[(min(base[i][j] for v in L for i in v),max(base[i][j] for v in L for i in v)) for j in range(3)])
# Separate UV islands can nevertheless share seam vertices; exclude contacts
# of those same triangles or touching adjacent source vertex boundaries.
def sample():
 bpy.context.view_layer.update()
 e=m.evaluated_get(bpy.context.evaluated_depsgraph_get());vs=[e.matrix_world@v.co for v in e.data.vertices]
 b1=BVHTree.FromPolygons(vs,A,all_triangles=True,epsilon=1e-5);b2=BVHTree.FromPolygons(vs,L,all_triangles=True,epsilon=1e-5)
 pairs=[(i,j) for i,j in b1.overlap(b2) if not set(A[i]).intersection(L[j]) and not any((base[u]-base[v]).length<1e-5 for u in A[i] for v in L[j])] # duplicate-coordinate UV seam contacts also excluded
 return {'intersectionPairs':len(pairs),'apronTrianglesInvolved':len({i for i,j in pairs}),'trouserTrianglesInvolved':len({j for i,j in pairs})}
original=t.animation_data.action
# Actual bind source, no skin motion.
t.data.pose_position='REST';bind=sample();t.data.pose_position='POSE'
result={}
for name in ['RB_Idle_Loop','RB_Interact','RB_CMU_Walk_07_04_Planted','RB_Fixing_Kneeling']:
 act=bpy.data.actions.get(name)
 if not act:continue
 t.animation_data.action=act;lo,hi=map(int,act.frame_range)
 rows=[]
 for f in range(lo,hi+1):
  s.frame_set(f);rows.append({'frame':f,**sample()})
 result[name]={'range':[lo,hi],'samples':rows,'maxPairs':max(x['intersectionPairs'] for x in rows),'medianPairs':statistics.median(x['intersectionPairs'] for x in rows),'maxApronTriangles':max(x['apronTrianglesInvolved'] for x in rows)}
t.animation_data.action=original
proof={'scope':'Offline skinned geometry BVH overlap, exclude shared vertex seams. Identifies actual short tunic and trouser source UV triangles below waist. Not full-body visual acceptance.','candidateTriangles':{'apron':len(A),'trouser':len(L)},'bind':bind,'clips':result}
(P/'uniform-intersection-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps({'candidateTriangles':proof['candidateTriangles'],'bind':bind,'clips':{n:{k:v for k,v in x.items() if k!='samples'} for n,x in result.items()}},indent=2))
