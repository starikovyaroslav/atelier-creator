"""Isolated private test candidate. Every unchanged physical distribution
file is hardlinked; generated/runtime/BSP/manifest replacements never write
through a parent hardlink. No renderer, no Git/network/deploy."""
import argparse,os,sys,json,hashlib,shutil,subprocess,zipfile,struct
from pathlib import Path
r=Path(__file__).resolve().parents[1];root=r.parent;P=r/'work-v58/source';q=r/'qa-r19-v58';base=root/'hive-r17/hive-shift-v58-r17-queue-resident-checked-dist';src=root/'hive-r17/work/source'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
BASE='108a36fdfffaaafe69faeb4852d8374b4acc8e50';BM='59c3c71e3ead6929f0b510e462306332dcf8e3f65c07a2a197bd5a30093fc62e';BS='6b7feb67d24bf173ef5f0911fba161e4083ec87a5eb1367a359181a8dcd191e0';BR='a44cd76ec37cf48ae0ab2e56eaae5ac2d5e3fa840c51ed9db859d7e7e526ea6c';LOADER='1148f61c7658a067f7ecd9e285ffcb910975cd7e44aed7c3accde32fa3fcc86c'
assert sha(base/'hive-build-manifest.json')==BM and sha(base/'xash/shift/hive_shift_vii_art.bsp')==BS and sha(base/'xash/runtime/hive.js')==BR
assert sha(src/'mmo/xash/view/loader.mjs')==LOADER and sha(src/'mmo/xash/view/runtime/hive.js')==BR
assert not q.exists()
sys.path.insert(0,str(root/'arrakis-r12/source'));from production_manifest import write_manifest,verify_manifest
oldcheck=verify_manifest(base);assert oldcheck['sourceCommit']==BASE and oldcheck['fileCount']==531
oldpaths={f.relative_to(base).as_posix():sha(f) for f in base.rglob('*') if f.is_file()}
assert len(oldpaths)==532
# Verify all sealed source inventory bytes before staging. The runtime
# generated loader patch has deterministic V58 output already recorded.
inv=json.load(open(r/'R19-v6-source-inventory.json'))
for p,h in inv.items():assert sha(r/p)==h,('source package changed',p)
fit=json.load(open(r/'kit/archive-kit-fit.proof.json'));assert fit['status']=='PASS'
candidateProof=json.load(open(r/'R19-v6-final.proof.json'));assert candidateProof['standaloneBSP']==sha(r/'materials/hive_shift_vii_art-v58plus-r19.bsp')
assert candidateProof['nativeManifest']==sha(r/'kit/native/manifest.json') and candidateProof['loaderModule']==sha(r/'runtime/shift-r19-records-kit.mjs')
# No clone of Git or giant dist. Source is only 5 MB, immutable files linked.
if not P.exists():
 P.parent.mkdir(exist_ok=True);shutil.copytree(src,P,copy_function=os.link,symlinks=True)
V=P/'mmo/xash/view'
# Candidate source, never modify V58 hardlink. A previous local attempt
# bundled hive.js successfully but model-export dependency meshoptimizer is
# not present, and no change to that baseline binary is requested. Rebuild
# only the one changed loader, retain model-export.js exact from V58 dist.
for source,target in [(r/'runtime/loader-v58plus-r19.mjs',V/'loader.mjs'),(r/'runtime/shift-r19-records-kit.mjs',V/'shift-r19-records-kit.mjs')]:
 if target.exists():target.unlink()
 shutil.copyfile(source,target)
if (V/'runtime/hive.js').exists():(V/'runtime/hive.js').unlink()
if (V/'runtime/model-export.js').exists():(V/'runtime/model-export.js').unlink()
expr="import {build} from 'esbuild';await build({entryPoints:[process.argv[1]],bundle:true,format:'esm',platform:'browser',outfile:process.argv[2],logLevel:'error'});"
subprocess.run(['node','--input-type=module','-e',expr,str(V/'loader.mjs'),str(V/'runtime/hive.js')],cwd=P,check=True)
assert sha(src/'mmo/xash/view/runtime/hive.js')==BR and sha(src/'mmo/xash/view/loader.mjs')==LOADER
subprocess.run(['node',str(r/'source/test_loader.mjs')],check=True)
# Build candidate-only explicit asset set.
files={
 'xash/shift/hive_shift_vii_art.bsp':r/'materials/hive_shift_vii_art-v58plus-r19.bsp',
 'xash/runtime/hive.js':V/'runtime/hive.js'
}
for p in sorted((r/'materials').glob('R19_*.tga')):files['xash/shift/materials/'+p.name]=p
for p in sorted((r/'kit/native').iterdir()):files['xash/shift/records-kit/'+p.name]=p
assert len(files)==26
shutil.copytree(base,q,copy_function=os.link)
for rel,p in files.items():
 t=q/rel;t.parent.mkdir(exist_ok=True,parents=True)
 if t.exists():t.unlink()
 os.link(p,t)
m=json.loads((q/'shift-lab-manifest.json').read_text());(q/'shift-lab-manifest.json').unlink();(q/'hive-build-manifest.json').unlink()
m.update(kind='private-r19-v6-west-records-candidate-v58',baseSourceCommit=BASE,baseManifestSha256=BM,changedFiles=sorted(files),removedFiles=[],r19NativeGateAdapterCandidate=True)
m['files']=[dict(path=f.relative_to(q).as_posix(),bytes=f.stat().st_size,sha256=sha(f)) for f in sorted(q.rglob('*')) if f.is_file()];(q/'shift-lab-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
write_manifest(q,BASE);d=verify_manifest(q)
nb={f.relative_to(q).as_posix():sha(f) for f in q.rglob('*') if f.is_file()};ob={f.relative_to(base).as_posix():sha(f) for f in base.rglob('*') if f.is_file()}
assert ob==oldpaths and len(nb)==556 and d['declaredAssetHashesVerified']==248
assert not set(ob)-set(nb);assert {p for p in nb if nb[p]!=ob.get(p)}==set(files)|{'shift-lab-manifest.json','hive-build-manifest.json'}
assert not (set(files)&{p for p in ob if p.startswith('xash/shift/cast/')})
hardlinked=[p for p in ob if nb.get(p)==ob[p] and (base/p).stat().st_ino==(q/p).stat().st_ino];assert len(hardlinked)==528
# No audio content added or physical media paths in destination. Baseline
# bootstrap/extras is the exact already-pinned engine artifact. Inspect zip
# member names and all stage paths; no recording/song or new archive.
suffix={'.wav','.mp3','.ogg','.opus','.flac','.m4a','.aac','.mid','.midi','.aiff','.wma'}
audio=[p for p in nb if Path(p).suffix.lower() in suffix or any(x in Path(p).parts for x in ('audio','music','sound'))]
with zipfile.ZipFile(q/'xash/runtime/extras.pk3') as z:
 ex=z.namelist();audioExtras=[p for p in ex if Path(p).suffix.lower() in suffix or any(x in Path(p).parts for x in ('audio','music','sound'))]
assert not audio and not audioExtras
B=(base/'xash/shift/hive_shift_vii_art.bsp').read_bytes();N=(q/'xash/shift/hive_shift_vii_art.bsp').read_bytes()
def lumps(a):return [a[q0:q0+n] for i in range(15) for q0,n in [struct.unpack_from('<ii',a,4+i*8)]]
oldL,newL=lumps(B),lumps(N);assert [i for i in range(15) if oldL[i]!=newL[i]]==[2,6,7]
# Check shift file inventory exact separately from outer manifest.
m1=json.loads((q/'shift-lab-manifest.json').read_text());assert {a['path']:a['sha256'] for a in m1['files']}=={p:h for p,h in nb.items() if p not in ['shift-lab-manifest.json','hive-build-manifest.json']}
proof=dict(status='exact-r19-v6-v58-candidate-staged-offline-actual-pending',base=BASE,baseManifest=BM,manifest=nb['hive-build-manifest.json'],shiftManifest=nb['shift-lab-manifest.json'],runtime=nb['xash/runtime/hive.js'],bsp=nb['xash/shift/hive_shift_vii_art.bsp'],files=len(nb),nested=d['declaredAssetHashesVerified'],physicalBytes=sum((q/p).stat().st_size for p in nb),changed={k:nb[k] for k in files},allOtherPriorBytesExact=True,hardlinkedUnchanged=len(hardlinked),castExact=True,bsplumpsChanged=[2,6,7],bspPhysicalExact=True,audioPhysicalFiles=audio,audioExtrasMembers=audioExtras,extrasMembers=len(ex),noRenderer=True,noCommit=True,noDeploy=True,sourcePackageSha256=sha(r/'R19-v6-source-only.tar.gz'),sourceManifest=sha(r/'R19-v6-source-inventory.json'))
(r/'stage-r19-v58.proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps({k:v for k,v in proof.items() if k!='changed'},indent=2))
