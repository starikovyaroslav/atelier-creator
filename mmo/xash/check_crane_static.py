import sys,json,hashlib,math,struct
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent.parent/'arrakis-r3/source'));from check_arrakis_r3_static import BSP,route_points,sourceplanes
BASE=P.parent/'witness-facade-r2/hive-shift-v42-witness-facade-checked-dist';MAP='xash/worlds/hive/tithe/hive_tithe.bsp';old=BSP(BASE/MAP);new=BSP(P/'candidate/hive_tithe.bsp');assert old.sha=='829249de97f6c5cef9d6d49911a82307a681ac6d68b7ed3313f3776cc232fae9' if hasattr(old,'sha') else hashlib.sha256((BASE/MAP).read_bytes()).hexdigest()=='829249de97f6c5cef9d6d49911a82307a681ac6d68b7ed3313f3776cc232fae9'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sourceplanes(P.parent/'witness-facade-r2/candidate/hive_tithe.map')==sourceplanes(P/'candidate/hive_tithe.map')
assert len(old.models)==len(new.models)==1 and old.models[0][:9]==new.models[0][:9]
assert all(new.textures()[k]==v for k,v in old.textures().items()),[(k,v,new.textures().get(k)) for k,v in old.textures().items() if new.textures().get(k)!=v]
assert set(new.textures())-set(old.textures())=={'TT3_DARK','TT3_CAST','TT3_OXIDE','TT3_MOTOR','TT3_HAZARD'}
a,b=old.entities(),new.entities();key=lambda x:json.dumps(x,sort_keys=True);before=Counter(map(key,a));after=Counter(map(key,b));assert not before-after,(before-after)
added=list((after-before).elements());added=[json.loads(i) for i in added];assert Counter(x['classname'] for x in added)=={'light_spot':4,'info_target':4},added
canonical={h:{'old':old.canonical(h),'new':new.canonical(h)} for h in (1,2,3)};print('canonical',[(h,v['old']==v['new']) for h,v in canonical.items()],flush=True)
rows=[];xs=range(-684,685,12);ys=range(-900,901,12)
for h in (1,2,3):
 for z in (18,35,36,37,48,64,72,108,144,180,216,252,288,360,432,480):
  bad=0;examples=[]
  for x in xs:
   for y in ys:
    q=(x,y,z);u,v=old.contents(q,h),new.contents(q,h)
    if u!=v:bad+=1;examples.append((q,u,v)) if len(examples)<5 else None
  rows.append(dict(hull=h,z=z,samples=len(xs)*len(ys),diff=bad,examples=examples))
assert not any(x['diff'] for x in rows),[r for r in rows if r['diff']]
print('grid',sum(x['samples'] for x in rows),flush=True)
route=[((0,20,0),(0,9,0)),((0,9,0),(-10,9,0)),((-10,9,0),(-12,3.3,0)),((-12,3.3,0),(-10,9,0)),((-10,9,0),(0,9,0)),((0,9,0),(10,9,0)),((10,9,0),(12,3.3,0)),((12,3.3,0),(0,3.3,0)),((0,3.3,0),(0,-8.2,0)),((0,-8.2,0),(4,-8,0)),((4,-8,0),(4,-18,0)),((4,-18,0),(0,-18.2,0)),((10,1,0),(14,-2,0)),((14,-2,0),(14,-3,0)),((14,-11,3),(16,-17,3)),((16,-17,3),(14,-21,3)),((10,5.86,0),(10.22,7.99,0)),((10.22,7.99,0),(6.9,8.43,0)),((6.9,8.43,0),(10.31,13.89,0)),((10.31,13.89,0),(10.02,11.95,0))]
dense=[]
def add(name,h,pts):
 n=0;bad=0;examples=[]
 for q in pts:
  n+=1;u,v=old.contents(q,h),new.contents(q,h)
  if u!=v:bad+=1;examples.append((q,u,v)) if len(examples)<5 else None
 dense.append(dict(name=name,hull=h,samples=n,diff=bad,examples=examples))
for a0,a1 in route:
 for h,z0 in ((1,36.03),(3,18.03),(0,64.03),(0,36.03)):
  for d in (0,-3,3,-6,6):
   add(str((a0,a1,d,z0)),h,route_points(a0[:2],a1[:2],d,z0+a0[2]*36))
for h in (1,2,3,0):
 add('stair-volume',h,((x,y,z) for x in range(13*36,15*36+1,3) for y in range(3*36,11*36+1,3) for z in range(18,151,3)))
# Actual upper surveillance deck full eye/stand/crouch domain, unchanged.
for h,z0 in ((1,144.03),(3,126.03),(0,172.03),(0,144.03)):
 add('upper-deck-full-domain',h,((x,y,z0) for x in range(10*36,18*36+1,3) for y in range(10*36,23*36+1,3)))
cast=json.loads((BASE/'xash/worlds/hive/tithe/cast/manifest.json').read_text())
for e in cast:
 a0=e['anchor'];a1=e.get('debugLaneEnd',a0);L=math.dist(a0,a1);n=max(1,math.ceil(L*36))
 for h,z0 in ((1,36.03),(3,18.03),(0,64.03)):
  add(e['id']+' lane',h,(((a0[0]+(a1[0]-a0[0])*i/n)*36+dx,-(a0[2]+(a1[2]-a0[2])*i/n)*36+dy,z0+a0[1]*36) for i in range(n+1) for dx in range(-15,16,3) for dy in range(-15,16,3)))
# Real actor interactions/quest target approach eye rays (not new props).
layout=json.loads((P.parent/'v39-waterkeeper-source/mmo/xash/view/tithe-layout.json').read_text())
rays=[]
for e in layout['interactions']:
 x,y,z=e['position'];target=(x*36,-z*36,(y+1.05)*36)
 for dx,dz in ((0,1.8),(0,-1.8),(-1.8,0),(1.8,0),(.9,1.5),(-.9,1.5)):
  for eye in (64.03,36.03):
   start=((x+dx)*36,-(z+dz)*36,y*36+eye);n=math.ceil(math.dist(start,target));pts=[tuple(a+(b-a)*i/n for a,b in zip(start,target)) for i in range(n+1)]
   add(e['id']+' eye-use',0,pts)
# Preserve actual upper watchman interaction sight ray and center ground-level
# interaction sight lines. Actual overhead art view may see new point hull only
# above the approved y5.7m minimum.
for x0,z0,target in [(14.7,-13,(16,3,-17)),(14.7,-13,(0,0,-11)),(0,14,(0,0,-20)),(0,9,(-10,0,9)),(0,9,(10,0,10))]:
 start=(x0*36,-z0*36,172.03 if x0>10 else 64.03)
 end=(target[0]*36,-target[2]*36,(target[1]+1.05)*36);n=math.ceil(math.dist(start,end));add('upper-or-nave-eye-use',0,(tuple(a+(b-a)*i/n for a,b in zip(start,end)) for i in range(n+1)))
assert not any(x['diff'] for x in dense),[r for r in dense if r['diff']][:8]
# Point hull changes distributed over full interior samples are allowed only
# in source envelope directly adjacent existing walls, never actor space.
def envelope(x,y,z):return -5.2*36-1<=x<=5.2*36+1 and -14*36-1<=y<=13*36+1 and 5.7*36-1<=z<=14.01*36+1
pointrows=[]
for z in (18,36,64,96,144,172,180,205,216,252,270,324,378,432,480,503):
 samples=changes=outside=0;examples=[]
 for x in range(-648,649,12):
  for y in range(-864,865,12):
   u,v=old.contents((x,y,z),0),new.contents((x,y,z),0);samples+=1
   if u!=v:
    changes+=1
    if not envelope(x,y,z):outside+=1;examples.append((x,y,z,u,v)) if len(examples)<5 else None
 pointrows.append(dict(z=z,samples=samples,diff=changes,outside=outside,examples=examples))
assert not any(x['outside'] for x in pointrows),[r for r in pointrows if r['outside']][:8]
# BSP native face and lightmap bounds with actual compiler output.
d=new.lump(7);faceCount=len(d)//20
assert faceCount<32767 and len(new.lump(8))<64*1024*1024
proof=dict(status='static-pass-exact-world-hulls-and-actor-routes',baseSha=sha(BASE/MAP),candidateSha=sha(P/'candidate/hive_tithe.bsp'),bytes=(P/'candidate/hive_tithe.bsp').stat().st_size,exactPhysicalPlaneCount=len(sourceplanes(P/'candidate/hive_tithe.map')),oldTexturesByteExact=True,oldEntitiesExact=True,addedEntities=added,canonical=canonical,gridSamples=sum(x['samples'] for x in rows),gridDiff=0,grid=rows,denseSamples=sum(x['samples'] for x in dense),denseDiff=0,denseRoutes=dense,pointHullSamples=sum(x['samples'] for x in pointrows),pointHullChangesOnlyElevatedEnvelope=True,pointHull=pointrows,faceCount=faceCount,lightmapBytes=len(new.lump(8)),scope='Static source/real BSP only, not visual or in-game route evidence.')
(P/'static-crane.proof.json').write_text(json.dumps(proof,indent=2));print('PASS',proof['gridSamples'],proof['denseSamples'],proof['pointHullSamples'],proof['candidateSha'],faceCount,proof['lightmapBytes'])
