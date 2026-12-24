"""Offline source geometry QA of the real exported body parts, evaluated in
recorded authored actions. Triangle crossings are a diagnostic (not pixel
visibility/renderer acceptance); report knee and all crossings separately.
"""
import bpy,sys,pathlib,json
from mathutils.bvhtree import BVHTree
root=pathlib.Path(sys.argv[-2]);out=pathlib.Path(sys.argv[-1]);rows=[];trader='--trader' in sys.argv;parts=json.loads((root/'parts-report.json').read_text());partfiles=[next(p['file'] for p in parts if p['material']==n) for n in (('atelier_mat_00','atelier_mat_03') if trader else ('atelier_mat_03','atelier_mat_04'))]
def imported(file):
 prior=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(file.resolve()));new=set(bpy.data.objects)-prior
 rig=next(o for o in new if o.type=='ARMATURE');mesh=next(o for o in new if o.type=='MESH' and any(x.type=='ARMATURE' for x in o.modifiers));return rig,mesh
for clip in (['Idle_Loop','Walk_Loop','CMU_Turn_90','Interact'] if trader else ['UAL2_Idle_FoldArms_Loop','Walk_Loop','CMU_Turn_90','Fixing_Kneeling']):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 rig,full=imported(root/'clean'/('anim-'+clip+'.glb'));bpy.data.objects.remove(full,do_unlink=True)
 action=rig.animation_data.action;assert action
 meshes=[]
 for part in partfiles:
  other,m=imported(root/part);assert set(other.data.bones.keys())==set(rig.data.bones.keys())
  for n in other.data.bones.keys():assert max(abs(x-y) for r1,r2 in zip(other.data.bones[n].matrix_local,rig.data.bones[n].matrix_local) for x,y in zip(r1,r2))<1e-4,n
  matrix=m.matrix_world.copy();m.parent=rig;m.matrix_world=matrix
  mod=next(x for x in m.modifiers if x.type=='ARMATURE');mod.object=rig
  bpy.data.objects.remove(other,do_unlink=True);meshes.append(m)
 lo,hi=action.frame_range;sample=[]
 for k in range(9):
  frame=round(lo+(hi-lo)*k/8);bpy.context.scene.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  data=[]
  for m in meshes:
   ev=m.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();vs=[ev.matrix_world@v.co for v in me.vertices];fs=[tuple(t.vertices) for t in me.loop_triangles];tree=BVHTree.FromPolygons(vs,fs,all_triangles=True);centers=[sum((vs[i] for i in tri),vs[tri[0]]*0)/3 for tri in fs];data.append((tree,centers));ev.to_mesh_clear()
  overlaps=data[0][0].overlap(data[1][0]);knee=[rig.matrix_world@rig.pose.bones['lowerleg01.'+side].head for side in ('L','R')];near=[(i,j) for i,j in overlaps if min((data[0][1][i]-x).length for x in knee)<.18];sample.append(dict(frame=frame,totalPairs=len(overlaps),kneePairs=len(near)))
 rows.append(dict(clip=clip,samples=sample,totalPairs=sum(x['totalPairs'] for x in sample),kneePairs=sum(x['kneePairs'] for x in sample)))
 print('QA',clip,rows[-1]['totalPairs'],rows[-1]['kneePairs'],flush=True)
out.write_text(json.dumps(dict(scope='Triangle intersections in imported real exported posed glTF body parts, not raster visibility',mode='trader-body-jacket' if trader else 'guard-underlayer-armor',root=root.name,clips=rows,totalPairs=sum(x['totalPairs'] for x in rows),kneePairs=sum(x['kneePairs'] for x in rows)),indent=2)+'\n')
