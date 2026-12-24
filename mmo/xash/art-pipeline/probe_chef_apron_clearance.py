import bpy,sys,pathlib,json,math,statistics
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=pathlib.Path(sys.argv[-1]);bpy.ops.wm.open_mainfile(filepath=str((P/'worker-rig-cmu-planted.blend').resolve()))
s=bpy.context.scene;t=next(o for o in s.objects if o.type=='ARMATURE');m=next(o for o in s.objects if o.type=='MESH')
m.data.calc_loop_triangles();uv=m.data.uv_layers.active.data;world=m.matrix_world;inv=world.inverted().to_3x3()
base=[v.co.copy() for v in m.data.vertices];wv=[world@v for v in base];A=[];L=[];apron=set()
for tri in m.data.loop_triangles:
 if m.data.materials[tri.material_index].name!='f110_body':continue
 coords=[uv[l].uv for l in tri.loops];v=list(tri.vertices)
 if all(.29<q.x<.71 and q.y<.405 for q in coords):apron.update(v)
 if max(wv[i].z for i in v)>.955:continue
 if all(.30<q.x<.70 and q.y<.395 for q in coords):A.append(v)
 if all(q.y<.405 and q.x<.30 for q in coords) or all(q.y<.405 and q.x>.70 for q in coords):L.append(v)
def measure():
 bpy.context.view_layer.update()
 e=m.evaluated_get(bpy.context.evaluated_depsgraph_get());vs=[e.matrix_world@v.co for v in e.data.vertices]
 b1=BVHTree.FromPolygons(vs,A,all_triangles=True,epsilon=1e-5);b2=BVHTree.FromPolygons(vs,L,all_triangles=True,epsilon=1e-5)
 return len([(i,j) for i,j in b1.overlap(b2) if not set(A[i]).intersection(L[j])])
tests=[]
for amount in [0,.02,.035,.05,.065,.08]:
 for i in range(len(base)):m.data.vertices[i].co=base[i]
 for i in apron:
  pt=wv[i];fac=max(0,min(1,(.96-pt.z)/.32));fac=fac*fac*(3-2*fac)
  radial=Vector((pt.x,pt.y-.025,0))
  if radial.length>.01:m.data.vertices[i].co=base[i]+inv@(radial.normalized()*amount*fac)
 m.data.update();bpy.context.view_layer.update()
 r={'offsetMaxM':amount}
 for clip in ['RB_CMU_Walk_07_04_Planted','RB_Interact','RB_Fixing_Kneeling']:
  act=bpy.data.actions[clip];t.animation_data.action=act;lo,hi=map(int,act.frame_range)
  rows=[]
  for f in range(lo,hi+1,2):s.frame_set(f);rows.append(measure())
  r[clip]={'max':max(rows),'median':statistics.median(rows),'total':sum(rows)}
 tests.append(r);print(r,flush=True)
(P/'apron-offset-probe.json').write_text(json.dumps(tests,indent=2))
