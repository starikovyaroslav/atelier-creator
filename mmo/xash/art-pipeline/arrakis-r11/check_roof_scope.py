#!/usr/bin/env python3
"""Exact V51 visual BSP vs R11 clip merge: conservative global/local physical
scope, core direct/shade/player stance/jump and all three role lanes."""
import argparse,sys,json,hashlib,math
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--new',type=Path,required=True);p.add_argument('--helper',type=Path,required=True);p.add_argument('--cast',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.helper));from check_arrakis_r3_static import BSP,route_points
old,new=BSP(a.base),BSP(a.new);sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(old.raw)=='ddde2a2bc3e2e26876976abded779e1835d25a7b9c2ddf41c41198d11ae4c4d3'
class Query:
 def __init__(self,b):
  self.planes=np.array(b.planes,dtype=float);self.clip=np.array(b.clip,dtype=np.int32);self.nodes=np.array(b.nodes,dtype=np.int32);self.leaf=np.array(b.leaves,dtype=np.int32)[:,0];self.head=b.models[0][9:13]
 def run(self,pts,h):
  pts=np.array(pts,dtype=float);nodes=self.clip if h else self.nodes;n=np.full(len(pts),self.head[h],dtype=np.int32)
  while (n>=0).any():
   i=np.flatnonzero(n>=0);cur=nodes[n[i]];pl=self.planes[cur[:,0]];dot=(pl[:,:3]*pts[i]).sum(1)-pl[:,3];n[i]=np.where(dot>=0,cur[:,1],cur[:,2])
  return n if h else self.leaf[-n-1]
O,N=Query(old),Query(new)
# Actual source bounds of 13 new roof cores x604..886,y522..617,z175..331;
# conservative largest player hull expansion 36 horizontal,72 vertical.
lo=np.array([568,485,103]);hi=np.array([923,654,403]);rows=[]
def compare_grid(name,xs,ys,zs):
 xy=np.array([(x,y) for x in xs for y in ys],dtype=float)
 for h in (0,1,2,3):
  total=diff=outside=removed=0;bad=[];dlo=np.full(3,np.inf);dhi=np.full(3,-np.inf)
  for z in zs:
   q=np.column_stack([xy,np.full(len(xy),z)]);u=O.run(q,h);v=N.run(q,h);ix=np.flatnonzero(u!=v);total+=len(q);diff+=len(ix)
   if len(ix):
    d=q[ix];dlo=np.minimum(dlo,d.min(0));dhi=np.maximum(dhi,d.max(0));off=np.any((d<lo)|(d>hi),axis=1);outside+=int(off.sum());removed+=int(((u[ix]!=-1)&(v[ix]==-1)).sum())
    if off.any() and len(bad)<5:bad.extend(d[off][:5].tolist())
  row=dict(region=name,hull=h,samples=total,differences=diff,outside=outside,removedExistingSolid=removed,differenceBoundsNative=[dlo.tolist(),dhi.tolist()] if diff else None,outsideExamples=bad);rows.append(row);print(row,flush=True)
  assert outside==removed==0 and (h!=0 or diff==0),row
compare_grid('global',range(-1620,1621,27),range(-1656,2233,27),(18,36,37,48,64,72,90,100,103,108,120,126,136,144,162,176,190,212,220,240,270,300,330,360,400,500,700,980,1200))
compare_grid('dense roof and rim',range(520,969,4),range(440,701,4),range(88,431,3))
# Actual normal route segments in gameplay world (x,z) with lateral offsets,
# both paths and native body center standing/crouch/jump heights. Exact
# ground interaction/player paths cannot change.
routes=[(0,36),(0,34),(-13,34),(-13,27.8),(-13,34),(-5,34),(13,34),(13,26.8),(0,19),(-18,17),(-18,9.8),(-18,15),(0,15),(0,0),(0,-5.2),(9,0),(18,-2),(18,-10.2),(18,-6),(0,-6),(0,-16),(-30,-16),(-30,-22.2)]
branches=[[(-18,15),(-28,15),(-28,.8),(0,.8),(0,-5.2)],[(-18,15),(-4,15),(-4,7.5),(-4,4.8),(0,4.8),(0,-5.2)]]
paths=[routes,*branches];route=[]
for path in paths:
 for p0,p1 in zip(path,path[1:]):
  for h,z0 in ((1,36.03),(1,56.03),(1,76.03),(1,96.03),(1,112.03),(3,18.03),(3,38.03),(3,58.03),(3,78.03),(3,94.03),(0,64.03)):
   for offset in (0,-6,6,-12,12):
    q=np.array(route_points(p0,p1,offset,z0));u=O.run(q,h);v=N.run(q,h);d=int((u!=v).sum());assert not d,(p0,p1,h,z0,offset,d)
    route.append(dict(segment=[p0,p1],hull=h,centerZ=z0,offset=offset,samples=len(q),differences=d))
roles=[]
for e in json.loads(a.cast.read_text())['models']:
 start=(e['anchor'][0],e['anchor'][2]);end=(e['laneEnd'][0],e['laneEnd'][2])
 for h,z in ((1,36.03),(3,18.03),(0,64.03)):
  for off in (0,-3,3,-6,6,-9,9,-12,12,-15,15):
   q=np.array(route_points(start,end,off,z));u=O.run(q,h);v=N.run(q,h);bad=int((u!=v).sum());blocked=int((v!=-1).sum());under=q.copy();under[:,2]-=1;uns=int((N.run(under,h)==-1).sum()) if h else 0
   assert not bad and not blocked and not uns,(e['id'],h,off,bad,blocked,uns)
   roles.append(dict(role=e['id'],hull=h,offset=off,samples=len(q),differences=bad,blocked=blocked,unsupported=uns))
proof=dict(status='pass',oldBsp=sha(old.raw),newBsp=sha(new.raw),declaredConservativeRoofCollisionEnvelope=[lo.tolist(),hi.tolist()],globalAndDenseSamples=sum(r['samples'] for r in rows),newSolidSamples=sum(r['differences'] for r in rows),outsideDifferences=0,removedExistingSolid=0,routeSamples=sum(r['samples'] for r in route),roleSamples=sum(r['samples'] for r in roles),routeDifferences=0,roleDifferences=0,rows=rows,route=route,roles=roles)
a.out.write_text(json.dumps(proof,indent=2)+'\n');print({k:v for k,v in proof.items() if not isinstance(v,list)})
