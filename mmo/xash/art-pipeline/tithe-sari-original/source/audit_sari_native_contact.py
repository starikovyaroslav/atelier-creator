import json,sys,hashlib,statistics,math
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from audit_native_skin import Mdl
root=Path(sys.argv[1]);out=root/'contact-proof.json';m=Mdl(root/'worker-weighted.mdl');index={b['name']:i for i,b in enumerate(m.bones)};source={r['clip']:r for r in json.loads((root/'source-rigid-proof.json').read_text())};orig=json.loads(Path('../mara-native/cmu-planted-proof.json').read_text());turn=json.loads(Path('../mara-native/turn-ground-proof.json').read_text());res={}
for k,name in [(1,'Walk_Loop'),(13,'CMU_Turn_90')]:
 seq=m.seqs[k];s=source[name]['poseRows'];N=seq['frames'];assert len(s)==N
 rows=[]
 for t in range(N):
  g=m.globals(m.values(seq,float(t)));v=m.skin(g);P=g[:,:3,3]/36;rows.append(dict(frame=t,hip=P[index['spine05']].tolist(),toe={side:P[index['toe1-1.'+side]].tolist() for side in ['L','R']},soleM=min(float(x[:,2].min())/36 for x in v)))
 def toNative(a):return [a[0],-a[2],a[1]]
 toeError=max(math.dist(toNative(x['toes'][side]),r['toe'][side]) for x,r in zip(s,rows) for side in ['L','R']);hipError=max(math.dist(toNative(x['hip']),r['hip']) for x,r in zip(s,rows));sole=[min(r['soleM'] for r in rows),max(r['soleM'] for r in rows)]
 entry=dict(sourceFrameRange=source[name]['sourceFrameRange'],sourceAbsoluteTimeRangeS=source[name]['sourceAbsoluteTimeRangeS'],rebasedTimeRangeS=source[name]['rebasedTimeRangeS'],nativeFrameCount=N,nativeDurationS=(N-1)/seq['fps'],nativeSourceToeMaxErrorM=toeError,nativeSourceHipMaxErrorM=hipError,soleRangeM=sole,maxWristCorrectionDeg=source[name]['maxWristCorrectionDeg'])
 if k==1:
  stride=orig['nativeActorStrideM']*source[name]['anatomicalLengthRatio'];endpoints=max(math.dist(rows[0]['toe'][s],rows[-1]['toe'][s]) for s in ['L','R']);core={}
  for side,(a,b) in orig['stanceContactWindowsZeroBasedUnwrapped'].items():
   points=[]
   for n in range(a+2,b-1):
    p=rows[n%(N-1)]['toe'][side];points.append([p[0],p[1]-n*stride/(N-1)])
   center=[statistics.median(v[k] for v in points) for k in [0,1]];core[side]=dict(driftM=max(math.dist(p,center) for p in points),medianVelocityMps=statistics.median(math.dist(x,y)*24 for x,y in zip(points,points[1:])))
  entry.update(strideM=stride,coreContact=core,toeCycleEndpointM=endpoints)
 else:
  # Compare exact recorded heading from pelvis forward, removing starting angle.
  gs=[m.globals(m.values(seq,float(t))) for t in range(N)];left=index['upperarm01.L'];right=index['upperarm01.R'];v=[g[left,:2,3]-g[right,:2,3] for g in gs];h=np.rad2deg(np.unwrap(np.arctan2(np.array(v)[:,1],np.array(v)[:,0])));h-=h[0];reference=np.array(turn['heading']);entry.update(compensatedClipShoulderHeadingDeg=h.tolist(),originalCaptureHeadingDeg=reference.tolist(),maxCompensatedShoulderHeadingAbsDeg=float(np.max(abs(h))),runtimeRecordedHeadingDeg=reference.tolist(),scope='In-place captured turn; controller must apply original heading curve, not double-turn mesh.')
 entry['rows']=rows;entry['nativeRootRotationDeviationMax']=max(float(np.max(abs(m.globals(m.values(seq,float(t)))[index['root'],:3,:3]@m.bind()[index['root'],:3,:3].T-np.eye(3)))) for t in range(N));res[name]=entry;print(name,{k:v for k,v in entry.items() if k not in ('rows','headingDeg','originalCaptureHeadingDeg')},flush=True)
out.write_text(json.dumps(res,indent=2))
