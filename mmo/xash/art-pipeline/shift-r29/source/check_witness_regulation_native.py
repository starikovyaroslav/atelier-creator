from pathlib import Path
import numpy as np,struct,hashlib,json
r=Path(__file__).resolve().parent;root=r.parent
p=root/'hive-r26-hands/hive-shift-v67-r26-relaxed-clerk-resident-checked-dist/xash/shift/hive_shift_vii_art.bsp'
b=p.read_bytes();sha=hashlib.sha256(b).hexdigest();assert sha=='b89c3124350efe279c63143b54b7786784a23f8ac661e0f2abe8e6534000d121'
def l(i):
 o,n=struct.unpack_from('<ii',b,4+i*8);return b[o:o+n]
P=np.array(list(struct.iter_unpack('<4fi',l(1))),float);N=np.array([q[:3] for q in struct.iter_unpack('<i2h6h2H',l(5))],int);C=np.array(list(struct.iter_unpack('<Ihh',l(9))),int);leaf=np.array(list(struct.iter_unpack('<ii6h2H4B',l(10))))[:,0];M=list(struct.iter_unpack('<9f7i',l(14)))
def batch(q,h):
 q=np.array(q,float).reshape(-1,3);n=np.full(len(q),M[0][9+h],int);t=N if h==0 else C
 while(n>=0).any():
  ix=np.flatnonzero(n>=0);c=t[n[ix]];pl=P[c[:,0]];n[ix]=np.where((pl[:,:3]*q[ix]).sum(1)>=pl[:,3],c[:,1],c[:,2])
 return n if h else leaf[-n-1]
pts=np.linspace([-9.8,9],[-10.3,13],601)*36
# Expanded native standing/crouch hull centers, additional 5u horizontal margin.
q=np.array([[a+dx,-c+dy,h] for a,c in pts for dx in range(-5,6,2) for dy in range(-5,6,2) for h in [36.05,37,39]])
# Dense sole support across body footprint; native exact world floor below and air above.
fo=np.array([[a+dx,-c+dy,h] for a,c in pts for dx in [-8,-4,0,4,8] for dy in [-8,-4,0,4,8] for h in [-.02,.02]])
s=batch(fo,0).reshape(-1,2);counts={str(h):int((batch(q,h)!=-1).sum()) for h in [1,3]};assert all(v==0 for v in counts.values());assert np.all(s[:,0]==-2) and np.all(s[:,1]==-1)
proof=dict(status='exact-V67-native-world-BSP-supported-witness-regulation-lane',bsp=sha,nativeLane=[[float(a),float(-c),0] for a,c in [pts[0],pts[-1]]],lengthMeters=float(np.linalg.norm(pts[-1]-pts[0])/36),denseCentres=len(pts),sampleCountPerHull=len(q),standingAndCrouchNonAir=counts,soleSupportPairs=len(s),soleSupportExact=True,allExistingGeometryUnchanged=True,scope='World BSP only, original physical scene/hull unchanged. Native animation and actor/player clearance pending actual. No artificial movement/teleport.')
(r/'witness-regulation-native.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
