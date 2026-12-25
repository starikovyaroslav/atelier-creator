import argparse,shutil,json,math
from pathlib import Path
from check_shift_atmosphere_hulls import Bsp
from stage_tithe_r7_candidate import inventory,sha,read,write
p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--runtime',type=Path,required=True);p.add_argument('--assets',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
m=read(a.base/'hive-build-manifest.json');n=read(a.base/'shift-lab-manifest.json');assert sha(a.base/'hive-build-manifest.json')=='477580521a1a5cc3beed4759b9d463193f26b4017bb73f1bcae94d86a54d90c8';assert m['sourceCommit']=='51c678a8972515170c6d4d4d09bef50f32fdcfb1';assert m['files']==inventory(a.base,{'hive-build-manifest.json'});before={x['path']:x['sha256'] for x in inventory(a.base,set())};assert len(before)==446;assert sha(a.base/'xash/runtime/hive.js')=='6395df4c64b9c6cdf063cd7577808857c3f28ee997d5dec45bd564d30d7f0ba1';assert sha(a.runtime)=='c64f568c05e2983d2e5a320e25a48bc06ff12926a4f020c2fe3cd1a9a73a8e68'
item=read(a.assets/'worker-candidate-manifest-entry.json');assert item['id']=='shift-worker' and item['anchor']==[-8,0,-5] and item['sha']=='296213445ffb004b9f9a3319bee24f5a39b4ff03c33ac448b366e6373db6a130';assert sha(a.assets/item['file'])==item['sha'];assert (a.assets/item['file']).stat().st_size==item['bytes'];base='xash/worlds/hive/tithe/cast/';oldRoles=read(a.base/base/'manifest.json');assert len(oldRoles)==2 and [r['id'] for r in oldRoles]==['mara','clerk'];assert [r['sha'] for r in oldRoles]==['b0d3739efb36fc6d20efc9b743ea3dca55c0bf295af61db6d5dde1aa0ae09e37','ed296f38ceb4fb63feec95193a31c7595eb36267ee7c771980936e79b71bdb31'];assert all(sha(a.base/base/r['file'])==r['sha'] for r in oldRoles)
b=Bsp(a.base/'xash/worlds/hive/tithe/hive_tithe.bsp');assert b.sha256=='2896abcfc239452515963f41eae0018a38c767bbfdc81548ac8da35ce60da1d2'
pts=[((-8-2.8*i/100)*36+dx,5*36+dy) for i in range(101) for dx in range(-15,16,3) for dy in range(-15,16,3)];hull={}
for h,z in [(1,36.03),(3,18.03)]:
 assert all(b.contents((x,y,z),h)==-1 and b.contents((x,y,z-.13),h)==-2 for x,y in pts);hull[str(h)]={'openSamples':len(pts),'supportSamples':len(pts)}
paths=[[(0,20),(0,9),(0,-2.5),(-9.4,-2.5)],[(0,20),(0,9),(-10,9),(-10,5),(-9.4,-2.5)]];viewer=0
for route in paths:
 for (x,z),(xx,zz) in zip(route,route[1:]):
  for i in range(101):
   for dx in [-6,0,6]:
    for dy in [-6,0,6]:
     q=((x+(xx-x)*i/100)*36+dx,-(z+(zz-z)*i/100)*36+dy,36.03);assert b.contents(q,1)==-1,q;viewer+=1
layout=read(Path(__file__).parent/'view/tithe-layout.json');lane=[(-8-2.8*i/100,-5) for i in range(101)];sep={}
for k,v in layout['heroProps'].items():
 f=v['foundation'];sep[k]=min(math.hypot(max(f['x'][0]-x,0,x-f['x'][1]),max(f['z'][0]-z,0,z-f['z'][1])) for x,z in lane)
for o in layout['actors']:
 if o['id']=='shift-worker':assert o['position']==[-8,0,-5];continue
 pos=o.get('position') or next(t['position'] for t in layout['interactions'] if t['id']==o['target']);sep[o['id']]=min(math.dist((x,0,z),pos) for x,z in lane)
assert min(sep.values())>3
shutil.copytree(a.base,a.out);shutil.copy2(a.assets/item['file'],a.out/base/item['file']);write(a.out/base/'manifest.json',[*oldRoles,item]);shutil.copy2(a.runtime,a.out/'xash/runtime/hive.js')
candidate={'scope':'Worker isolated exact V31, existing Mara/Clerk preserved; ambient normal patrol and recorded turn, debug-only diagnostic test on same clear lane','nativeQa':'pending','roleSha256':item['sha'],'maraSha256':oldRoles[0]['sha'],'clerkSha256':oldRoles[1]['sha'],'lane':[item['anchor'],item['debugLaneEnd']],'oldAnchor':item['oldAnchor'],'staticFixtureHullSamples':hull,'fixtureSeparationM':sep,'viewerPathHullSamples':viewer};n['kind']='private-tithe-worker-qa-NOT-RELEASED';n['workerCandidate']=candidate;n['changedFiles']['xash/runtime/hive.js']=sha(a.runtime);n['changedFiles'][base+item['file']]=item['sha'];n['changedFiles'][base+'manifest.json']=sha(a.out/base/'manifest.json');n['files']=inventory(a.out,{'hive-build-manifest.json','shift-lab-manifest.json'});write(a.out/'shift-lab-manifest.json',n);m['workerCandidate']=candidate;m['files']=inventory(a.out,{'hive-build-manifest.json'});m['fileCount']=len(m['files']);m['totalBytes']=sum(t['bytes'] for t in m['files']);write(a.out/'hive-build-manifest.json',m)
after={x['path']:x['sha256'] for x in inventory(a.out,set())};changed=[k for k in before if before[k]!=after.get(k)];added=set(after)-set(before);assert set(changed)=={'hive-build-manifest.json','shift-lab-manifest.json','xash/runtime/hive.js',base+'manifest.json'};assert added=={base+item['file']};assert len(after)==447 and read(a.out/base/'manifest.json')[:2]==oldRoles
print(json.dumps({'status':'offline-pass','candidate':candidate,'fileCount':len(after),'changed':changed,'added':sorted(added),'manifestSha256':sha(a.out/'hive-build-manifest.json'),'runtimeSha256':sha(a.runtime),'bspSha256':b.sha256},indent=2))
