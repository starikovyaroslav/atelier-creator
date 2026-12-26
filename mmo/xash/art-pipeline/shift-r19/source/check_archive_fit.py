"""Strict standalone native physical old hull and source backing check.
Every model triangle sampled <=3 native units; no free physical barrier added."""
import struct,json,hashlib
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];B=(R.parent/'hive-r17/hive-shift-v58-r17-queue-resident-checked-dist/xash/shift/hive_shift_vii_art.bsp').read_bytes();sha=hashlib.sha256(B).hexdigest();assert sha=='6b7feb67d24bf173ef5f0911fba161e4083ec87a5eb1367a359181a8dcd191e0';l=lambda i:B[(q:=struct.unpack_from('<ii',B,4+i*8))[0]:q[0]+q[1]]
P=np.array(list(struct.iter_unpack('<4fi',l(1))),float);N=np.array([n[:3] for n in struct.iter_unpack('<i2h6h2H',l(5))],np.int32);C=np.array(list(struct.iter_unpack('<Ihh',l(9))),np.int32);leaf=np.array(list(struct.iter_unpack('<ii6h2H4B',l(10))),np.int32)[:,0];M=list(struct.iter_unpack('<9f7i',l(14)))
def batch(q,h):
 q=np.array(q,float).reshape(-1,3);n=np.full(len(q),M[0][9+h],np.int32);t=N if h==0 else C
 while (n>=0).any():
  ix=np.flatnonzero(n>=0);cur=t[n[ix]];pl=P[cur[:,0]];n[ix]=np.where((pl[:,:3]*q[ix]).sum(1)>=pl[:,3],cur[:,1],cur[:,2])
 return n if h else leaf[-n-1]
def samples(pos,step=3):
 Q=[];idx=[]
 for i,tri in enumerate(pos*36):
  n=max(2,int(np.ceil(max(np.linalg.norm(tri[(k+1)%3]-tri[k]) for k in range(3))/step)));uv=np.array([(a/n,b/n) for a in range(n+1) for b in range(n+1-a)]);q=tri[0]+uv[:,0,None]*(tri[1]-tri[0])+uv[:,1,None]*(tri[2]-tri[0]);Q.append(q);idx.extend([i]*len(q))
 return np.concatenate(Q),np.asarray(idx)
src=json.load(open(R/'kit/archive-kit-blender.proof.json'));rows=[]
for e in src['groups']:
 f=np.load(R/'kit'/(e['id']+'.npz'));p=f['positions'];norm=f['normals'];geo=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);geo/=np.linalg.norm(geo,axis=1,keepdims=True);winding=(geo[:,None,:]*norm).sum(2);assert winding.min()>.99
 q,ix=samples(p);v=batch(q,0);stand=batch(q,1);duck=batch(q,3);open_=v==-1;bad=open_&((stand!=-2)|(duck!=-2));ex=q[bad]
 row=dict(id=e['id'],samples=len(q),visible=int(open_.sum()),outsideOldBothHullMargin=int(bad.sum()),examples=ex[:20].tolist(),badBoundsNative=[ex.min(0).tolist(),ex.max(0).tolist()] if len(ex) else None,triangles=len(p),windingMin=float(winding.min()),badTriangleIds=np.unique(ix[bad]).tolist());rows.append(row);print({k:v for k,v in row.items() if k not in ('examples','badTriangleIds')},flush=True)
supports=[]
for a in src['supports']:
 c=int(batch([np.array(a['pointNativeM'])*36],0)[0]);supports.append({**a,'contents':c})
badSupports=[a for a in supports if a['contents']!=-2];print('bad supports',len(badSupports),badSupports[:30],flush=True)
# Conservative source sight from ordinary clear positions, not new camera setters.
stations=np.array(json.load(open(R/'archive-visible-faces.json'))['stationsNative']);assert (batch(stations,0)==-1).all()
design=[]
for a in src['visibleDesign']:
 p=np.array(a['center'])*36;n=np.array(a['normal']);p=p+n*.12
 tests=[]
 for i,k in enumerate(stations):
  if np.dot(k-p,n)<.1:continue
  ray=k+np.linspace(0,1,161)[:,None]*(p-k)
  if (batch(ray,0)==-1).all():tests.append(i)
 design.append({**a,'centerVisibleStations':tests})
r18={r['face'] for rows in json.load(open(R.parent/'hive-r18/authority-visible-faces.json'))['groups'].values() for r in rows};assert not set(src['sourceFaces'])&r18
proof=dict(status='PASS' if not any(r['outsideOldBothHullMargin'] for r in rows) and not badSupports else 'HOLD',baseSHA=sha,rows=rows,sourceSupports=supports,badSupports=badSupports,visibleDesign=design,visibleDesignCount=sum(bool(a['centerVisibleStations']) for a in design),sourceFaceOverlapR18=0,scope='visible surfaces within both old expanded physical hulls, all source anchors in existing solid, old native geometry unchanged; samples not exhaustive')
(R/'kit/archive-kit-fit.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print('visibility',proof['visibleDesignCount'],'/',len(design),'status',proof['status'])
for a in design:
 if 'sign' in a['name'].lower() or 'header' in a['name'].lower() or 'seal' in a['name'].lower():print(a)
