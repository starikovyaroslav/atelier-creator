"""Reproduce the exact R14 Shift gallery candidate over the immutable V54
standalone. Source-only release: rebuild runtime with repo bundle_runtime.mjs,
then layer accepted originals and verify both inventories. No external media."""
import argparse,hashlib,json,os,shutil,sys
from pathlib import Path
BASE='85b152afb8263becda9f2b25edec473d7e139803'
BASE_MANIFEST='fa9b64d347faf0cdcd68437374837f3c11d3f6780d3875b8cc60629a6bf59709'
CANDIDATE_MANIFEST='f8f466c01ec5551a543bf58bb69aa00ad6007c5e41b1dfb2f3dc5ba614edaeb1'
EXPECTED={
'xash/shift/hive_shift_vii_art.bsp':'5f5adacdf02de710e69715978cb7160fd1800d841a316ccb8923a40571c215a5',
'xash/runtime/hive.js':'764a97aa9cd374ce6b12210aca15f60ea3c16ecdbde22ed4a18a33d425c67e3f',
'xash/campaign.css':'27b7ba48bd9033c0dc94ad9b7ef97424894554e5ac04f46fb05080b00468278b',
'xash/shift/materials/R14_WALL.tga':'be7b08b44e58e3794b8769a5d2c3559ab9fa95f9146c34b24e05e915cb4fff5f',
'xash/shift/materials/R14_WALL_normal.tga':'1b291766cbfea335db099fa9d421bc9bd0f439deab0fbfe84f099be9ee8a9a9b',
'xash/shift/service-kit/hive_r14_service_arch_spans.mdl':'4bd6f787fbb02858cc400ab457af58e5a6e1cc6e2c806006b2c28872bb7e9a1e',
'xash/shift/service-kit/hive_r14_service_signal_gantry.mdl':'ae4d2555e837a1f30e610d1d2b82281d6ccc9a5fa1b41d7d6c82bf4a7af9d3fb',
'xash/shift/service-kit/hive_r14_service_wall_bays.mdl':'43a1cbd1c6b05ac2b6a4849193d1eba174c2d152b233c807ed1ea69d6f3d9c85',
'xash/shift/service-kit/manifest.json':'040171e9a88c78433a20a000b6770981e0419a52f68bf366e6ec485f615143bd'}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for k in ('base','asset-root','runtime','css','out','production-manifest-dir'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--hardlink',action='store_true',help='Local scratch only, immutable base/output assets')
 a=p.parse_args();base=a.base;q=a.out;assets=a.asset_root
 sys.path.insert(0,str(a.production_manifest_dir));from production_manifest import write_manifest,verify_manifest
 assert sha(base/'hive-build-manifest.json')==BASE_MANIFEST and verify_manifest(base)['sourceCommit']==BASE
 files={'xash/shift/hive_shift_vii_art.bsp':assets/'hive_shift_vii_art.bsp','xash/runtime/hive.js':a.runtime,'xash/campaign.css':a.css}
 for f in ('R14_WALL.tga','R14_WALL_normal.tga'):files['xash/shift/materials/'+f]=assets/'materials'/f
 for f in sorted((assets/'service-kit').iterdir()):
  if f.is_file():files['xash/shift/service-kit/'+f.name]=f
 assert {r:sha(f) for r,f in files.items()}==EXPECTED
 assert not q.exists();copy=os.link if a.hardlink else shutil.copyfile
 shutil.copytree(base,q,copy_function=copy)
 for r,f in files.items():
  dst=q/r;dst.parent.mkdir(exist_ok=True,parents=True)
  if dst.exists():dst.unlink()
  copy(f,dst)
 m=json.loads((q/'shift-lab-manifest.json').read_text());(q/'shift-lab-manifest.json').unlink();(q/'hive-build-manifest.json').unlink()
 m.update(kind='private-r14-v3-service-gallery-candidate',baseSourceCommit=BASE,baseManifestSha256=BASE_MANIFEST,changedFiles=sorted(files))
 m['files']=[{'path':z.relative_to(q).as_posix(),'bytes':z.stat().st_size,'sha256':sha(z)} for z in sorted(q.rglob('*')) if z.is_file()]
 (q/'shift-lab-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
 write_manifest(q,BASE);result=verify_manifest(q);assert sha(q/'hive-build-manifest.json')==CANDIDATE_MANIFEST
 old={z.relative_to(base).as_posix():sha(z) for z in base.rglob('*') if z.is_file()}
 new={z.relative_to(q).as_posix():sha(z) for z in q.rglob('*') if z.is_file()}
 assert set(old)<=set(new) and {r for r in new if new[r]!=old.get(r)}==set(files)|{'shift-lab-manifest.json','hive-build-manifest.json'}
 assert result['fileCount']+1==524 and result['declaredAssetHashesVerified']==245
 print(json.dumps({'status':'exact-r14-candidate','manifestSHA256':CANDIDATE_MANIFEST,'files':len(new)},indent=2))
if __name__=='__main__':main()
