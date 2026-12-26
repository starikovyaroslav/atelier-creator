from pathlib import Path
import json,hashlib,os,shutil,sys,subprocess
r=Path(__file__).resolve().parent;root=r.parent;parent=root/'hive-r22-signal/hive-shift-v63-r22-signal-cathedral-checked-dist';src=root/'hive-r22-signal/work/source';out=r/'qa-r23-v63';work=r/'work/source';assert not out.exists()
sys.path.insert(0,str(root/'hive-transport-shards'));from production_manifest import verify_manifest,write_manifest
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();p=json.load(open(root/'hive-r22-signal/final-v63.proof.json'));commit='a3cd1057fb3ab4864fbc0eaf045d97503ba29f90';assert p['commit']==commit and p['tree']=='527cc4ba8fa66782790f356f7526fcbc951e576b'
assert H(parent/'hive-build-manifest.json')==p['manifest']=='a30a893e543f5df5a91a405dec32f587080902c5a9795d3dacfd7835c92a31a4'
assert H(parent/'xash/runtime/hive.js')==H(src/'mmo/xash/view/runtime/hive.js')==p['runtime']
assert H(parent/'xash/shift/hive_shift_vii_art.bsp')==p['bsp']=='b89c3124350efe279c63143b54b7786784a23f8ac661e0f2abe8e6534000d121'
v0=verify_manifest(parent);assert v0['sourceCommit']==commit and v0['declaredAssetHashesVerified']==252 and v0['materialTransport']['logicalMaterialsVerified']==173
changes={}
for f in (r/'source-commit/mmo/xash').rglob('*.mjs'):
 if 'art-pipeline' in f.parts:continue
 name=f.relative_to(r/'source-commit').as_posix();assert H(src/name)==H(r/'audit'/f.name) and H(work/name)==H(f);changes[name]=H(f)
assert len(changes)==11
vv=work/'mmo/xash/view';(vv/'runtime/hive.js').unlink()
expr="import {build} from 'esbuild';await build({entryPoints:[process.argv[1]],bundle:true,format:'esm',platform:'browser',outfile:process.argv[2],logLevel:'error'});"
subprocess.run(['node','--input-type=module','-e',expr,'mmo/xash/view/loader.mjs','mmo/xash/view/runtime/hive.js'],cwd=work,check=True)
subprocess.run(['node','--check',str(vv/'runtime/hive.js')],check=True)
assert H(vv/'loader.mjs')==H(src/'mmo/xash/view/loader.mjs') and H(vv/'authority-scatter.mjs')==H(src/'mmo/xash/view/authority-scatter.mjs')
shutil.copytree(parent,out,copy_function=os.link);f=out/'xash/runtime/hive.js';f.unlink();os.link(vv/'runtime/hive.js',f)
m=json.load(open(out/'shift-lab-manifest.json'));(out/'shift-lab-manifest.json').unlink();(out/'hive-build-manifest.json').unlink();m.update(kind='private-r23-personal-ration-tradeoff-v63-candidate',r23BaseSourceCommit=commit,r23BaseManifestSha256=p['manifest'],r23ActualStatus='pending',changedFiles=['xash/runtime/hive.js'],removedFiles=[])
m['files']=[dict(path=f.relative_to(out).as_posix(),bytes=f.stat().st_size,sha256=H(f)) for f in sorted(out.rglob('*')) if f.is_file()]
(out/'shift-lab-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');write_manifest(out,commit);v=verify_manifest(out)
a={f.relative_to(parent).as_posix():H(f) for f in parent.rglob('*') if f.is_file()};b={f.relative_to(out).as_posix():H(f) for f in out.rglob('*') if f.is_file()};assert set(a)==set(b) and {k for k in a if a[k]!=b[k]}=={'xash/runtime/hive.js','hive-build-manifest.json','shift-lab-manifest.json'} and v['declaredAssetHashesVerified']==252 and v['materialTransport']==v0['materialTransport']
total=sum(f.stat().st_size for f in out.rglob('*') if f.is_file());maxfile=max((f.stat().st_size,f.relative_to(out).as_posix()) for f in out.rglob('*') if f.is_file());assert total<256*1024*1024 and maxfile[0]<=20*1024*1024
proof=dict(status='R23_EXACT_V63_OFFLINE_CANDIDATE',base=commit,baseManifest=p['manifest'],manifest=b['hive-build-manifest.json'],shiftManifest=b['shift-lab-manifest.json'],bsp=b['xash/shift/hive_shift_vii_art.bsp'],runtime=b['xash/runtime/hive.js'],client=b['xash/runtime/hive_client.wasm'],profile=b['xash/transport/material-packs.json'],physicalFiles=len(b),nested=252,logicalMaterials=173,sourceModules=changes,allOtherPhysicalBytesExact=True,allTransportArchivesExact=True,preservedR21Fx=True,wholeNativeBspByteExact=True,expandedBytes=total,maxFileBytes=maxfile[0],maxFilePath=maxfile[1],noRenderer=True,noCommit=True,noDeploy=True)
(r/'stage-r23-v63.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
