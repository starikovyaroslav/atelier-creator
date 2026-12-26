"""Conservative whole native Shift support envelope, not a gameplay claim.
Use deliberately generous horizontal reach and no interposing-wall checks;
reject low decorative outside old player solid margin if uncertain."""
import struct,hashlib,json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from collections import deque
P=Path('hive-r17/hive-shift-v58-r17-queue-resident-checked-dist/xash/shift/hive_shift_vii_art.bsp');B=P.read_bytes();sha=hashlib.sha256(B).hexdigest();assert sha=='6b7feb67d24bf173ef5f0911fba161e4083ec87a5eb1367a359181a8dcd191e0';l=lambda i:B[(q:=struct.unpack_from('<ii',B,4+i*8))[0]:q[0]+q[1]]
P=np.array(list(struct.iter_unpack('<4fi',l(1))),float);C=np.array(list(struct.iter_unpack('<Ihh',l(9))),np.int32);M=list(struct.iter_unpack('<9f7i',l(14)))
def batch(q,h):
 q=np.array(q,float).reshape(-1,3);n=np.full(len(q),M[0][9+h],np.int32)
 while (n>=0).any():
  ix=np.flatnonzero(n>=0);cur=C[n[ix]];pl=P[cur[:,0]];dot=(pl[:,:3]*q[ix]).sum(1)-pl[:,3];n[ix]=np.where(dot>=0,cur[:,1],cur[:,2])
 return n
# Sample both standing and crouch support with 9u xy, 3u z.
xs=np.arange(-637,638,9);ys=np.arange(-995,996,9);zs=np.arange(18.03,558.1,3.)
support=[]
for z in zs:
 for hull,half in [(1,36),(3,18)]:
  X,Y=np.meshgrid(xs,ys);q=np.column_stack((X.ravel(),Y.ravel(),np.full(X.size,z)));below=q.copy();below[:,2]-=3
  good=(batch(q,hull)==-1)&(batch(below,hull)==-2)
  if good.any():
   pos=q[good];pos[:,2]+=36-half # compare feet+36 centers
   support.append(pos)
S=np.unique(np.round(np.concatenate(support),3),axis=0)
tree=cKDTree(S[:,:2]);seen=set(np.flatnonzero(S[:,2]<42));queue=deque(seen);parents={}
# Ignoring source wall blockages (overestimates). Assume up to 52u ascent,
# more than observed native ordinary jump; 180u horizontal movement.
while queue:
 i=queue.popleft()
 for j in tree.query_ball_point(S[i,:2],180):
  if j not in seen and S[j,2]-S[i,2]<=52:
   seen.add(j);parents[j]=i;queue.append(j)
R=S[list(seen)];high=max(seen,key=lambda i:S[i,2]);chain=[S[high].tolist()];i=high
while i in parents:i=parents[i];chain.append(S[i].tolist())
main=R[(np.abs(R[:,0])<=265)&(R[:,1]>=-990)&(R[:,1]<=278)]
proof=dict(status='conservative-sampled-support-graph-not-engine-truth',baseSHA=sha,sampledSupport=len(S),reachableSupport=len(R),globalHighestCenterU=float(R[:,2].max()),axisHighestCenterU=float(main[:,2].max()),maxAscentU=52,maxHorizU=180,globalHighestChain=chain[::-1],criticalConservativeHeadU=float(max(R[:,2].max(),main[:,2].max())+52+36+9),warning='sampled graph ignores interposing walls and may overestimate; no exhaustive arbitrary trick reachability; native jump/crouch actual still required')
Path('hive-r18/authority-reach.proof.json').write_text(json.dumps(proof,indent=2)+'\n');np.savez_compressed('hive-r18/authority-reach.npz',allSupport=S,reachable=R);print(proof)
