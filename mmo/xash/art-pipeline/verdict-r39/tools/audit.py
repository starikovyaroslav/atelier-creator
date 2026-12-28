import json,math,numpy as np,sys
from pathlib import Path
from world import World
V=World('verdict');D=Path(__file__).resolve().parents[1];assert V.sha=='f0ec0c147ec634c6695890017254921007eb71d129897dfd21b175321740ab12'
g={}
def add(k,a,b):g.setdefault(k,[]).append((a,b))
for side in [-1,1]:
 for z in range(-22,23,2):
  for y in [.5,1.4,2.25,4,5.5,7,9,11,13,15]:add('side-wall',(side*20.012,y,z),(side*19.988,y,z))
 for x in range(-18,19,2):
  for y in [.5,1.4,2.25,4,5.5,7,9,11,13,15]:add('rear-front-wall',(x,y,side*24.012),(x,y,side*23.988))
for x in [-8,8]:
 for z in [-17,-7,3,14]:
  for y in [.6,1.4,2.1,3.8,5.5,7.8,10,11.3]:
   for s in [-1,1]:add('pillar-faces',(x+s*.688,y,z),(x+s*.712,y,z));add('pillar-faces',(x,y,z+s*.688),(x,y,z+s*.712))
for x in [-4.5,-3.5,-2.5,-1.5,1.5,2.5,3.5,4.5]:
 for y in [.5,1.4,2.25,4,5.5,7,8.5]:add('tribunal-rear-steel',(x,y,-22.512),(x,y,-22.488))
results={k:{'samples':len(v),'supportSolid':int((V.query([a for a,b in v])==-2).sum()),'outwardAir':int((V.query([b for a,b in v])==-1).sum())} for k,v in g.items()};assert all(x['samples']==x['supportSolid']==x['outwardAir'] for x in results.values())
# Actual R37 native traversed path around the existing solid desk/pillars.
route=[(0,0,20),(0,0,12.8),(0,0,18),(-11,0,18),(-11,0,3),(-13,0,2.8),(-11,0,3),(-11,0,-2),(11,0,-2),(11,0,3),(13,0,2.8),(11,0,3),(11,0,-6.2),(10,0,-6.2),(10,0,-4),(0,0,-4),(0,0,-11.2),(4,0,-11),(4,0,-19),(0,0,-19.2)]
rr=V.route(route);bad=[x for x in rr if x['standBlocked'] or x['crouchBlocked']];print('route issues',bad);# proposed anchor sample; route path must follow actual native feedback, not infer all segment clear.
origins=[]
for z in [-17,-7,3,14]:origins.append(dict(family='nave',**V.origin([0,5.2,z])))
for sign in [-1,1]:
 for z in [-11.5,11.5]:
  for x in [sign*18.7,sign*17.4,sign*16.8,sign*15.3]:origins.append(dict(family='wall',**V.origin([x,3.5,z])))
for z in [-21.2,-19.8,-18.2]:origins.append(dict(family='tribunal',**V.origin([0,4.2,z])))
for z in [-21.2,-19.5]:origins.append(dict(family='seal',**V.origin([0,2.2,z])))
for z in [0,-5,5]:origins.append(dict(family='inlay',**V.origin([0,.8,z])))
lamps=[[-17.7,4.1,1],[17.7,4.1,1],[-4.2,5.5,-20.7],[4.2,5.5,-20.7]];assert (V.query(lamps)==-1).all();data={'bspSHA256':V.sha,'worldFaces':len(V.faces),'hullHeadNodes':list(V.heads),'nativeTextureNames':V.textures,'nativeStaticHeroSlots':[0,1,2],'nativeActorSlots':[0,1,2,3,4],'plannedPresentationSlots':list(range(16,27)),'reservedCameraSlot':47,'supportPairs':results,'candidateOriginLightHits':origins,'candidateLocalLightOrigins':lamps,'routeSamples':rr,'routeBlockedProposals':bad,'scope':'Read-only exact native support/light and route proposals; actual staged model geometry and normal path test later. Native BSP and collision will remain exact.'};(D/'proof/native-audit.json').write_text(json.dumps(data,indent=2)+'\n');print(results);print('origin samples');print('\n'.join(f'{o["family"]} {o["world"]} {o["originContents"]}/{o["sourceContents"]} {o["hit"] and o["hit"]["rgb"]} {o["hit"] and o["hit"]["verifiedAllocation"]}' for o in origins));
