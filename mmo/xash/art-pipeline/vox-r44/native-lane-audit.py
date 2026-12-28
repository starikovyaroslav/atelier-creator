"""Read-only exact native BSP support and bounded player approach, not actual input or dynamic trace test."""
from pathlib import Path
import hashlib,struct,numpy as np,json,math,os
R=Path(os.environ['R44_PROOF_OUT']);D=Path(os.environ['R44_BASE_DIST'])/'xash/worlds/hive/vox';b=(D/'hive_vox.bsp').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest();assert H(b)=='d5a5b3a53df83983b08ec2d986f6c7d958782dd1a2669bddd00e85bda90e7cc4'
l=[b[o:o+n] for o,n in [struct.unpack_from('<ii',b,4+i*8) for i in range(15)]];P=np.array(list(struct.iter_unpack('<4fi',l[1])))[:,:4];N=np.array(list(struct.iter_unpack('<ihh6hHH',l[5])))[:,:3].astype(int);C=np.array(list(struct.iter_unpack('<ihh',l[9]))).astype(int);L=np.array(list(struct.iter_unpack('<ii6hHH4B',l[10])))[:,0].astype(int);heads=struct.unpack_from('<9f7i',l[14])[9:13]
def query(points,h):
 q=np.asarray(points)*36;idx=np.full(len(q),heads[h],dtype=int);T=N if h==0 else C
 while np.any(idx>=0):
  a=np.flatnonzero(idx>=0);rows=T[idx[a]];planes=P[rows[:,0]];front=np.einsum('ij,ij->i',q[a],planes[:,:3])>=planes[:,3];idx[a]=np.where(front,rows[:,1],rows[:,2])
 return L[-idx-1] if h==0 else idx
xs=np.linspace(-12,-9,121);r=.48;offset=[(0,0)]+[(r*j/4*math.cos(a),r*j/4*math.sin(a)) for j in range(1,5) for a in np.linspace(0,2*math.pi,16,endpoint=False)];q=np.array([[x+dx,17+dz,3+h] for x in xs for dx,dz in offset for h in [.005,.15,.4,.8,1.2,1.6,1.90]]);floor=np.array([[x+dx,17+dz,3-.01] for x in xs for dx,dz in offset]);center=np.array([[x,17,4.001] for x in xs]);assert (query(q,0)==-1).all() and (query(floor,0)==-2).all() and all((query(center,h)==-1).all() for h in [1,3]);
M=json.load(open(D/'r33-machine/manifest.json'));models={m['id']:m for m in M['models']};near=[]
for e in M['placements']:
 m=models[e['id']];lo,hi=np.array(m['boundsMeters']);a=math.radians(e['yaw']);rot=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]);x,y,z=e['position'];v=np.array([[u,v,w] for u in [lo[0],hi[0]] for v in [lo[1],hi[1]] for w in [lo[2],hi[2]]])@rot.T+np.array([x,-z,y]);L0,H0=v.min(0),v.max(0);dist=np.maximum(0,np.maximum(L0-[-9,17,4.9],[-12,17,3]-H0));
 if dist[2]==0:near.append(dict(distance=float(np.linalg.norm(dist)),slot=e['slot'],id=e['id'],min=L0.tolist(),max=H0.tolist()))
route=np.array([[0,13,4.001],[0,15.2,4.001],[-9,15.2,4.001],[-12,15.2,4.001],[-9,15.2,4.001],[0,15.2,4.001],[0,13,4.001]]);u=np.vstack([np.linspace(a,b,int(np.linalg.norm(b-a)/.025)+2) for a,b in zip(route,route[1:])]);assert all((query(u,h)==-1).all() for h in [1,3]);assert (query(u-np.array([0,0,1.011]),0)==-2).all();traces=[]
for x in [-9,-12]:
 a=np.array([x,15.2,3+1.777]);b0=np.array([x,17,4.35]);t=np.linspace(a,b0,100);assert (query(t,0)==-1).all();traces.append(dict(x=x,fromNative=a.tolist(),toNative=b0.tolist(),samples=len(t),air=True))
out=dict(bspSHA=H(b),lane=[-12,-9,3,-17],radius=r,laneSamples=len(xs),bodyAirSamples=len(q),floorSolidSamples=len(floor),nativeHull1And3CentersAir=len(center),sameHeightR33Bounds=sorted(near,key=lambda x:x['distance']),playerApproachHull1And3CentersAir=len(u),approachFloorSolid=len(u),nativePointTrace=traces,scope='read-only native BSP hull0/clipnodes, finite probes; actual E and movement not tested');(R/'native-lane.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
