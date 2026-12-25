#!/usr/bin/env python3
import argparse,hashlib,json,shutil
from pathlib import Path
BASE='dc4c2ce8b5d49e0a6684c9c4f4df27def74dd354743b121e27cf08e4efdc7746'
BASE_RUNTIME='c64f568c05e2983d2e5a320e25a48bc06ff12926a4f020c2fe3cd1a9a73a8e68'
W='xash/worlds/arrakis/basin/'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def inv(p,ex=()):return [{'path':x.relative_to(p).as_posix(),'bytes':x.stat().st_size,'sha256':sha(x)} for x in sorted(p.rglob('*'),key=lambda y:y.relative_to(p).as_posix()) if x.is_file() and x.relative_to(p).as_posix() not in ex]
def main():
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('out',type=Path);p.add_argument('generated',type=Path);p.add_argument('runtime',type=Path);p.add_argument('--base-manifest',default=BASE);p.add_argument('--base-runtime',default=BASE_RUNTIME);a=p.parse_args();assert not a.out.exists();assert sha(a.base/'hive-build-manifest.json')==a.base_manifest and sha(a.base/'xash/runtime/hive.js')==a.base_runtime
 m=read(a.base/'hive-build-manifest.json');n=read(a.base/'shift-lab-manifest.json');assert inv(a.base,['hive-build-manifest.json'])==m['files'];assert inv(a.base,['hive-build-manifest.json','shift-lab-manifest.json'])==n['files'];g=a.generated;b=a.base/W
 matproof=read(g/'materials-proof.json');assert matproof['oldSha256']==sha(b/'arrakis_basin.bsp') and matproof['newSha256']==sha(g/'arrakis_basin.bsp') and matproof['exactCollisionAndLightmaps'];
 shutil.copytree(a.base,a.out);dest=a.out/W;changed=[]
 def overlay(src,rel):shutil.copy2(src,a.out/rel);changed.append(rel)
 overlay(a.runtime,'xash/runtime/hive.js');overlay(g/'arrakis_basin.bsp',W+'arrakis_basin.bsp');
 for name in ['arrakis_worm_head.mdl','arrakis_worm_body.mdl','manifest.json']:overlay(g/name,W+'worm/'+name)
 for name in ['AR_SAND.tga','AR_SAND_normal.tga','AR_ROCK.tga','AR_ROCK_normal.tga']:overlay(g/name,W+'materials/'+name)
 material=read(dest/'materials/manifest.json');
 for e in material:
  path=dest/'materials'/e['file'];e['sha256']=sha(path);e['bytes']=path.stat().st_size
 write(dest/'materials/manifest.json',material);changed.append(W+'materials/manifest.json')
 meta={'scope':'Original Arrakis native creature and desert embedded material candidate; no changes to route/save, native geometry or lightmaps','baseManifestSha256':a.base_manifest,'nativeQa':'pending','runtimeSha256':sha(a.runtime),'bspSha256':sha(dest/'arrakis_basin.bsp'),'wormManifestSha256':sha(dest/'worm/manifest.json'),'exactCollisionAndLightmaps':True};m['arrakisR2Candidate']=meta;n['arrakisR2Candidate']=meta;n['kind']='private-arrakis-r2-native-qa-candidate-NOT-RELEASED';n['changedFiles'].update({x:sha(a.out/x) for x in changed});n['files']=inv(a.out,['hive-build-manifest.json','shift-lab-manifest.json']);write(a.out/'shift-lab-manifest.json',n);m['files']=inv(a.out,['hive-build-manifest.json']);m['fileCount']=len(m['files']);m['totalBytes']=sum(x['bytes'] for x in m['files']);write(a.out/'hive-build-manifest.json',m)
 aa={x['path']:x['sha256'] for x in inv(a.base)};bb={x['path']:x['sha256'] for x in inv(a.out)};assert aa.keys()==bb.keys();changed.extend(['hive-build-manifest.json','shift-lab-manifest.json']);assert set(changed)=={k for k in aa if aa[k]!=bb[k]};print(json.dumps({'status':'exact-isolation-pass','nativeQa':'pending','fileCount':len(bb),'changed':sorted(changed),'manifestSha256':sha(a.out/'hive-build-manifest.json'),'runtimeSha256':sha(a.out/'xash/runtime/hive.js'),'bspSha256':sha(dest/'arrakis_basin.bsp')},indent=2))
if __name__=='__main__':main()
