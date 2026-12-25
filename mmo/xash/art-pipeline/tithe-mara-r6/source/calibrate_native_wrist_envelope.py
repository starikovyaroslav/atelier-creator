"""Fit constant native rigid IK clearance against decoded triangle overlaps.
Tests actual baseline mesh geometry and original captured frames. No scale.
"""
import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from audit_native_skin import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];m=Mdl(Path(args[0]));out=Path(args[1]);bi={b['name']:i for i,b in enumerate(m.bones)}
base=m.skin(m.bind())[1]/36.;tri=m.parts[1]['tri'];x,y,z=base[tri].mean(1).T
flags={'torso':(abs(x)<.205)&(.72<z)&(z<1.44),'lower':(.09<z)&(z<.85),'Lglove':(x>.46)&(z>.72),'Rglove':(x<-.46)&(z>.72),'Larm':(x>.235)&(.72<z)&(z<1.45),'Rarm':(x<-.235)&(.72<z)&(z<1.45)}
groups={k:tri[v].tolist() for k,v in flags.items()};weld={k:[{tuple(round(v,5) for v in base[i]) for i in t} for t in ts] for k,ts in groups.items()}
def unit(a):return a/np.linalg.norm(a)
def rotation(a,b):
 u,v=unit(a),unit(b);c=np.clip(u@v,-1,1);u0=np.cross(u,v);n=np.linalg.norm(u0)
 if n<1e-8:
  if c>0:return np.eye(3)
  axis=unit(np.cross(u,np.eye(3)[np.argmin(abs(u))]));return 2*np.outer(axis,axis)-np.eye(3)
 a=unit(u0);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+K*n+K@K*(1-c)
desc={}
for i in range(m.n):
 cur=i
 while cur>=0:desc.setdefault(cur,[]).append(i);cur=m.bones[cur]['parent']
def move(g,side,kind,d,p,fw=0.):
 if not(d or fw):return g
 ns=['UpperArm','Forearm','Hand'] if kind=='arm' else ['Thigh','Calf','Foot'];ids=[bi['Bip01 '+side+' '+n] for n in ns]
 A,K,E=[g[i,:3,3] for i in ids];M0,M1,M2=[g[i,:3,:3].copy() for i in ids]
 lateral=g[bi['Bip01 L '+ns[0]],:3,3]-g[bi['Bip01 R '+ns[0]],:3,3];lateral[2]=0;lateral=unit(lateral);forward=np.array([lateral[1],-lateral[0],0]);lateral*=1 if side=='L' else -1
 want=E+36*(lateral*d+forward*fw);l1=np.linalg.norm(m.bones[ids[1]]['value'][:3]);l2=np.linalg.norm(m.bones[ids[2]]['value'][:3]);axis=unit(want-A);distance=np.linalg.norm(want-A);c=np.clip(distance,abs(l1-l2)+.00036,l1+l2-.00036);E1=A+axis*c
 along=(l1*l1-l2*l2+c*c)/(2*c);h=np.sqrt(max(0,l1*l1-along*along));pole=K-A+lateral*p*36;pole-=axis*(pole@axis)
 if np.linalg.norm(pole)<1e-8:return g
 K1=A+axis*along+unit(pole)*h;R0=rotation(K-A,K1-A)@M0;R1=rotation(E-K,E1-K1)@M1;R2=R1@M1.T@M2 if kind=='arm' else M2
 gg=g.copy()
 # Rigidly transform every descendant from source; chain overrides ancestor.
 for i,RR,T in zip(ids,[R0,R1,R2],[A,K1,E1]):
  rot=RR@g[i,:3,:3].T;idx=desc[i];gg[idx,:3,:3]=np.einsum('ij,njk->nik',rot,g[idx,:3,:3]);gg[idx,:3,3]=(g[idx,:3,3]-g[i,:3,3])@rot.T+T
 return gg
def wrist(g,side,amount=.8):
 hand=bi['Bip01 '+side+' Hand'];finger=bi['Bip01 '+side+' Finger2'];fore=bi['Bip01 '+side+' Forearm']
 A=g[hand,:3,3];u=unit(g[finger,:3,3]-A);v=unit(A-g[fore,:3,3]);axis=np.cross(u,v);n=np.linalg.norm(axis)
 if n<1e-8:return g
 axis/=n;angle=min(math.atan2(n,np.clip(u@v,-1,1))*amount,math.radians(70));x,y,z=axis;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);rot=np.eye(3)+K*math.sin(angle)+K@K*(1-math.cos(angle))
 gg=g.copy();idx=desc[hand];gg[idx,:3,:3]=np.einsum('ij,njk->nik',rot,g[idx,:3,:3]);gg[idx,:3,3]=(g[idx,:3,3]-A)@rot.T+A;return gg
def corrected(g,side,c,seq):
 g=move(g,side,'arm',*c);return wrist(g,side) if seq in [1,13] else g
body=m.parts[1];ip=np.maximum(body['idx'],0);w=body['w'];pose=np.stack([b['pose'] for b in m.bones]);v0=np.column_stack([body['pos'],np.ones(len(body['pos']))])
def score(g,side):
 wm=g@pose;blend=(wm[ip]*w[:,:,None,None]).sum(1);v=[Vector(a) for a in np.einsum('ijk,ik->ij',blend,v0)[:,:3]/36.]
 keys=[side+'glove',side+'arm','torso','lower'];trees={k:BVHTree.FromPolygons(v,groups[k],all_triangles=True,epsilon=1e-5) for k in keys};pairs=[(keys[0],'torso'),(keys[0],'lower'),(keys[1],'torso')]
 return [sum(not weld[a][i].intersection(weld[b][j]) for i,j in trees[a].overlap(trees[b])) for a,b in pairs]
cfg=json.loads(Path(args[2]).read_text());proof=[]
for seq,clip,loop in [(0,'Idle_Loop',True),(1,'Walk_Loop',True),(3,'Idle_Talking_Loop',True),(11,'Interact',True),(13,'CMU_Turn_90',False)]:
 s=m.seqs[seq];gs=[];leg=cfg[clip]['leg']
 for f in range(s['frames']):
  g=m.globals(m.values(s,f));g=move(g,'L','leg',leg['offset'],leg['pole']);g=move(g,'R','leg',leg['offset'],leg['pole']);gs.append(g)
 for side,nm in [('L','left'),('R','right')]:
  c=cfg[clip][nm];vec=np.array([c['offset'],c['pole'],c['forward']]);minimum=[];raw=[]
  for i,g in enumerate(gs):
   found=None
   for f in np.linspace(0,1,9):
    v=score(corrected(g,side,f*vec,seq),side)
    if sum(v[:2])==0 and v[2]<=8:found=float(f);break
   minimum.append(1. if found is None else found);raw.append(v)
  N=len(gs);minima=np.array(minimum)
  if loop:minima[0]=minima[-1]=max(minima[0],minima[-1])
  # Conservative Lipschitz envelope, max change .125 of measured correction per native frame.
  def dist(i,j):return min(abs(i-j),N-1-abs(i-j)) if loop else abs(i-j)
  env=np.array([max(max(minima[j]-.125*dist(i,j),0.) for j in range(N)) for i in range(N)])
  # Slight smoothing raises local valleys only, never falls below required envelope.
  sm=env.copy()
  for i in range(N):
   a=max(i-1,0) if not loop else ((i-1)%(N-1));b=min(i+1,N-1) if not loop else ((i+1)%(N-1));sm[i]=max(env[i],.25*env[a]+.5*env[i]+.25*env[b])
  if loop:sm[0]=sm[-1]=max(sm[0],sm[-1])
  vv=[score(corrected(g,side,sm[i]*vec,seq),side) for i,g in enumerate(gs)];ar=np.array(vv)
  # If non-monotonic geometry causes a new glove collision, retain constant verified candidate for this role side.
  if ar[:,:2].max()>0:
   full=np.array([score(corrected(g,side,vec,seq),side) for g in gs]);print('fallback',clip,side,ar.max(0).tolist(),full.max(0).tolist(),flush=True);sm=np.ones(N);ar=full
  c['frameFactors']=sm.tolist()
  proof.append(dict(clip=clip,side=side,constantOffset=c['offset'],minimumFactors=minimum,appliedFactors=sm.tolist(),max=ar.max(0).tolist(),sum=ar.sum(0).tolist(),meanOffsetM=float(sm.mean()*vec[0]),maxOffsetM=float(sm.max()*vec[0]),maxFrameOffsetDeltaM=float(abs(np.diff(sm)).max()*vec[0])))
  print(clip,side,'max',ar.max(0).tolist(),'mean d',round(sm.mean()*vec[0],4),'peak d',round(sm.max()*vec[0],4),flush=True)
  out.write_text(json.dumps(cfg,indent=2));out.with_suffix('.proof.json').write_text(json.dumps(proof,indent=2))
