"""Fit source-authored secondary tail motion; no invented captured motion.
Pure source geometry, no game/renderer/native acceptance. Fixed segment lengths,
anchor to pelvis and exact original mesh; linear skin across adjacent bones.
"""
import json,numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
S=json.loads(Path('sari-feline-rest.exact-source.json').read_text())
V=np.array(S['tail']['rest']).reshape(-1,3);V[:,1]-=.065
F=np.array(S['tail']['flex']);I=np.array(S['tail']['indices']).reshape(-1,3)
# Source flex radius is the authoritative deformation parameter, not guessed
# vertex ordering. Cross-section centers are weighted along that radius.
K=np.linspace(.075,.98,9)
centers=[]
for k in K:
 w=np.exp(-((F-k)/.045)**2)
 centers.append(np.average(V,axis=0,weights=w))
C=np.array(centers);N=len(C)-1
D=np.diff(C,axis=0);L=np.linalg.norm(D,axis=1)
assert np.all(L>.025)
# Each vertex is pelvis or blends two adjacent bones. Root geometry remains
# attached to pelvis, with exact t<.055 pelvis bind rather than a loose tail.
W=np.zeros((len(V),N+1))
for i,t in enumerate(F):
 if t<=.055:W[i,0]=1;continue
 if t<K[0]:
  f=(t-.055)/(K[0]-.055);W[i,0]=1-f;W[i,1]=f;continue
 x=np.clip(np.searchsorted(K,t,side='right')-1,0,N-1)
 f=np.clip((t-K[x])/(K[x+1]-K[x]),0,1)
 if x==N-1:W[i,x+1]=1
 else:W[i,x+1]=1-f;W[i,x+2]=f
assert np.max(abs(W.sum(1)-1))<1e-10
def motion(phase,pose):
 k=.095 if pose=='run' else .052
 u=F*F
 return V+np.c_[np.sin(phase-3.4*F)*k*u,np.full_like(F,.29 if pose=='kneel' else .12 if pose=='jump' else .025)*u,np.cos(phase-2.1*F)*.024*u]
def deform(r):
 R=Rotation.from_rotvec(r.reshape(N,3)).as_matrix()
 P=[C[0]];world=[];M=np.eye(3)
 for i in range(N):
  M=M@R[i];world.append(M.copy());P.append(P[-1]+M@D[i])
 P=np.array(P);out=W[:,0,None]*V
 for i in range(N):out+=W[:,i+1,None]*((V-C[i])@world[i].T+P[i])
 return out,P
E=np.unique(np.sort(np.vstack([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),axis=1),axis=0)
base=np.linalg.norm(V[E[:,1]]-V[E[:,0]],axis=1);good=base>1e-5
assert np.max(abs(deform(np.zeros(N*3))[0]-V))<1e-10
rows=[];tracks={}
for pose in ['idle','walk','run','kneel','jump']:
 samples=[];params=np.zeros(N*3)
 for phase in np.linspace(0,2*np.pi,17):
  target=motion(phase,pose)
  def loss(r):
   p,_=deform(r)
   # Full exact source mesh approximation; tiny regularization suppresses
   # needless twist rather than allowing a disconnected float or scaled bone.
   return np.r_[(p-target).reshape(-1),r*.013]
  fit=least_squares(loss,params,max_nfev=12,ftol=1e-6,gtol=1e-6,xtol=1e-6)
  params=fit.x;out,P=deform(params)
  err=np.linalg.norm(out-target,axis=1)
  exactL=np.max(abs(np.linalg.norm(np.diff(P,axis=0),axis=1)-L))
  ed=np.linalg.norm(out[E[:,1]]-out[E[:,0]],axis=1)
  stretch=float(np.max(abs(ed[good]-base[good])))
  assert exactL<1e-9 and np.max(np.linalg.norm(out[F<=.055]-V[F<=.055],axis=1))<1e-9
  samples.append(dict(phase=float(phase),rmsMeters=float(np.sqrt(np.mean(err**2))),maxMeters=float(max(err)),edgeChangeMeters=stretch,jointLengthDeviationMeters=float(exactL),localRotationVectors=params.reshape(N,3).tolist()))
 tracks[pose]=samples
 rows.append(dict(pose=pose,samples=len(samples),maxRmsMeters=max(x['rmsMeters'] for x in samples),maxMeters=max(x['maxMeters'] for x in samples),maxEdgeChangeMeters=max(x['edgeChangeMeters'] for x in samples),maxBoneLengthDeviationMeters=max(x['jointLengthDeviationMeters'] for x in samples)))
 print(rows[-1],flush=True)
proof=dict(status='source-only-fit-not-native',scope='Original authored secondary motion sampled in pure source geometry; no captured tail animation claim; exact original source vertex rest; fixed-length rigid chain anchored to pelvis; full native collision/art gates pending.',boneCount=N,sourceVertexCount=len(V),sourceTriangleCount=len(I),rootPelvisOnlyVertices=int((F<=.055).sum()),jointCentersSourceCoordinates=C.tolist(),jointLengthsMeters=L.tolist(),weights=W.tolist(),motionSamples=tracks,summary=rows)
Path('sari-tail-rigid-source-fit.pending.json').write_text(json.dumps(proof,indent=2))
