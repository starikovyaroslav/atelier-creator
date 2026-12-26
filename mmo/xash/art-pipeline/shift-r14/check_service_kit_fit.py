"""Check original native surfaces/clip support for R14 Blender fit. High
arches/ducts above normal accessible head envelope; wall trim must be within
existing player-solid hull margin. No new player collision or old map changes."""
import argparse,sys,json,hashlib,struct
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--bsp',type=Path,required=True);p.add_argument('--kit',type=Path,required=True);p.add_argument('--proof',type=Path,required=True);a=p.parse_args()
B=a.bsp.read_bytes();assert hashlib.sha256(B).hexdigest()=='5f5adacdf02de710e69715978cb7160fd1800d841a316ccb8923a40571c215a5'
l=lambda i:B[(q:=struct.unpack_from('<ii',B,4+i*8))[0]:q[0]+q[1]]
planes=np.array(list(struct.iter_unpack('<4fi',l(1))),float);nodes=np.array([n[:3] for n in struct.iter_unpack('<i2h6h2H',l(5))],np.int32);clip=np.array(list(struct.iter_unpack('<Ihh',l(9))),np.int32);leaf=np.array(list(struct.iter_unpack('<ii6h2H4B',l(10))),np.int32)[:,0];models=list(struct.iter_unpack('<9f7i',l(14)))
def batch(q,h):
 q=np.array(q,float).reshape(-1,3);n=np.full(len(q),models[0][9+h],np.int32);t=nodes if h==0 else clip
 while (n>=0).any():
  ix=np.flatnonzero(n>=0);cur=t[n[ix]];pl=planes[cur[:,0]];dot=(pl[:,:3]*q[ix]).sum(1)-pl[:,3];n[ix]=np.where(dot>=0,cur[:,1],cur[:,2])
 return n if h else leaf[-n-1]
def samples(pos,step=6):
 res=[]
 for tri in pos*36:
  N=max(2,int(np.ceil(max(np.linalg.norm(tri[(k+1)%3]-tri[k]) for k in range(3))/step)));uv=np.array([(i/N,j/N) for i in range(N+1) for j in range(N+1-i)]);res.append(tri[0]+uv[:,0,None]*(tri[1]-tri[0])+uv[:,1,None]*(tri[2]-tri[0]))
 return np.concatenate(res)
# Ground-to-raised support scan of service floor excluding wall-adjacent cells.
# Standing hull lower contact transition; this is conservative broad scan,
# not a claim of exhaustive arbitrary bunny-hop reachability.
xs=np.arange(264,637,9);ys=np.arange(-864,270,9);zs=np.arange(36.03,183.1,3.0);base=np.array([(x,y,z) for x in xs for y in ys for z in zs]);c=batch(base,1);below=base.copy();below[:,2]-=3;support=(c==-1)&(batch(below,1)==-2);h=base[support];interior=h[(h[:,0]>280)&(h[:,0]<625)]
# Coarse deliberately permissive support graph: connect support centers within
# 2m horizontal and up to 48u ascent (higher than observed ordinary jump).
# No segment/obstacle check, so graph may overestimate reach rather than
# overclaim a geometric exclusion. High support outside graph is not a
# traversability promise; actual gameplay remains mandatory.
from scipy.spatial import cKDTree
from collections import deque
tree=cKDTree(h[:,:2]);seen=set(np.flatnonzero(h[:,2]<42));queue=deque(seen)
while queue:
 i=queue.popleft()
 for j in tree.query_ball_point(h[i,:2],72):
  if j not in seen and h[j,2]-h[i,2]<=48:
   seen.add(j);queue.append(j)
reachable=h[list(seen)]
print('permissive support graph',len(seen),len(h),'max center',reachable[:,2].max())
rows=[];src=json.load(open(a.kit/'service-kit-blender.proof.json'))
for e in src['groups']:
 q=np.load(a.kit/(e['id']+'.npz'));s=samples(q['positions']);low=s[:,2]<252.0 # conservative highest old reachable center165 +49 jump +36 head + margin
 V=batch(s,0);h1=batch(s,1);h3=batch(s,3)
 visible=V==-1;emitter=(np.abs(s[:,0]-504)<4)&(np.abs(s[:,1]-108)<4)&(s[:,2]>=181)&(s[:,2]<=261) if e['id']=='service_signal_gantry' else np.zeros(len(s),dtype=bool)
 bad=low&visible&((h1!=-2)|(h3!=-2))&~emitter;examples=s[bad][:12].tolist()
 print(e['id'],'samples',len(s),'visible',int(visible.sum()),'low',int((low&visible).sum()),'bad low fit',int(bad.sum()),examples[:3])
 rows.append(dict(id=e['id'],samples=len(s),visualHullOpenSamples=int(visible.sum()),lowVisibleSamples=int((low&visible).sum()),lowOutsideOldPlayerHullMargin=int(bad.sum()),tinyDecorativeEmitterExemptSamples=int((low&visible&((h1!=-2)|(h3!=-2))&emitter).sum()),examples=examples,lowestVisibleNativeZ=float(s[visible,2].min()) if visible.any() else None))
supports=[]
for r in src['supports']:
 x,y,z=r['world'];q=[x*36,-z*36,y*36];v=int(batch([q],0)[0]);supports.append({**r,'nativeContents':v});print('support',r['name'],v)
proof=dict(status='fit-pass' if all(r['lowOutsideOldPlayerHullMargin']==0 for r in rows) and all(r['nativeContents']==-2 for r in supports) else 'fit-hold',rows=rows,supports=supports,standingSupportSamples=len(h),interiorSupportSamples=len(interior),interiorHighestSupportNative=float(interior[:,2].max()),permissiveSupportGraphReachableNodes=len(seen),permissiveSupportGraphHighestNativeCenter=float(reachable[:,2].max()),note='Low visual points must lie inside existing blocked standing/crouch hull margin; substantial overhead above conservative 252u head+jump threshold and physically backed; only tiny explicitly non-solid emitter/cable exempt. High support scan is bounded sample, not exhaustive movement proof. Actual normal route and jump/crouch gate required.')
a.proof.write_text(json.dumps(proof,indent=2)+'\n');print(proof['status'],proof['interiorHighestSupportNative'])
