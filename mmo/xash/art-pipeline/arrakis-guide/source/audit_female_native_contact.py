import sys,json,hashlib,math,statistics
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'clerk-rigid-next'));from audit_native_skin import Mdl
D=P/'worker-native';m=Mdl(D/'worker-weighted.mdl');index={b['name']:n for n,b in enumerate(m.bones)};result={}
for seq,which in [(1,'walk'),(13,'turn')]:
 s=m.seqs[seq];q=json.loads((D/('female-'+which+'-proof.json')).read_text());c=json.loads((D/('female-'+which+'-calibrated-proof.json')).read_text());N=s['frames'];assert N==q['frames'][1]+1;gs=[m.globals(m.values(s,float(f))) for f in range(N)];rows=[]
 for f,g in enumerate(gs):
  vs=m.skin(g);Pmt=g[:,:3,3]/36;rows.append(dict(frame=f,hip=Pmt[index['Bip01 Pelvis']].tolist(),toe={side:Pmt[index['Bip01 '+side+' Toe0']].tolist() for side in ['L','R']},soleM=min(float(v[:,2].min())/36 for v in vs)))
 def toNative(a):return [-a[0],a[2],a[1]-c['measuredSoleMedianShiftM']]
 toeErr=max(math.dist(toNative(x[side]),r['toe'][side]) for x,r in zip(c['calibratedToe'],rows) for side in ['L','R']);assert toeErr<.0005,toeErr
 res=dict(sourceFBXSHA256=q['sourceFBXSHA256'],calibratedGLBSha256=c['sha256'],nativeFrameCount=N,nativeDurationS=(N-1)/s['fps'],nativeSourceToeMaxErrorM=toeErr,soleRangeM=[min(r['soleM'] for r in rows),max(r['soleM'] for r in rows)])
 if which=='walk':
  stride=q['nativeStrideM'];core={};cycle=N-1
  # Original author source trajectories: low horizontal world velocity and down toe. L stance frames 11..21; R stance crosses loop frames 26..39 (0..9).
  for side,(a,b) in {'L':(11,21),'R':(26,39)}.items():
   pts=[]
   for n in range(a+1,b):
    p=rows[n%cycle]['toe'][side];pts.append([p[0],p[1]+n*stride/cycle,p[2]])
   center=[statistics.median(v[k] for v in pts) for k in range(3)];core[side]=dict(driftM=max(math.dist(p[:2],center[:2]) for p in pts),medianVelocityMps=statistics.median(math.dist(x[:2],y[:2])*24 for x,y in zip(pts,pts[1:])),toeHeightRangeM=[min(v[2] for v in pts),max(v[2] for v in pts)])
  res.update(strideM=stride,coreContact=core,toeCycleEndpointM=max(math.dist(rows[0]['toe'][a],rows[-1]['toe'][a]) for a in ['L','R']))
 else:
  for a,b,key in [('Bip01 L Thigh','Bip01 R Thigh','hip'),('Bip01 L UpperArm','Bip01 R UpperArm','shoulder')]:
   v=np.array([g[index[a],:2,3]-g[index[b],:2,3] for g in gs]);h=np.rad2deg(np.unwrap(np.arctan2(v[:,1],v[:,0])));h-=h[0];res[key+'InPlaceEndpointDeg']=float(h[-1]);res[key+'NaturalSourceSwayMaxDeg']=float(abs(h).max());assert abs(h[-1])<2,(key,h[-1])
  res['runtimeRecordedHeadingDeg']=q['runtimeHeadingDeg']
 res['rows']=rows;result[which]=res;print(which,{k:v for k,v in res.items() if k not in ['rows','runtimeRecordedHeadingDeg']})
result['mdlSha256']=hashlib.sha256((D/'worker-weighted.mdl').read_bytes()).hexdigest();(D/'female-native-contact-proof.json').write_text(json.dumps(result,indent=2))
