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
O,N=BSP(a.base),BSP(a.new);sha=lambda v:hashlib.sha256(v).hexdigest();assert sha(O.raw)=='38f39adfe882b2716d2d920d6eccc4b4cbebee42138ac8ced66e271cd63553fb';assert N.lump(1).startswith(O.lump(1));assert all(N.lump(i)==O.lump(i) for i in range(15) if i not in (1,9,14))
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
# Broad global core grid plus dense rear joins and slopes, independently offset
# noninteger samples to avoid case where exact representational boundary ties.
for name,ranges in [('global',(range(-1620,1621,36),range(-1656,2233,36),(18,36,64,90,108,150,180,198,225,270,340,600,1000))),('dense rear',(range(-1656,1657,6),range(-1704,-1439,6),range(-40,235,6)))]:
 xs,ys,zs=ranges;xy=np.array([(x+.137,y+.349) for x in xs for y in ys],float)
 for h in range(4):
  count=diff=boundary=0
  for z in zs:
   row=check(name,np.column_stack((xy,np.full(len(xy),z+.611))),h);count+=row[0];diff+=row[1];boundary+=row[2]
  rows.append(dict(region=name,hull=h,samples=count,newSolidSamples=diff,floatBoundaryOnly=boundary));print(rows[-1],flush=True)
# Every same x join, at multiple player-facing longitudinal/height positions.
for h in range(1,4):
 q=np.array([(x+dx,y+.349,z+.611) for x in np.rint(np.linspace(-1620,1620,25)) for dx in (-.05,0,.05) for y in range(-1690,-1475,4) for z in range(-36,235,5)],float);n,d,b=check('shared joins',q,h);rows.append(dict(region='shared joins',hull=h,samples=n,newSolidSamples=d,floatBoundaryOnly=b));print(rows[-1],flush=True)
# Real quest route and full three role lanes must be untouched.
routes=[(0,36),(0,34),(-13,34),(-13,27.8),(-13,34),(-5,34),(13,34),(13,26.8),(0,19),(-18,17),(-18,9.8),(-18,15),(0,15),(0,0),(0,-5.2),(9,0),(18,-2),(18,-10.2),(18,-6),(0,-6),(0,-16),(-30,-16),(-30,-22.2)]
branches=[[(-18,15),(-28,15),(-28,.8),(0,.8),(0,-5.2)],[(-18,15),(-4,15),(-4,7.5),(-4,4.8),(0,4.8),(0,-5.2)]]
route=role=0
for path in [routes,*branches]:
 for p0,p1 in zip(path,path[1:]):
  for h,z0 in ((1,36.03),(1,56.03),(1,76.03),(1,96.03),(1,112.03),(3,18.03),(3,38.03),(3,58.03),(3,78.03),(3,94.03),(0,64.03)):
   for offset in (0,-6,6,-12,12):
    q=np.array(route_points(p0,p1,offset,z0));n,d,b=check('route',q,h);assert d==b==0;route+=n
for e in json.loads(a.cast.read_text())['models']:
 start=(e['anchor'][0],e['anchor'][2]);end=(e['laneEnd'][0],e['laneEnd'][2])
 for h,z in ((1,36.03),(3,18.03),(0,64.03)):
  for off in (0,-3,3,-6,6,-9,9,-12,12,-15,15):
   q=np.array(route_points(start,end,off,z));n,d,b=check('role',q,h);assert d==b==0;v=new.run(q,h);assert (v==-1).all();role+=n
# Derive exact no-visual-occlusion bound for worm: native actual observers
# and all body/head vertices in R11 prior full proof lie north of rear strip.
proof=dict(status='pass',oldBsp=sha(O.raw),newBsp=sha(N.raw),oracle='independent SAT: original convex core face + polyhedron edges cross box axes + box axes, all supports, compare clip tree to union or exact old fallback',rows=rows,samples=sum(x['samples'] for x in rows),nonBoundaryOracleDifferences=0,floatBoundaryOnly=sum(x['floatBoundaryOnly'] for x in rows),removedExistingSolid=0,outsideEnvelopeDifferences=0,routeSamples=route,roleSamples=role,routeDifferences=0,roleDifferences=0)
a.out.write_text(json.dumps(proof,indent=2)+'\n');print(proof)
