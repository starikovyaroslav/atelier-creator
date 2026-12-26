"""Strict old physical hull margin check at every sampled original Blender
surface: no reliance on high unreachable claims, no collision mutations."""
import struct,json,hashlib
from pathlib import Path
import numpy as np
R=Path('hive-r18');B=Path('hive-r17/hive-shift-v58-r17-queue-resident-checked-dist/xash/shift/hive_shift_vii_art.bsp').read_bytes();sha=hashlib.sha256(B).hexdigest();assert sha=='6b7feb67d24bf173ef5f0911fba161e4083ec87a5eb1367a359181a8dcd191e0';l=lambda i:B[(q:=struct.unpack_from('<ii',B,4+i*8))[0]:q[0]+q[1]]
P=np.array(list(struct.iter_unpack('<4fi',l(1))),float);N=np.array([n[:3] for n in struct.iter_unpack('<i2h6h2H',l(5))],np.int32);C=np.array(list(struct.iter_unpack('<Ihh',l(9))),np.int32);leaf=np.array(list(struct.iter_unpack('<ii6h2H4B',l(10))),np.int32)[:,0];M=list(struct.iter_unpack('<9f7i',l(14)))
def batch(q,h):
 q=np.array(q,float).reshape(-1,3);n=np.full(len(q),M[0][9+h],np.int32);t=N if h==0 else C
 while (n>=0).any():
  ix=np.flatnonzero(n>=0);cur=t[n[ix]];pl=P[cur[:,0]];n[ix]=np.where((pl[:,:3]*q[ix]).sum(1)>=pl[:,3],cur[:,1],cur[:,2])
 return n if h else leaf[-n-1]
def samples(pos,step=3):
 Q=[]
 for i,tri in enumerate(pos*36):
  n=max(2,int(np.ceil(max(np.linalg.norm(tri[(k+1)%3]-tri[k]) for k in range(3))/step)));uv=np.array([(a/n,b/n) for a in range(n+1) for b in range(n+1-a)]);q=tri[0]+uv[:,0,None]*(tri[1]-tri[0])+uv[:,1,None]*(tri[2]-tri[0]);Q.append(q)
 return np.concatenate(Q)
src=json.load(open(R/'kit/authority-kit-blender.proof.json'));rows=[]
for e in src['groups']:
 p=np.load(R/'kit'/(e['id']+'.npz'))['positions'];q=samples(p);v=batch(q,0);stand=batch(q,1);duck=batch(q,3);open_=v==-1;bad=open_&((stand!=-2)|(duck!=-2));ex=q[bad]
 row=dict(id=e['id'],samples=len(q),visible=int(open_.sum()),outsideOldBothHullMargin=int(bad.sum()),examples=ex[:30].tolist(),badBoundsNative=[ex.min(0).tolist(),ex.max(0).tolist()] if len(ex) else None);rows.append(row);print(row,flush=True)
supports=[]
for a in src['supports']:
 c=int(batch([np.array(a['pointNativeM'])*36],0)[0]);supports.append({**a,'contents':c})
badSupports=[a for a in supports if a['contents']!=-2];print('bad supports',badSupports,flush=True)
proof=dict(status='PASS' if not any(r['outsideOldBothHullMargin'] for r in rows) and not badSupports else 'HOLD',baseSHA=sha,rows=rows,sourceSupports=supports,badSupports=badSupports,scope='every visible sampled surface within both blocked original h1 and h3 margins, including high architecture. No free-volume blocking solids, no new clip nodes; sampled not exhaustive all tricks.')
(R/'kit/authority-kit-fit.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof['status'])
