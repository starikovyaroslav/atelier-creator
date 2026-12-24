"""Small two-bone IK correction to physically plant toes during recorded
CMU 07_04 stance, not an authored gait. Preserve captured upper body,
hip, vertical sway, contact timings, duration and roll. Input is exact
ground-calibrated human walk candidate. Output keeps all other GLBs intact.
Usage: blender -b -t 2 --python-exit-code 1 --python this.py -- WORKDIR
"""
import bpy,sys,pathlib,json,math,statistics,hashlib,struct
from mathutils import Vector,Matrix
P=pathlib.Path(sys.argv[-1])
report=json.loads((P/'cmu-walk-proof.json').read_text())
assert report['source']=='CMU 07_04 slow walk'
bpy.ops.wm.open_mainfile(filepath=str((P/'worker-rig-cmu-walk.blend').resolve()))
scene=bpy.context.scene
t=next(o for o in scene.objects if o.type=='ARMATURE')
m=next(o for o in scene.objects if o.type=='MESH')
original=bpy.data.actions['RB_CMU_Walk_07_04']
act=original.copy();act.name='RB_CMU_Walk_07_04_Planted';t.animation_data.action=act
lo,hi=map(int,act.frame_range);N=hi-lo
assert N==35 and len(report['sourceFrames'])==36
p=lambda n:t.pose.bones[n]
S=report['sourceFrames'];g0=json.loads((P/'gait-samples.json').read_text())
stride=float(report['contactDerivedStrideM']) # per-rig measured previous contact-derived stride
# Contact windows are read from actual source toe velocity (<.25m/s).
# Source right stance wraps around the loop; unwrapped contact indices
# 19..37 preserve a single world foot during its physical planted phase.
contact={'L':(2,21),'R':(19,38)}
for side,(start,end) in contact.items():
 name={'L':'LeftToe','R':'RightToe'}[side]
 for j in range(start,end):
  i=j%N
  assert math.dist(S[i][name][:2],S[i+1][name][:2])*24<.50
# Toe world at frame j, including simulated native forward translation.
def projected(g,side,j):
 pos=Vector(g[j%N][f'Bip01 {side} Toe0'])
 pos.y-=j*stride/N
 return pos
def weight(j,a,b):
 # Taper one frame at contact acquisition/release; preserve foot roll.
 return min(1.0,(j-a)/2,(b-j)/2)
anchors={}
for side,(start,end) in contact.items():
 pts=[projected(g0,side,j) for j in range(start+2,end-1)]
 anchors[side]=Vector((statistics.median(v.x for v in pts),statistics.median(v.y for v in pts),0))
def correction(side,i):
 start,end=contact[side]
 j=next((k for k in range(start,end+1) if k%N==i%N),None)
 if j is None:return Vector()
 v=anchors[side]-projected(g0,side,j);v.z=0
 return v*weight(j,start,end)
names={s:[f'Bip01 {s} {n}' for n in ['Thigh','Calf','Foot','Toe0']] for s in contact}
poses={}
# Collect untouched pose matrices before key edits.
for i in range(N+1):
 scene.frame_set(lo+i);bpy.context.view_layer.update()
 poses[i]={s:[p(n).matrix.copy() for n in ns] for s,ns in names.items()}
world=t.matrix_world;inv=world.inverted();worldinv=inv.to_3x3()
def pose_with_location(rot,loc):
 result=rot.to_4x4();result.translation=loc;return result
def aim(original,a,b,goalA,goalB):
 return pose_with_location((b-a).rotation_difference(goalB-goalA).to_matrix()@original.to_3x3(),goalA)
moves=[];clamps=[]
for i in range(N+1):
 scene.frame_set(lo+i);bpy.context.view_layer.update()
 for side,ns in names.items():
  delta=correction(side,i);moves.append(delta.length)
  if delta.length<1e-8:continue
  M,Kmat,Emat,Tmat=poses[i][side]
  A,K,E=M.translation,Kmat.translation,Emat.translation
  E1=E+worldinv@delta
  l1,l2=(K-A).length,(E-K).length
  axis=(E1-A).normalized();d=(E1-A).length
  wanted=d;d=max(abs(l1-l2)+1e-5,min(l1+l2-1e-5,d));E1=A+axis*d
  clamps.append(wanted-d)
  a=(l1*l1-l2*l2+d*d)/(2*d);h=max(l1*l1-a*a,0)**.5
  pole=(K-A)-axis*(K-A).dot(axis)
  assert pole.length>1e-6
  K1=A+axis*a+pole.normalized()*h
  for n,matrix in zip(ns[:3],[aim(M,A,K,A,K1),aim(Kmat,K,E,K1,E1),pose_with_location(Emat.to_3x3(),E1)]):
   pb=p(n);pb.matrix=matrix;bpy.context.view_layer.update()
   pb.keyframe_insert('rotation_quaternion',frame=lo+i)
# Sample actual corrected skeleton and actual deformed mesh (not targets).
g=[];knee=[];sole=[];toeOrient=[]
for i in range(N+1):
 scene.frame_set(lo+i);bpy.context.view_layer.update()
 row={}
 angles={}
 for side,ns in names.items():
  ps=[world@p(n).head for n in ns]
  row[ns[2]]=list(ps[2]);row[ns[3]]=list(ps[3])
  angles[side]=180-math.degrees((ps[0]-ps[1]).angle(ps[2]-ps[1]))
  toeOrient.append(math.degrees(p(ns[3]).matrix.to_quaternion().rotation_difference(poses[i][side][3].to_quaternion()).angle))
 e=m.evaluated_get(bpy.context.evaluated_depsgraph_get())
 sole.append(min((e.matrix_world@v.co).z for v in e.data.vertices))
 g.append(row);knee.append(angles)
def measure(data):
 core=[];all=[];drifts={}
 for side,(a,b) in contact.items():
  arr=[projected(data,side,j) for j in range(a,b+1)]
  center=anchors[side]
  drift=[math.hypot(v.x-center.x,v.y-center.y) for v in arr]
  drifts[side]={'maxM':max(drift),'medianM':statistics.median(drift),'coreMaxM':max(drift[2:-2])}
  for j in range(a,b):
   v,w=projected(data,side,j),projected(data,side,j+1)
   vel=math.hypot(v.x-w.x,v.y-w.y)*24
   all.append(vel)
   if a+2<=j and j+1<=b-2:core.append(vel)
 return {'allSourceContactMedianMps':statistics.median(all),'allSourceContactMaxMps':max(all),'coreMedianMps':statistics.median(core),'coreMaxMps':max(core),'anchors':drifts}
before,after=measure(g0),measure(g)
end=max((Vector(g[0][n])-Vector(g[-1][n])).length for n in g[0])
assert max(moves)<.10,max(moves)
assert after['allSourceContactMedianMps']<before['allSourceContactMedianMps']*.65,(before,after)
assert after['coreMedianMps']<.06,after
assert end<.002,end
assert max(abs(z) for z in sole)<.04,sole
assert max(v[k] for v in knee for k in v)<73,knee
pout=P/'clean'/'anim-CMU_Walk_07_04_Planted.glb'
bpy.ops.object.select_all(action='DESELECT');t.select_set(True);m.select_set(True);bpy.context.view_layer.objects.active=t
scene.frame_start=lo;scene.frame_end=hi;scene.frame_set(lo)
bpy.ops.export_scene.gltf(filepath=str(pout.resolve()),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,export_skins=True,export_image_format='AUTO')
b=pout.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);assert len(j['animations'])==1
duration=max(j['accessors'][z['input']]['max'][0] for z in j['animations'][0]['samplers'])-min(j['accessors'][z['input']]['min'][0] for z in j['animations'][0]['samplers'])
assert abs(duration-N/24)<.04
r=json.loads((P/'clean-report.json').read_text())
for item in r['clips']:
 if item['source']=='Walk_Loop':
  item.update(file=pout.name,duration=duration,sha256=hashlib.sha256(b).hexdigest(),actualSource='CMU 07_04 captured slow walk, bounded source contact toe planting')
(P/'clean-report.json').write_text(json.dumps(r,indent=2))
(P/'gait-samples.json').write_text(json.dumps(g,indent=2))
proof={'status':'pass','source':'CMU 07_04 slow walk','sourceFrames':[lo,hi],'duration':duration,'stanceContactWindowsZeroBasedUnwrapped':contact,'nativeActorStrideM':stride,'prior':before,'planted':after,'maxCorrectionM':max(moves),'maxReachClampM':max(map(abs,clamps)),'loopToeAndAnkleEndpointErrorM':end,'skinnedSoleRangeM':[min(sole),max(sole)],'targetKneeDegrees':{s:{'min':min(v[s] for v in knee),'median':statistics.median(v[s] for v in knee),'max':max(v[s] for v in knee)} for s in names},'maxToeWorldOrientationChangeDeg':max(min(a,360-a) for a in toeOrient),'scope':'Actual source contact intervals, two-bone IK x/y translation only; captured hip, upper body, roll and other sequences retained. Native witness pending.'}
(P/'cmu-planted-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str((P/'worker-rig-cmu-planted.blend').resolve()))
print(json.dumps(proof,indent=2))
