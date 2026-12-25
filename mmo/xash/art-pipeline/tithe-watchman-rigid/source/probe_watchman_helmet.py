from pathlib import Path
src=Path('audit_watchman_helmet.py').read_text();exec(src[:src.index('bind=actual')])
import math
bi={b['name']:i for i,b in enumerate(m.bones)};head=bi['Bip01 Head'];desc=[]
for i in range(m.n):
 cur=i
 while cur>=0:
  if cur==head:desc.append(i);break
  cur=m.bones[cur]['parent']
def pitch(g,deg):
 if deg==0:return g
 axis=g[bi['Bip01 L UpperArm'],:3,3]-g[bi['Bip01 R UpperArm'],:3,3];axis[2]=0;axis/=np.linalg.norm(axis);x,y,z=axis;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);a=math.radians(deg);rot=np.eye(3)+K*math.sin(a)+K@K*(1-math.cos(a));q=g.copy();c=g[head,:3,3];q[desc,:3,:3]=np.einsum('ij,njk->nik',rot,g[desc,:3,:3]);q[desc,:3,3]=(g[desc,:3,3]-c)@rot.T+c;return q
for si in [1,13]:
 s=m.seqs[si];gs=[m.globals(m.values(s,f*.5)) for f in range(2*(s['frames']-1)+1)];bad=[i for i,g in enumerate(gs) if len(actual(g)[2])];print(s['name'],'bad half frames',bad,flush=True)
 for ang in [0,-2,2,-4,4,-6,6,-8,8,-10,10]:
  values=[list(map(len,actual(pitch(gs[i],ang)))) for i in bad];v=np.array(values);print(s['name'],ang,v.max(0).tolist(),v[:,2].sum(),flush=True)
