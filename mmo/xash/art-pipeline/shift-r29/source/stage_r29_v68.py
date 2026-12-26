from pathlib import Path
import hashlib,json,os,sys,shutil
r=Path(__file__).resolve().parent;root=r.parent.parent
sys.path.insert(0,str(root/'hive-transport-shards'));from production_manifest import verify_manifest,write_manifest
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
base=root/'hive-r28-weigh/hive-shift-v68-r28-weigh-hall-checked-dist';out=r/'qa-r29-v68';baseline=r/'base/mmo/xash';work=r/'work/mmo/xash';proof=json.load(open(root/'hive-r28-weigh/final-v68.proof.json'))
assert H(base/'hive-build-manifest.json')==proof['manifest'];assert H(base/'xash/runtime/hive.js')==H(baseline/'view/runtime/hive.js')==proof['runtime']
v=verify_manifest(base);commit=v['sourceCommit'];assert commit==proof['sourceCommit']
changed={'design/shift-vii-contract.mjs',*('view/shift-'+n+'.mjs' for n in ['vii-domain','playable-domain','narrative','quick-talk','npc-brain','ui','evidence-ui','vii-runtime'])}
basefiles={f.relative_to(baseline).as_posix():H(f) for f in baseline.rglob('*') if f.is_file()};workfiles={f.relative_to(work).as_posix():H(f) for f in work.rglob('*') if f.is_file() and f.name!='check_r29_actual.mjs'};assert set(basefiles)==set(workfiles);assert {k for k in basefiles if basefiles[k]!=workfiles[k]}==changed
for k in changed:assert not (work/k).is_symlink() and (work/k).stat().st_ino!=(baseline/k).stat().st_ino
assert not out.exists();shutil.copytree(base,out,copy_function=os.link)
f=out/'xash/runtime/hive.js';f.unlink();os.link(r/'output/hive.js',f)
m=json.load(open(out/'shift-lab-manifest.json'));(out/'shift-lab-manifest.json').unlink();(out/'hive-build-manifest.json').unlink();m.update(kind='private-r29-v68-witness-copy-custody-offline-candidate',r29SourceBase=commit,r29ActualStatus='pending',changedFiles=['xash/runtime/hive.js']);m['files']=[dict(path=f.relative_to(out).as_posix(),bytes=f.stat().st_size,sha256=H(f)) for f in sorted(out.rglob('*')) if f.is_file()]
(out/'shift-lab-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');write_manifest(out,commit);verify=verify_manifest(out)
a={f.relative_to(base).as_posix():H(f) for f in base.rglob('*') if f.is_file()};b={f.relative_to(out).as_posix():H(f) for f in out.rglob('*') if f.is_file()};assert set(a)==set(b) and {k for k in a if a[k]!=b[k]}=={'xash/runtime/hive.js','hive-build-manifest.json','shift-lab-manifest.json'}
assert verify['declaredAssetHashesVerified']==257 and verify['materialTransport']['logicalMaterialsVerified']==173
assert verify['totalBytes']<256*1024**2 and max(f.stat().st_size for f in out.rglob('*') if f.is_file())<25*1024**2
s=dict(status='R29 V68 offline exact, actual pending',base=commit,parentManifest=proof['manifest'],manifest=b['hive-build-manifest.json'],shiftManifest=b['shift-lab-manifest.json'],runtime=b['xash/runtime/hive.js'],bsp=b['xash/shift/hive_shift_vii_art.bsp'],client=b['xash/runtime/hive_client.wasm'],profile=b['xash/transport/material-packs.json'],castManifest=b['xash/shift/cast/manifest.json'],allOtherPhysicalBytesExact=True,sourceModuleChanges={k:workfiles[k] for k in sorted(changed)},sourceParentHashes={k:basefiles[k] for k in sorted(changed)},files=len(b),physicalBytes=verify['totalBytes'],maxFile=max(f.stat().st_size for f in out.rglob('*') if f.is_file()))
(r/'stage-r29-v68.proof.json').write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(s,indent=2))
