#!/usr/bin/env python3
'''Exact environment-only overlay; current creature, runtime, other maps/cast untouched.''' 
import argparse,hashlib,json,shutil
from pathlib import Path
PREFIX='xash/worlds/arrakis/basin/'
BASE='8bfd67fda5e5b23ae3d98a153465085b9145a9eaf0a80430868deb2ab2de52e1';BSP='a782eff0d353786cd5df653e4e7bc9942c286fe8fb102cb714b681eb47a8ef22';WORM='a04adcd5f2dab68bc54ea00e96b41049870af870aa363092468eee06155457bc'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def inv(p,ex=()):return [{'path':x.relative_to(p).as_posix(),'bytes':x.stat().st_size,'sha256':sha(x)} for x in sorted(p.rglob('*'),key=lambda y:y.relative_to(p).as_posix()) if x.is_file() and x.relative_to(p).as_posix() not in ex]
def main():
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('art',type=Path);p.add_argument('proof',type=Path);p.add_argument('out',type=Path);p.add_argument('--base-manifest',default=BASE);a=p.parse_args();assert not a.out.exists();assert sha(a.base/'hive-build-manifest.json')==a.base_manifest;assert sha(a.base/(PREFIX+'arrakis_basin.bsp'))==BSP;assert sha(a.base/(PREFIX+'worm/manifest.json'))==WORM
 m=read(a.base/'hive-build-manifest.json');n=read(a.base/'shift-lab-manifest.json');assert inv(a.base,['hive-build-manifest.json'])==m['files'];assert inv(a.base,['hive-build-manifest.json','shift-lab-manifest.json'])==n['files'];q=read(a.proof);assert q['status']=='static-pass' and q['oldBsp']==BSP and q['newBsp']==sha(a.art/'arrakis_basin.bsp') and q['gridDifferences']==q['denseHullDifferences']==q['visualRouteNewSolid']==q['sceneCrestNewOcclusion']==0
 shutil.copytree(a.base,a.out);dest=a.out/PREFIX;scope=set();shutil.copy2(a.art/'arrakis_basin.bsp',dest/'arrakis_basin.bsp');scope.add(PREFIX+'arrakis_basin.bsp')
 for folder in ('materials','sky'):
  for x in sorted((a.art/folder).iterdir()):
   if x.is_file():shutil.copy2(x,dest/folder/x.name);scope.add(PREFIX+folder+'/'+x.name)
 meta={'scope':'Original Arrakis R3 environment only, exact creature and runtime preserved. Native nonclipping detail/sky/lighting/materials; no physical hull regression in static samples. Actual route/art pending.','baseManifestSha256':a.base_manifest,'nativeQa':'pending','staticProofSha256':sha(a.proof),'bspSha256':sha(dest/'arrakis_basin.bsp'),'runtimeSha256':sha(a.out/'xash/runtime/hive.js'),'wormManifestSha256':WORM};m['arrakisR3Candidate']=meta;n['arrakisR3Candidate']=meta;n['kind']='private-arrakis-r3-environment-qa-candidate-NOT-RELEASED';n['changedFiles'].update({x:sha(a.out/x) for x in scope});n['files']=inv(a.out,['hive-build-manifest.json','shift-lab-manifest.json']);write(a.out/'shift-lab-manifest.json',n);m['files']=inv(a.out,['hive-build-manifest.json']);m['fileCount']=len(m['files']);m['totalBytes']=sum(x['bytes'] for x in m['files']);write(a.out/'hive-build-manifest.json',m)
 aa={x['path']:x['sha256'] for x in inv(a.base)};bb={x['path']:x['sha256'] for x in inv(a.out)};assert aa.keys()<=bb.keys();changed={k for k in aa if aa[k]!=bb[k]};added=set(bb)-set(aa);assert changed|added==scope|{'hive-build-manifest.json','shift-lab-manifest.json'};assert sha(a.base/'xash/runtime/hive.js')==sha(a.out/'xash/runtime/hive.js');print(json.dumps({'status':'exact-environment-isolation-pass','nativeQa':'pending','physicalFileCount':len(bb),'changed':sorted(changed),'added':sorted(added),'manifestSha256':sha(a.out/'hive-build-manifest.json'),'runtimeSha256':meta['runtimeSha256'],'bspSha256':meta['bspSha256'],'wormManifestSha256':WORM},indent=2))
if __name__=='__main__':main()
