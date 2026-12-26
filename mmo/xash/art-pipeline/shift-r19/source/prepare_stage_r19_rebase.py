"""Rebase R19 ONLY on an explicitly pinned accepted R18 source+stage.
Not invoked here. No renderer, commit, deployment, or full distribution copy.
Requires exact accepted source/manifest hashes; rejects stale parent proof."""
import argparse,os,sys,json,hashlib,shutil,subprocess,zipfile,struct,re
from pathlib import Path
r=Path(__file__).resolve().parents[1];root=r.parent
p=argparse.ArgumentParser()
for n in ('base','source'):p.add_argument('--'+n,type=Path,required=True)
for n in ('parent-commit','manifest-sha256','bsp-sha256','runtime-sha256','name'):p.add_argument('--'+n,required=True)
a=p.parse_args();base=a.base.resolve();src=a.source.resolve();assert re.fullmatch(r'r19-[a-z0-9-]+',a.name)
P=r/('work-'+a.name)/'source';q=r/('qa-'+a.name);assert not P.exists() and not q.exists()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sys.path.insert(0,str(root/'arrakis-r12/source'));from production_manifest import write_manifest,verify_manifest
oldcheck=verify_manifest(base);assert oldcheck['sourceCommit']==a.parent_commit
for f,expect in [('hive-build-manifest.json',a.manifest_sha256),('xash/shift/hive_shift_vii_art.bsp',a.bsp_sha256),('xash/runtime/hive.js',a.runtime_sha256)]:assert sha(base/f)==expect
assert sha(src/'mmo/xash/view/runtime/hive.js')==a.runtime_sha256
assert 'shiftR18Kit' in (src/'mmo/xash/view/loader.mjs').read_text(),'Expected accepted R18 source'
assert a.bsp_sha256!='4693859a10b6ad54307aa66794cd897c16ee5f2e5ada78faae7580fd746cdb04','Held R18 V2 MUST NOT be used'
assert a.bsp_sha256!='6b7feb67d24bf173ef5f0911fba161e4083ec87a5eb1367a359181a8dcd191e0','Use exact standalone V58 stage recipe instead'
oldpaths={f.relative_to(base).as_posix():sha(f) for f in base.rglob('*') if f.is_file()}
# R19 exact sealed bytes; the source remap script additionally validates exact
# R18 face ID scope, verifies original V58 nonvisual lumps and no overlap.
inv=json.load(open(r/'R19-v6-source-inventory.json'));assert all(sha(r/k)==h for k,h in inv.items())
P.parent.mkdir();mergebsp=P.parent/'hive_shift_vii_art.bsp';mergeproof=P.parent/'R19-composite.proof.json'
subprocess.run(['python',str(r/'source/remap_archive_bsp.py'),'--base',str(base/'xash/shift/hive_shift_vii_art.bsp'),'--out',str(mergebsp),'--proof',str(mergeproof)],check=True)
mp=json.load(open(mergeproof));assert mp['inputSHA']==a.bsp_sha256 and mp['existingR18FaceCount']>0 and mp['R18Overlap']==0 and mp['faces']==2024
shutil.copytree(src,P,copy_function=os.link,symlinks=True);V=P/'mmo/xash/view'
(V/'loader.mjs').unlink();subprocess.run(['python',str(r/'source/generate_runtime.py'),'--base',str(src/'mmo/xash/view/loader.mjs'),'--out',str(V/'loader.mjs')],check=True)
shutil.copyfile(r/'runtime/shift-r19-records-kit.mjs',V/'shift-r19-records-kit.mjs');assert sha(V/'shift-r19-records-kit.mjs')==inv['runtime/shift-r19-records-kit.mjs']
if (V/'runtime/hive.js').exists():(V/'runtime/hive.js').unlink()
if (V/'runtime/model-export.js').exists():(V/'runtime/model-export.js').unlink()
expr="import {build} from 'esbuild';await build({entryPoints:[process.argv[1]],bundle:true,format:'esm',platform:'browser',outfile:process.argv[2],logLevel:'error'});"
subprocess.run(['node','--input-type=module','-e',expr,str(V/'loader.mjs'),str(V/'runtime/hive.js')],cwd=P,check=True)
assert sha(src/'mmo/xash/view/runtime/hive.js')==a.runtime_sha256
subprocess.run(['node',str(r/'source/test_loader.mjs')],check=True)
shutil.copyfile(r/'source/check_shift_r19_actual.mjs',P/'mmo/xash/check_shift_r19_actual.mjs')
files={'xash/shift/hive_shift_vii_art.bsp':mergebsp,'xash/runtime/hive.js':V/'runtime/hive.js'}
for x in sorted((r/'materials').glob('R19_*.tga')):files['xash/shift/materials/'+x.name]=x
for x in sorted((r/'kit/native').iterdir()):files['xash/shift/records-kit/'+x.name]=x
assert len(files)==26
shutil.copytree(base,q,copy_function=os.link)
for rel,x in files.items():
 t=q/rel;t.parent.mkdir(exist_ok=True,parents=True)
 if t.exists():t.unlink()
 os.link(x,t)
m=json.loads((q/'shift-lab-manifest.json').read_text());(q/'shift-lab-manifest.json').unlink();(q/'hive-build-manifest.json').unlink()
m.update(kind='private-r19-v6-records-accepted-r18-parent',baseSourceCommit=a.parent_commit,baseManifestSha256=a.manifest_sha256,changedFiles=sorted(files),removedFiles=[],r19NativeGateAdapterCandidate=True)
m['files']=[dict(path=f.relative_to(q).as_posix(),bytes=f.stat().st_size,sha256=sha(f)) for f in sorted(q.rglob('*')) if f.is_file()];(q/'shift-lab-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
write_manifest(q,a.parent_commit);d=verify_manifest(q)
nb={f.relative_to(q).as_posix():sha(f) for f in q.rglob('*') if f.is_file()};ob={f.relative_to(base).as_posix():sha(f) for f in base.rglob('*') if f.is_file()}
assert ob==oldpaths and not set(ob)-set(nb)
assert len(nb)==len(ob)+24 and d['declaredAssetHashesVerified']==oldcheck['declaredAssetHashesVerified']+3
assert {x for x in nb if nb[x]!=ob.get(x)}==set(files)|{'shift-lab-manifest.json','hive-build-manifest.json'}
hard=[x for x in ob if nb.get(x)==ob[x] and (base/x).stat().st_ino==(q/x).stat().st_ino];assert len(hard)==len(ob)-4
assert all(nb[x]==ob[x] for x in ob if x.startswith(('xash/shift/cast/','xash/shift/authority-kit/','xash/shift/materials/R18_')))
suffix={'.wav','.mp3','.ogg','.opus','.flac','.m4a','.aac','.mid','.midi','.aiff','.wma'}
audio=[x for x in nb if Path(x).suffix.lower() in suffix or any(y in Path(x).parts for y in ('music','audio','sound'))]
with zipfile.ZipFile(q/'xash/runtime/extras.pk3') as z:audioExtras=[x for x in z.namelist() if Path(x).suffix.lower() in suffix or any(y in Path(x).parts for y in ('music','audio','sound'))]
assert not audio and not audioExtras
proof=dict(status='exact-r19-v6-accepted-r18-parent-candidate-offline-actual-pending',base=a.parent_commit,baseManifest=a.manifest_sha256,manifest=nb['hive-build-manifest.json'],shiftManifest=nb['shift-lab-manifest.json'],runtime=nb['xash/runtime/hive.js'],bsp=nb['xash/shift/hive_shift_vii_art.bsp'],files=len(nb),nested=d['declaredAssetHashesVerified'],changed={k:nb[k] for k in files},hardlinkedUnchanged=len(hard),allOtherPriorBytesExact=True,castExact=True,authorityKitExact=True,bspPhysicalExact=True,R18FaceOverlap=0,audioPhysicalFiles=audio,audioExtrasMembers=audioExtras,noRenderer=True,noCommit=True,noDeploy=True)
(r/('stage-'+a.name+'.proof.json')).write_text(json.dumps(proof,indent=2)+'\n');print(proof)
