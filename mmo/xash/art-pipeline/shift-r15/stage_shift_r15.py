"""Stage original R15 asset overrides over exact V55 standalone. Source repo
retains prior R14 files/proofs; no modification to old native BSP/client."""
import argparse,hashlib,json,os,shutil,sys
from pathlib import Path
BASE='471d86eb3318c9db9abd2a08d6c5ee0fb939662a';BASE_MANIFEST='4f0fb6f765e0951031866ba358e5c369fce0ae2683a5e87d7209109631a6cc29';CANDIDATE='730605fc59792332b847b6e1e0708e6e7e2923f24bd8c1c6d59897468bd2a226'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for x in ('base','asset-root','runtime','out','production-manifest-dir'):p.add_argument('--'+x,type=Path,required=True)
 p.add_argument('--hardlink',action='store_true');a=p.parse_args()
 sys.path.insert(0,str(a.production_manifest_dir));from production_manifest import write_manifest,verify_manifest
 assert sha(a.base/'hive-build-manifest.json')==BASE_MANIFEST and verify_manifest(a.base)['sourceCommit']==BASE
 x=a.asset_root;new='a_10be4d8253438ec1b28e.mdl';old='xash/shift/cast/a_c21ec3651897707971d5.mdl'
 files={'xash/runtime/hive.js':a.runtime,'xash/shift/cast/manifest.json':x/'cast/manifest.json','xash/shift/cast/'+new:x/'cast'/new,'xash/shift/hero/manifest.json':x/'hero/manifest.json','xash/shift/hero/shift_hero_clerk.mdl':x/'hero/shift_hero_clerk.mdl','xash/shift/service-kit/manifest.json':x/'service-kit/manifest.json'}
 expected={'xash/runtime/hive.js':'937c7ee1c685ca6fc80902a6d5f0327f386fd8b9c9a62d942992739fdb754dcb','xash/shift/cast/manifest.json':'236e3a6ab3bffd8362ee2067ec20e371499bbcfe39ea7f364147f015fa041100','xash/shift/cast/'+new:'10be4d8253438ec1b28ef23d5edf5a9883ef689f4db8c1340a6acdf3cedcdf8f','xash/shift/hero/manifest.json':'f893c6e75e06876aafec3dd618256cce601e69c4fbb3fd4da4c96bbeaf8201a9','xash/shift/hero/shift_hero_clerk.mdl':'50ba1474c535f109c740b99406a9926d5faef3e4cc1e960d14cd22609f103560'}
 # The service-only slot relocation is a manifest metadata edit, not MDL.
 sm=json.loads(files['xash/shift/service-kit/manifest.json'].read_text());oldSm=json.loads((a.base/'xash/shift/service-kit/manifest.json').read_text());assert sm['entries'][0]['slot']==21 and oldSm['entries'][0]['slot']==7;sm['entries'][0]['slot']=7;assert sm==oldSm
 assert all(sha(files[k])==v for k,v in expected.items())
 q=a.out;assert not q.exists();copy=os.link if a.hardlink else shutil.copyfile;shutil.copytree(a.base,q,copy_function=copy);(q/old).unlink()
 for rel,f in files.items():
  dst=q/rel
  if dst.exists():dst.unlink()
  copy(f,dst)
 m=json.loads((q/'shift-lab-manifest.json').read_text());(q/'shift-lab-manifest.json').unlink();(q/'hive-build-manifest.json').unlink()
 m.update(kind='private-r15-registrar-scene-candidate',baseSourceCommit=BASE,baseManifestSha256=BASE_MANIFEST,changedFiles=sorted(files),removedFiles=[old])
 m['files']=[{'path':z.relative_to(q).as_posix(),'bytes':z.stat().st_size,'sha256':sha(z)} for z in sorted(q.rglob('*')) if z.is_file()]
 (q/'shift-lab-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');write_manifest(q,BASE);d=verify_manifest(q)
 assert sha(q/'hive-build-manifest.json')==CANDIDATE and d['fileCount']+1==524 and d['declaredAssetHashesVerified']==245
 before={z.relative_to(a.base).as_posix():sha(z) for z in a.base.rglob('*') if z.is_file()};after={z.relative_to(q).as_posix():sha(z) for z in q.rglob('*') if z.is_file()};assert set(before)-set(after)=={old};assert {k for k in after if after[k]!=before.get(k)}==set(files)|{'hive-build-manifest.json','shift-lab-manifest.json'}
 print('exact R15 candidate',CANDIDATE)
if __name__=='__main__':main()
