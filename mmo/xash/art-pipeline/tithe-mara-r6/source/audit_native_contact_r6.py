"""Measure actual native planted gait and source trajectory preservation."""
import json,sys,hashlib,statistics,math
from pathlib import Path
import numpy as np
from audit_native_skin import Mdl
root=Path(sys.argv[1]);out=Path(sys.argv[2]);m=Mdl(root/'worker-weighted.mdl');index={b['name']:i for i,b in enumerate(m.bones)}
proof=json.loads((root/'source-rigid-proof.json').read_text());source={r['clip']:r for r in proof}
orig=json.loads(Path('baseline/mara-native/cmu-planted-proof.json').read_text());stride=orig['nativeActorStrideM']
res={}
for k,name in [(1,'Walk_Loop'),(13,'CMU_Turn_90')]:
 seq=m.seqs[k];s=source[name]['poseRows'];N=seq['frames'];assert len(s)==N
 rows=[]
 for t in range(N):
  g=m.globals(m.values(seq,float(t)));v=m.skin(g);P=g[:,:3,3]/36;rows.append(dict(frame=t,hip=P[index['Bip01 Pelvis']].tolist(),toe={side:P[index['Bip01 '+side+' Toe0']].tolist() for side in ['L','R']},soleM=min(float(x[:,2].min())/36 for x in v)))
 # clip root is yaw-normalized (native x=-gltf x, native y=gltf z, native z=gltf y)
 def toNative(a):return [-a[0],a[2],a[1]]
 toeError=max(math.dist(toNative(x['toes'][side]),r['toe'][side]) for x,r in zip(s,rows) for side in ['L','R']);hipError=max(math.dist(toNative(x['hip']),r['hip']) for x,r in zip(s,rows))
 # Native cycle compiler closes ending pose on loop. Source endpoints planted exact.
 sole=[min(r['soleM'] for r in rows),max(r['soleM'] for r in rows)]
 entry=dict(sourceFrameRange=source[name]['sourceFrameRange'],sourceAbsoluteTimeRangeS=source[name]['sourceAbsoluteTimeRangeS'],rebasedTimeRangeS=source[name]['rebasedTimeRangeS'],nativeFrameCount=N,nativeDurationS=(N-1)/seq['fps'],nativeSourceToeMaxErrorM=toeError,nativeSourceHipMaxErrorM=hipError,soleRangeM=sole,maxWristCorrectionDeg=source[name]['maxWristCorrectionDeg'])
 if k==1:
  endpoints=max(math.dist(rows[0]['toe'][s],rows[-1]['toe'][s]) for s in ['L','R']);core={}
  for side,(a,b) in orig['stanceContactWindowsZeroBasedUnwrapped'].items():
   points=[]
   for n in range(a+2,b-1):
    p=rows[n%(N-1)]['toe'][side];points.append([-p[0],-p[1]-n*stride/(N-1)])
   center=[statistics.median(v[k] for v in points) for k in [0,1]];core[side]=dict(driftM=max(math.dist(p,center) for p in points),medianVelocityMps=statistics.median(math.dist(x,y)*24 for x,y in zip(points,points[1:])))
  entry.update(strideM=stride,coreContact=core,toeCycleEndpointM=endpoints)
 entry['rows']=rows;res[name]=entry;print(name,{k:v for k,v in entry.items() if k!='rows'},flush=True)
out.write_text(json.dumps(res,indent=2))
