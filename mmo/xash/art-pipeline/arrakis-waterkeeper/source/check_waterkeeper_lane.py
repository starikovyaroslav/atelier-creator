import sys,json,hashlib,math
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent.parent/'arrakis-r3/source'));from check_arrakis_r3_static import BSP,route_points
bsp=P.parent/'sari-source-plan/hive-shift-v38-sari-checked-dist/xash/worlds/arrakis/basin/arrakis_basin.bsp';b=BSP(bsp);a=(-16,27);end=(-16,24);rows=[]
for h,z in ((1,36.03),(3,18.03),(0,64.03)):
 for off in range(-15,16,3):
  n=bad=unsupported=0
  for q in route_points(a,end,off,z):
   n+=1;bad+=b.contents(q,h)!=-1;unsupported+=h!=0 and b.contents((q[0],q[1],q[2]-1),h)==-1
  rows.append(dict(hull=h,offsetUnits=off,samples=n,blocked=bad,unsupported=unsupported))
assert all(not x['blocked'] and not x['unsupported'] for x in rows)
r=dict(status='static-native-lane-pass',basis='standing,crouch,eye and support sampled at exact production BSP; no rendering',bspSha256=hashlib.sha256(bsp.read_bytes()).hexdigest(),anchor=[-16,0,27],laneEnd=[-16,0,24],metres=math.dist(a,end),samples=sum(x['samples'] for x in rows),rows=rows,waterInteraction=[-13,0,26],waterApproach=[-13,0,27.8],waterRackFoundation={'x':[-14.5,-11.5],'z':[23.8,25.3]},nearestWaterRackFootprintDistanceMeters=1.5,nearestWaterInteractionDistanceMeters=3,normalPlayerWaterApproachDistanceMeters=math.hypot(3,.8),purpose='Attend the water rack along west side, no station or route relocation; pause for nearby player or water modal; surveyor far.')
(P/'waterkeeper-lane-proof.json').write_text(json.dumps(r,indent=2));print(r['samples'],r['bspSha256'])
