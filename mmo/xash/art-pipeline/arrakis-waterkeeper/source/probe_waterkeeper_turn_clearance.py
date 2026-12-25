"""Fit constant native rigid IK clearance against decoded triangle overlaps.
Tests actual baseline mesh geometry and original captured frames. No scale.
"""
import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent))
from audit_native_skin import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];m=Mdl(Path(args[0]));out=Path(args[1]);bi={b['name']:i for i,b in enumerate(m.bones)}
body=m.parts[1];base=m.skin(m.bind())[1]/36.;tri=body['tri'];part=body
regions={}
for side in ['L','R']:
 prefix='Bip01 '+side+' '
 regions[side+'glove']={i for i,b in enumerate(m.bones) if b['name'].startswith(prefix) and ('Hand' in b['name'] or 'Finger' in b['name'])}
 regions[side+'arm']={i for i,b in enumerate(m.bones) if b['name'].startswith(prefix) and any(k in b['name'] for k in ['UpperArm','Forearm'])}
 regions[side+'leg']={i for i,b in enumerate(m.bones) if b['name'].startswith(prefix) and any(k in b['name'] for k in ['Thigh','Calf','Foot','Toe'])}
regions['torso']={i for i,b in enumerate(m.bones) if i not in set().union(*regions.values())}
labels=list(regions);weights=np.stack([np.sum(np.isin(part['idx'],list(regions[k]))*part['w'],axis=1)[tri].mean(1) for k in labels]);assert np.allclose(weights.sum(0),1)
classed=np.argmax(weights,axis=0);flags={k:classed==i for i,k in enumerate(labels)};flags['lower']=flags['Lleg']|flags['Rleg']
groups={k:tri[v].tolist() for k,v in flags.items()};assert len(tri)==4006;weld={k:[{tuple(round(v,5) for v in base[i]) for i in t} for t in ts] for k,ts in groups.items()}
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
 if not(d or p or fw):return g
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
 return move(g,side,'arm',*c)
body=m.parts[1];ip=np.maximum(body['idx'],0);w=body['w'];pose=np.stack([b['pose'] for b in m.bones]);v0=np.column_stack([body['pos'],np.ones(len(body['pos']))])
def score(g,side):
 wm=g@pose;blend=(wm[ip]*w[:,:,None,None]).sum(1);v=[Vector(a) for a in np.einsum('ijk,ik->ij',blend,v0)[:,:3]/36.]
 keys=[side+'glove',side+'arm','torso','lower'];trees={k:BVHTree.FromPolygons(v,groups[k],all_triangles=True,epsilon=1e-5) for k in keys};pairs=[(keys[0],'torso'),(keys[0],'lower'),(keys[1],'torso')]
 return [sum(not weld[a][i].intersection(weld[b][j]) for i,j in trees[a].overlap(trees[b])) for a,b in pairs]
def score_leg(g):
 wm=g@pose;blend=(wm[ip]*w[:,:,None,None]).sum(1);v=[Vector(a) for a in np.einsum('ijk,ik->ij',blend,v0)[:,:3]/36.];a,b='Lleg','Rleg';x=BVHTree.FromPolygons(v,groups[a],all_triangles=True,epsilon=1e-5);y=BVHTree.FromPolygons(v,groups[b],all_triangles=True,epsilon=1e-5);return sum(not weld[a][i].intersection(weld[b][j]) for i,j in x.overlap(y))

s=m.seqs[13];gs=[m.globals(m.values(s,f*.5)) for f in range(2*(s['frames']-1)+1)];rows=[]
for d,p in [(0,0),(0,.05),(0,.1),(0,.18),(.015,.05),(.025,.05),(.035,.05),(.045,.05),(.06,.05),(.025,.12),(.04,.12),(.06,.12),(.08,.15),(.10,.18)]:
 vals=[score_leg(move(move(g,'L','leg',d,p),'R','leg',d,p)) for g in gs]
 row=dict(extraFootM=d,extraKneePoleM=p,max=max(vals),total=sum(vals));rows.append(row);print(row,flush=True)
 if row['max']==0:break
out.write_text(json.dumps(rows,indent=2))
