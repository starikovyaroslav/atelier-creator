#!/usr/bin/env python3
import argparse,sys,json,math,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('bsp',type=Path);p.add_argument('--helper',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.helper));from check_arrakis_r3_static import BSP,route_points
b=BSP(a.bsp)
paths={'shade':[(-18,9.8),(-18,15),(-28,15),(-28,.8),(-28,-1),(-28,.8),(0,.8),(0,-5.2)],'direct':[(-18,9.8),(-18,15),(-4,15),(-4,4.8),(-4,3),(-4,4.8),(0,4.8),(0,-5.2)]}
rows=[]
for branch,route in paths.items():
 for h,z in ((1,36.03),(3,18.03),(0,64.03)):
  for offset in (0,-3,3,-6,6):
   n=0;bad=[];unsupported=[]
   for x,y in zip(route,route[1:]):
    for q in route_points(x,y,offset,z):
     n+=1
     if b.contents(q,h)!=-1 and len(bad)<8:bad.append(q)
     if h!=0 and b.contents((q[0],q[1],q[2]-1),h)==-1 and len(unsupported)<8:unsupported.append(q)
   rows.append({'branch':branch,'hull':h,'offset':offset,'samples':n,'blockedExamples':bad,'unsupportedExamples':unsupported})
assert all(not x['blockedExamples'] and not x['unsupportedExamples'] for x in rows),[x for x in rows if x['blockedExamples'] or x['unsupportedExamples']]
for k,v in paths.items():print(k,'actual proposed route metres',sum(math.dist(x,y) for x,y in zip(v,v[1:])))
q={'status':'static-branch-route-pass','bspSha256':hashlib.sha256(a.bsp.read_bytes()).hexdigest(),'paths':paths,'distanceMeters':{k:sum(math.dist(x,y) for x,y in zip(v,v[1:])) for k,v in paths.items()},'samples':sum(x['samples'] for x in rows),'blocked':0,'unsupported':0,'rows':rows};a.out.write_text(json.dumps(q,indent=2)+'\n');print('static samples',q['samples'])
