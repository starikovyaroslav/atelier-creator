"""Physical fit over exact V61 unchanged native geometry. Existing R14
support graph pins reachable native eye<=165.03u; strict 3u surface samples
require both h1+h3 blocked under 252u except exact old tiny emitter."""
import numpy as np,struct,hashlib,json
from pathlib import Path
r=Path(__file__).resolve().parent;root=r.parent;B=(root/'hive-r20/hive-shift-v61-r20-authority-lighting-checked-dist/xash/shift/hive_shift_vii_art.bsp').read_bytes();O=(root/'hive-r14/hive-shift-v55-r14-gallery-checked-dist/xash/shift/hive_shift_vii_art.bsp').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest();assert H(B)=='b89c3124350efe279c63143b54b7786784a23f8ac661e0f2abe8e6534000d121'
def l(b,i):q=struct.unpack_from('<ii',b,4+i*8);return b[q[0]:q[0]+q[1]]
# Compare exact world geometry and hull relevant lumps; lighting/materials may change.
physical=[0,1,3,4,5,9,10,11,12,13,14];eq={i:H(l(B,i))==H(l(O,i)) for i in physical};print('physical old/new exact',eq,flush=True);assert all(eq[i] for i in [1,3,4,5,9,10,11,12,13,14]);P=np.array(list(struct.iter_unpack('<4fi',l(B,1))),float);N=np.array([q[:3] for q in struct.iter_unpack('<i2h6h2H',l(B,5))],int);C=np.array(list(struct.iter_unpack('<Ihh',l(B,9))),int);leaf=np.array(list(struct.iter_unpack('<ii6h2H4B',l(B,10))))[:,0];M=list(struct.iter_unpack('<9f7i',l(B,14)))
def batch(q,h):
 q=np.array(q,float).reshape(-1,3);n=np.full(len(q),M[0][9+h],int);t=N if h==0 else C
 while (n>=0).any():
  ix=np.flatnonzero(n>=0);c=t[n[ix]];pl=P[c[:,0]];n[ix]=np.where((pl[:,:3]*q[ix]).sum(1)>=pl[:,3],c[:,1],c[:,2])
 return n if h else leaf[-n-1]
oldgraph=json.load(open(root/'hive-r14/assets/kit/service-overhead-reach.proof.json'));assert oldgraph['highestReachableCenterNative']<=165.04
src=json.load(open(r/'kit/signal-kit-blender.proof.json'));rows=[]
for e in src['groups']:
 ar=np.load(r/'kit'/(e['id']+'.npz'));p=ar['positions'];n=ar['normals'];geo=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);geo/=np.linalg.norm(geo,axis=1,keepdims=True);assert ((geo[:,None,:]*n).sum(2)).min()>0;centers=[];index=[]
 for i,tri in enumerate(p*36):
  N0=max(2,int(np.ceil(max(np.linalg.norm(tri[(k+1)%3]-tri[k]) for k in range(3))/3)));uv=np.array([(a/N0,b/N0) for a in range(N0+1) for b in range(N0+1-a)]);q=tri[0]+uv[:,0,None]*(tri[1]-tri[0])+uv[:,1,None]*(tri[2]-tri[0]);centers.append(q);index.extend([i]*len(q))
 q=np.concatenate(centers);ix=np.asarray(index);v=batch(q,0);h1=batch(q,1);h3=batch(q,3);visible=v==-1;low=q[:,2]<252;oldEmitter=(abs(q[:,0]-504)<4)&(abs(q[:,1]-108)<4)&(q[:,2]>=181)&(q[:,2]<=261) if e['id']=='service_signal_gantry' else np.zeros(len(q),bool);bad=visible&low&((h1!=-2)|(h3!=-2))&~oldEmitter;ex=q[bad];row=dict(id=e['id'],samples=len(q),visible=int(visible.sum()),lowVisible=int((low&visible).sum()),outsideOldBothHullMargin=int(bad.sum()),oldEmitterExempt=int((visible&low&((h1!=-2)|(h3!=-2))&oldEmitter).sum()),badBounds=[ex.min(0).tolist(),ex.max(0).tolist()] if len(ex) else None,examples=ex[:16].tolist(),badTriangles=np.unique(ix[bad]).tolist(),boundsNative=e['boundsNative']);rows.append(row);print({k:v for k,v in row.items() if k!='badTriangles'},flush=True)
support=[]
for a in src['supports']:
 x,h,z=a['world'];v=int(batch([[x*36,-z*36,h*36]],0)[0]);support.append({**a,'contents':v});print(a['name'],a['world'],v,flush=True)
proof=dict(status='PASS' if all(x['outsideOldBothHullMargin']==0 for x in rows) and all(x['contents']==-2 for x in support) else 'HOLD',baseBspSha256=H(B),oldPhysicalLumpHashEquality=eq,physicalLumpsPin=all(eq[i] for i in [1,3,4,5,9,10,11,12,13,14]),conservativeHighestAccessibleCenter=oldgraph['highestReachableCenterNative'],rows=rows,sourceSupports=support,scope='3u sampled, low visible geometry inside both old standing/crouch margins, conservative overhead threshold 252u, existing tiny emitter unchanged; no exhaustive arbitrary trick claims; native gameplay pending');(r/'kit/signal-kit-fit.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof['status'])
