"""Clerk-only isolated QA stage on exact accepted V30. No publish/main mutation."""
import argparse,hashlib,json,shutil,math
from pathlib import Path
from check_shift_atmosphere_hulls import Bsp
from stage_tithe_r7_candidate import inventory,sha,read,write
p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--runtime',type=Path,required=True);p.add_argument('--assets',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
m=read(a.base/'hive-build-manifest.json');n=read(a.base/'shift-lab-manifest.json');assert sha(a.base/'hive-build-manifest.json')=='939842d80a5e046080a9c0840d33bb99796424cfdff814e61d41add032c83aa9';assert m['sourceCommit']=='6e53eccea17ddeb82c317e200f6005876e25c28b';assert m['files']==inventory(a.base,{'hive-build-manifest.json'});before={x['path']:x['sha256'] for x in inventory(a.base,set())};assert len(before)==445;assert sha(a.base/'xash/runtime/hive.js')=='04d4f7de058e09c8db8d6714e60585c4a89daa1d8897cdb71a831c8fa6ba0104';assert sha(a.runtime)=='6395df4c64b9c6cdf063cd7577808857c3f28ee997d5dec45bd564d30d7f0ba1'
item=read(a.assets/'clerk-candidate-manifest-entry.json');assert item['id']=='clerk' and item['anchor']==[2.4,0,-11] and item['sha']=='ed296f38ceb4fb63feec95193a31c7595eb36267ee7c771980936e79b71bdb31';assert sha(a.assets/item['file'])==item['sha'];assert (a.assets/item['file']).stat().st_size==item['bytes'];base='xash/worlds/hive/tithe/cast/';oldRoles=read(a.base/base/'manifest.json');assert len(oldRoles)==1 and oldRoles[0]['id']=='mara' and oldRoles[0]['sha']=='b0d3739efb36fc6d20efc9b743ea3dca55c0bf295af61db6d5dde1aa0ae09e37';assert sha(a.base/base/oldRoles[0]['file'])==oldRoles[0]['sha']
bsp=Bsp(a.base/'xash/worlds/hive/tithe/hive_tithe.bsp');assert bsp.sha256=='2896abcfc239452515963f41eae0018a38c767bbfdc81548ac8da35ce60da1d2'
# Real standing/crouch hull support, ±6 native units around authored static debug gait lane.
points=[((2.4+3*i/100)*36+dx,11*36+dy) for i in range(101) for dx in [-6,-3,0,3,6] for dy in [-6,-3,0,3,6]];hull={}
for h,z in [(1,36.03),(3,18.03)]:
 assert all(bsp.contents((x,y,z),h)==-1 and bsp.contents((x,y,z-.13),h)==-2 for x,y in points);hull[str(h)]={'openSamples':len(points),'supportSamples':len(points),'testHeight':z,'supportHeight':z-.13}
# Physical props and other actor anchors kept separated throughout test lane at ground level.
layout=read(Path(__file__).parent/'view/tithe-layout.json');props=layout['heroProps'];lane=[(2.4+3*i/100,-11) for i in range(101)];sep={}
for ident,p in props.items():
 f=p['foundation'];dx=lambda x: max(f['x'][0]-x,0,x-f['x'][1]);dz=lambda z: max(f['z'][0]-z,0,z-f['z'][1]);sep[ident]=min(math.hypot(dx(x),dz(z)) for x,z in lane);assert sep[ident]>.5
for o in layout['actors']:
 if o['id']=='clerk':continue
 pos=o.get('position') or next(t['position'] for t in layout['interactions'] if t['id']==o['target']);sep[o['id']]=min(math.dist((x,0,z),pos) for x,z in lane);assert sep[o['id']]>2
# Actual player camera positions and connecting paths used by the browser harness.
paths=[[(0,20),(0,9),(0,-5),(2.4,-7.7),(2.4,-8.9),(4.4,-8.8),(5.4,-9),(4.5,-12.5),(2.4,-13)],[(0,20),(0,9),(0,-5),(3.9,-8.5)]];viewer=0
for route in paths:
 for (x,z),(xx,zz) in zip(route,route[1:]):
  for i in range(101):
   for dx in [-6,0,6]:
    for dy in [-6,0,6]:
     q=((x+(xx-x)*i/100)*36+dx,-(z+(zz-z)*i/100)*36+dy,36.03);assert bsp.contents(q,1)==-1,(x,z,xx,zz,q);viewer+=1
shutil.copytree(a.base,a.out);shutil.copy2(a.assets/item['file'],a.out/base/item['file']);write(a.out/base/'manifest.json',[*oldRoles,item]);shutil.copy2(a.runtime,a.out/'xash/runtime/hive.js')
candidate={'scope':'Clerk isolated exact V30 with Mara R6 preserved; static authored anchor, debug-only gait clear BSP lane','nativeQa':'pending','roleSha256':item['sha'],'maraSha256':oldRoles[0]['sha'],'debugLane':[item['anchor'],[5.4,0,-11]],'staticFixtureHullSamples':hull,'fixtureSeparationM':sep,'viewerPathHullSamples':viewer};n['kind']='private-tithe-clerk-qa-NOT-RELEASED';n['clerkCandidate']=candidate;n['changedFiles']['xash/runtime/hive.js']=sha(a.runtime);n['changedFiles'][base+item['file']]=item['sha'];n['changedFiles'][base+'manifest.json']=sha(a.out/base/'manifest.json');n['files']=inventory(a.out,{'hive-build-manifest.json','shift-lab-manifest.json'});write(a.out/'shift-lab-manifest.json',n);m['clerkCandidate']=candidate;m['files']=inventory(a.out,{'hive-build-manifest.json'});m['fileCount']=len(m['files']);m['totalBytes']=sum(t['bytes'] for t in m['files']);write(a.out/'hive-build-manifest.json',m)
after={x['path']:x['sha256'] for x in inventory(a.out,set())};changed=[k for k in before if before[k]!=after.get(k)];added=set(after)-set(before);assert set(changed)=={'hive-build-manifest.json','shift-lab-manifest.json','xash/runtime/hive.js',base+'manifest.json'};assert added=={base+item['file']};assert len(after)==446 and read(a.out/base/'manifest.json')[0]==oldRoles[0]
print(json.dumps({'status':'offline-pass','candidate':candidate,'fileCount':len(after),'changed':changed,'added':sorted(added),'manifestSha256':sha(a.out/'hive-build-manifest.json'),'runtimeSha256':sha(a.runtime),'bspSha256':bsp.sha256},indent=2))
