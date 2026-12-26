#!/usr/bin/env python3
"""Independent SAT convex-polyhedron × symmetric native hull oracle.
Check the appended clip tree against separating axes (original Blender hull
faces, original edge × box axes, box axes) rather than the corner-sum
Minkowski construction. Exact old roots outside the rear envelope.
"""
import argparse,sys,json,hashlib,math,itertools
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--new',type=Path,required=True);p.add_argument('--blender-clips',type=Path,required=True);p.add_argument('--helper',type=Path,required=True);p.add_argument('--cast',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.helper));from check_arrakis_r3_static import BSP,route_points
O,N=BSP(a.base),BSP(a.new);sha=lambda v:hashlib.sha256(v).hexdigest();assert sha(O.raw)=='38f39adfe882b2716d2d920d6eccc4b4cbebee42138ac8ced66e271cd63553fb';assert N.lump(1).startswith(O.lump(1)) and N.lump(9).startswith(O.lump(9))
class Query:
 def __init__(self,b):self.planes=np.array(b.planes,dtype=float);self.clip=np.array(b.clip,dtype=np.int32);self.nodes=np.array(b.nodes,dtype=np.int32);self.leaf=np.array(b.leaves,dtype=np.int32)[:,0];self.head=b.models[0][9:13]
 def run(self,pts,h):
  pts=np.array(pts,dtype=float);nodes=self.clip if h else self.nodes;n=np.full(len(pts),self.head[h],dtype=np.int32)
  while (n>=0).any():
   i=np.flatnonzero(n>=0);cur=nodes[n[i]];pl=self.planes[cur[:,0]];dot=(pl[:,:3]*pts[i]).sum(1)-pl[:,3];n[i]=np.where(dot>=0,cur[:,1],cur[:,2])
  return n if h else self.leaf[-n-1]
old,new=Query(O),Query(N);raw=json.loads(a.blender_clips.read_text());cores=[np.unique(np.rint(np.array(v['vertices'])*36).astype(int),axis=0) for v in raw];halves={1:[16,16,36],2:[32,32,32],3:[16,16,18]};sat={};axes=np.eye(3)
for h,half in halves.items():
 records=[];r=np.array(half)
 for core in cores:
  hull=ConvexHull(core);cand=list(axes)+[v[:3] for v in hull.equations];edges={tuple(sorted(e)) for f in hull.simplices for e in itertools.combinations(f,2)}
  for i,j in edges:
   for ax in axes:cand.append(np.cross(core[j]-core[i],ax))
  dirs={}
  for d in cand:
   n=np.linalg.norm(d)
   if n<1e-10:continue
   d=d/n
   if d[np.flatnonzero(np.abs(d)>1e-10)[0]]<0:d=-d
   dirs[tuple(np.round(d,10))]=d
  D=np.array([dirs[k] for k in sorted(dirs)]);X=core@D.T;extend=np.abs(D)@r;L=X.min(0)-extend;H=X.max(0)+extend
  records.append((core.min(0)-r,core.max(0)+r,D,L,H))
 sat[h]=records

def union_margin(pts,h):
 q=np.array(pts,dtype=float);m=np.full(len(q),-np.inf)
 for low,high,D,L,H in sat[h]:
  ix=np.flatnonzero(np.all(q>=low-.02,axis=1)&np.all(q<=high+.02,axis=1))
  if not len(ix):continue
  s=np.einsum('ij,kj->ik',q[ix],D);v=np.minimum(s-L,H-s).min(1);m[ix]=np.maximum(m[ix],v)
 return m
rows=[]
def check(name,pts,h):
 q=np.array(pts,dtype=float);u=old.run(q,h);v=new.run(q,h)
 if h:
  m=union_margin(q,h);expect=np.where(m>=0,-2,u);err=(v!=expect);boundary=err&(np.abs(m)<=.01);bad=err&~boundary
 else:expect=u;boundary=np.zeros(len(q),bool);bad=v!=u
 if boundary.any():print('float-boundary diagnostics',name,h,q[boundary][:8].tolist(),m[boundary][:8].tolist(),u[boundary][:8].tolist(),v[boundary][:8].tolist(),expect[boundary][:8].tolist(),flush=True)
 if bad.any():raise AssertionError((name,h,int(bad.sum()),q[bad][:4].tolist(),u[bad][:4].tolist(),v[bad][:4].tolist(),expect[bad][:4].tolist()))
 diff=u!=v;removed=(u==-2)&(v!=-2);assert not removed.any();outside=diff& (q[:,1]>-1478+1e-6);assert not outside.any(),(name,h,q[outside][:4]);return len(q),int(diff.sum()),int(boundary.sum())

xy=np.array([(x+.137,y+.349) for x in range(-1656,1657,6) for y in range(-1704,-1439,6)],float)
for z in range(-40,235,6):check('dense rear',np.column_stack((xy,np.full(len(xy),z+.611))),3)
