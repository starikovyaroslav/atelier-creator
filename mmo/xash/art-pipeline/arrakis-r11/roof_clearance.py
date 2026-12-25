#!/usr/bin/env python3
"""Native support heights around proposed roof composition; conservative jump
reachability audit, not a simulator or actual gameplay. Exact V51 physical BSP."""
import sys,json,hashlib,argparse
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--helper',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.helper));from check_arrakis_r3_static import BSP
B=a.base;b=BSP(B);sha=hashlib.sha256(B.read_bytes()).hexdigest();assert sha=='ddde2a2bc3e2e26876976abded779e1835d25a7b9c2ddf41c41198d11ae4c4d3'
planes=np.array(b.planes,dtype=float);clip=np.array(b.clip,dtype=np.int32)
def batch(pts,h):
 n=np.full(len(pts),b.models[0][9+h],dtype=np.int32)
 while (n>=0).any():
  i=np.flatnonzero(n>=0);cur=clip[n[i]];pl=planes[cur[:,0]];dot=(pl[:,:3]*pts[i]).sum(1)-pl[:,3];n[i]=np.where(dot>=0,cur[:,1],cur[:,2])
 return n
# Up to 8 m horizontally outside roof, exceeding normal jump reach; sample
# grid and all vertical center support transitions at 2u increments.
xy=np.array([(x,y) for x in range(252,1225,9) for y in range(108,937,9)],dtype=float);zs=np.arange(0,291,2,dtype=float);res=[]
for h,offset in [(1,36),(3,18)]:
 prev=np.full(len(xy),-2,dtype=int);heights=[];bad=[]
 for z in zs:
  n=batch(np.column_stack([xy,np.full(len(xy),z)]),h)
  ix=np.flatnonzero((prev!=-1)&(n==-1));ground=z-offset
  if len(ix):
   heights.append({'surfaceHeightUpperBound':int(ground),'count':len(ix)})
   # Intermediate elevated support within 8m of roof, excluding roof
   # (z173–176) and grain-level existing floor/thresholds.
   if 8<ground<168:bad.extend([[float(xy[j,0]),float(xy[j,1]),float(ground)] for j in ix[:10]])
  prev=n
 res.append({'hull':h,'horizontalGrid':len(xy),'verticalSamples':len(xy)*len(zs),'surfaceTransitions':heights,'intermediateExamples':bad[:30]})
proof={'status':'support-grid-precheck','bspSha256':sha,'boundsNativeXY':[[252,1224],[108,936]],'results':res,'method':'2u vertical empty-after-solid support transitions in standing/crouched native hulls; no assertion yet if an intermediate support is discovered.'}
a.out.write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
