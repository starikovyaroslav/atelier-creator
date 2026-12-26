"""Separate read-only diagnosis of the existing accepted R16 motion, not a retarget.
Compare native wrist and distal digit flex against native bind and walk/talk pose."""
import sys,json,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'hive-r15'));from audit_native_skin import Mdl
M=Mdl(R.parent/'hive-r16/ivo/clerk-native/worker-weighted.mdl');names=[x['name'] for x in M.bones];bind=M.bind()
def angle(a,b):return math.degrees(math.acos(np.clip(float(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b))),-1,1)))
def summary(g,side):
 hand=names.index('Bip01 '+side+' Hand');inv=np.linalg.inv(g[hand]);out=[]
 for d in range(1,5):
  ids=[names.index('Bip01 '+side+' Finger'+str(d)+suffix) for suffix in ['','1','2']];points=np.stack([(inv@g[i])[:3,3] for i in ids]);v1=points[1]-points[0];v2=points[2]-points[1];dist=np.linalg.norm(points[-1]-points[0])/36;maxlen=(np.linalg.norm(v1)+np.linalg.norm(v2))/36;out.append([angle(v1,v2),dist/maxlen])
 # Compare native local wrist orientation to its exact bind orientation (not global alignment).
 parent=M.bones[hand]['parent'];local=np.linalg.inv(g[parent])@g[hand];bindlocal=np.linalg.inv(bind[parent])@bind[hand];R0=bindlocal[:3,:3].T@local[:3,:3];wrist=math.degrees(math.acos(np.clip((np.trace(R0)-1)/2,-1,1)));return out,wrist
result={}
for seq in [0,1,3,11,12,13]:
 s=M.seqs[seq];samples=[]
 for f in np.arange(0,s['frames']-1+.001,.5):
  g=M.globals(M.values(s,f));samples.append([summary(g,side) for side in ['L','R']])
 row={}
 for j,side in enumerate(['L','R']):
  data=np.array([a[j][0] for a in samples]);wr=np.array([a[j][1] for a in samples]);row[side]={'midFingerBendDegMedian':np.median(data[:,:,0],axis=0).tolist(),'midFingerBendDegMinMax':list(zip(data[:,:,0].min(0).tolist(),data[:,:,0].max(0).tolist())),'baseToDistalJointStraightnessMedian':np.median(data[:,:,1],axis=0).tolist(),'wristDeviationFromBindDegMedian':float(np.median(wr)),'wristDeviationRangeDeg':[float(wr.min()),float(wr.max())]}
 result[s['name']]=row
(R/'ivo-existing-idle-hand-diagnosis.json').write_text(json.dumps(dict(status='read-only accepted motion; no retarget',boneNames=[f'finger {n}' for n in range(1,5)],method='interphalangeal joint bend and MCP-to-distal joint straightness in exact native hand-local space; not fingertip collision measurement',clips=result),indent=2));print(json.dumps(result,indent=2))
