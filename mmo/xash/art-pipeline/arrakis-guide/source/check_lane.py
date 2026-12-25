import sys,json,hashlib,math
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'arrakis-r3/source'));from check_arrakis_r3_static import BSP,route_points
bsp=P.parent/'arrakis-surveyor/hive-shift-v39-surveyor-checked-dist/xash/worlds/arrakis/basin/arrakis_basin.bsp';b=BSP(bsp);a=(13,25);end=(14.2,25);rows=[]
for h,z in ((1,36.03),(3,18.03),(0,64.03)):
 for off in (0,-3,3,-6,6,-9,9,-12,12,-15,15):
  n=bad=unsupported=0
  for q in route_points(a,end,off,z):
   n+=1;bad+=b.contents(q,h)!=-1;unsupported+=h!=0 and b.contents((q[0],q[1],q[2]-1),h)==-1
  rows.append(dict(hull=h,offsetUnits=off,samples=n,blocked=bad,unsupported=unsupported))
assert all(not x['blocked'] and not x['unsupported'] for x in rows)
r=dict(status='static-native-lane-pass',basis='standing,crouch,eye and support sampled at exact production BSP; no rendering',bspSha256=hashlib.sha256(bsp.read_bytes()).hexdigest(),anchor=[13,0,25],laneEnd=[14.2,0,25],metres=math.dist(a,end),samples=sum(x['samples'] for x in rows),rows=rows);(P/'lane-proof.json').write_text(json.dumps(r,indent=2));print(r['samples'])
