"""Conservative old native support graph with swept sampled real hull paths.
Overapproximated arbitrary standard jump arcs, no actual physics injection.
Never claim exhaustive bunnyhop reachability from a discrete test."""
import argparse,struct,hashlib,json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
p=argparse.ArgumentParser();p.add_argument('--bsp',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
B=a.bsp.read_bytes();assert hashlib.sha256(B).hexdigest()=='5f5adacdf02de710e69715978cb7160fd1800d841a316ccb8923a40571c215a5'
l=lambda i:B[(q:=struct.unpack_from('<ii',B,4+i*8))[0]:q[0]+q[1]]
P=np.array(list(struct.iter_unpack('<4fi',l(1))),float);C=np.array(list(struct.iter_unpack('<Ihh',l(9))),np.int32);M=list(struct.iter_unpack('<9f7i',l(14)))
def batch(q,h):
 q=np.array(q,float).reshape(-1,3);n=np.full(len(q),M[0][9+h],np.int32)
 while (n>=0).any():
  ix=np.flatnonzero(n>=0);cur=C[n[ix]];pl=P[cur[:,0]];dot=(pl[:,:3]*q[ix]).sum(1)-pl[:,3];n[ix]=np.where(dot>=0,cur[:,1],cur[:,2])
 return n
xs=np.arange(264,637,9);ys=np.arange(-864,270,9);zs=np.arange(36.03,183.1,3.0)
q=np.array([(x,y,z) for x in xs for y in ys for z in zs]);below=q.copy();below[:,2]-=3;S=q[(batch(q,1)==-1)&(batch(below,1)==-2)]
tree=cKDTree(S[:,:2]);seen=set(np.flatnonzero(S[:,2]<42));parents={};T=np.linspace(0,1,31);tested=0;passes=0
def reach(j,ii):
 global tested
 if not ii:return None
 A=S[ii,None,:];B=S[j][None,None,:];delta=B-A;t=T[None,:,None];base=A+delta*t;d=delta[:,0,2];amp=np.array([0,12,24,36,48])
 # vary apex but never exceed +49 standing center relative to start; include
 # jump arc paths with standing and crouch hull (center offset -18).
 arc=base[:,None,:,:].copy()+np.stack([np.zeros((len(ii),len(amp),len(T))),np.zeros((len(ii),len(amp),len(T))),np.broadcast_to(amp[None,:,None]*4*T[None,None,:]*(1-T[None,None,:]),(len(ii),len(amp),len(T)))],axis=3)
 okay=(arc[:,:,:,2].max(axis=2)-A[:,:,2])<=49
 flat=arc[okay];tested+=len(flat)
 if not len(flat):return None
 stand=(batch(flat,1).reshape(len(flat),-1)==-1).all(1)
 # All intermediate points can fit crouch if standing fails, an overestimate.
 c=flat.copy();c[:,:,2]-=18;crouch=(batch(c,3).reshape(len(flat),-1)==-1).all(1)
 good=np.flatnonzero(stand|crouch)
 if len(good):ix=np.argwhere(okay)[good[0]];return ii[int(ix[0])]
 return None
for iteration in range(8):
 added=[]
 for j in range(len(S)):
  if j in seen:continue
  ii=[i for i in tree.query_ball_point(S[j,:2],200) if i in seen and S[j,2]-S[i,2]<=48]
  # try nearest possible support first, but evaluate all if needed.
  ii.sort(key=lambda i:np.linalg.norm(S[j]-S[i]))
  found=None
  for k in range(0,len(ii),48):
   found=reach(j,ii[k:k+48])
   if found is not None:break
  if found is not None:parents[j]=found;added.append(j)
 seen.update(added);passes+=1;print('iteration',iteration,'added',len(added),'tested arcs',tested,'max',S[list(seen),2].max(),flush=True)
 if not added:break
highest=max(seen,key=lambda i:S[i,2]);chain=[S[highest].tolist()];n=highest
while n in parents:n=parents[n];chain.append(S[n].tolist())
proof=dict(status='sampled-conservative-support-graph',supportNodes=len(S),reachableNodes=len(seen),testedArcs=tested,iterations=passes,highestReachableCenterNative=float(S[highest,2]),exampleHighestPathNative=chain[::-1],nativeJumpCenterApexBound=49,warning='Sampled standing/crouch arcs deliberately overestimate and are not actual engine physics. No exhaustive trick reachability claim.')
np.savez_compressed(a.out.with_suffix('.npz'),reachable=S[list(seen)],allSupport=S);a.out.write_text(json.dumps(proof,indent=2)+'\n');print(proof)
