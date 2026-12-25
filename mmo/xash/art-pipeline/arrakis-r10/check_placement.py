#!/usr/bin/env python3
"""Conservative native sprite center + horizontal radius envelope, exact BSP."""
import argparse,sys,math,itertools,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--bsp',type=Path,required=True);p.add_argument('--helper',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.helper));from check_arrakis_r3_static import BSP
b=BSP(a.bsp);sha=hashlib.sha256(a.bsp.read_bytes()).hexdigest();assert sha=='ddde2a2bc3e2e26876976abded779e1835d25a7b9c2ddf41c41198d11ae4c4d3'
fields=[[-58,-1008,24],[100.8,-648,24],[-838.8,-620,24],[486,72,24]]
axis=(.91354546,.40673664);cross=(-.40673664,.91354546);radius=math.hypot(64,16)*1.12;result=[]
for pos in fields:
 centers=[]
 for u,s,d,l,t,z,v in itertools.product((-64,-40),(-26,26),(40,53),(-4,4),(0,3.3),(22,26),(1.60,2.20)):
  centers.append([pos[i]+axis[i]*(u+d*t)+cross[i]*(s+l*t) for i in range(2)]+[z+v*t])
 lo=[min(q[i] for q in centers) for i in range(3)];hi=[max(q[i] for q in centers) for i in range(3)]
 bounds=[(lo[0]-radius,hi[0]+radius),(lo[1]-radius,hi[1]+radius),(1,hi[2]+radius)]
 axes=[]
 for l,h in bounds:
  div=math.ceil((h-l)/6);axes.append([l+(h-l)*i/div for i in range(div+1)])
 bad=[];floor=0;total=0;solid=0
 for x in axes[0]:
  for y in axes[1]:
   if b.contents((x,y,-1),0)!=-2:floor+=1
   for z in axes[2]:
    total+=1
    if b.contents((x,y,z),0)!=-1:
     solid+=1
     if len(bad)<5:bad.append([x,y,z])
 assert solid==0 and floor==0,(pos,bad,floor)
 result.append(dict(field=pos,centerNativeBounds=[lo,hi],conservativeHorizontalRadiusNative=radius,sweptAabbNative=bounds,gridSamples=total,solid=solid,unsupportedFloorColumns=floor))
proof={'status':'pass','bspSha256':sha,'nativeSpriteFields':result,'sumGrid':sum(e['gridSamples'] for e in result),'limits':'Grid above floor conservatively covers all camera-facing sprite orientations and center/velocity extremes. Below floor transparent sprite geometry may be naturally depth-clipped at extreme pitch; no solid object, no altered native hull.'}
a.out.write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
