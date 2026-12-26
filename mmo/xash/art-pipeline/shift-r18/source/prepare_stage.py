import os,sys,json,hashlib,shutil
from pathlib import Path
r=Path(__file__).resolve().parent;root=r.parent;base=root/'hive-r17/hive-shift-v58-r17-queue-resident-checked-dist';q=r/'qa-r18';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();BASE='108a36fdfffaaafe69faeb4852d8374b4acc8e50';BM='59c3c71e3ead6929f0b510e462306332dcf8e3f65c07a2a197bd5a30093fc62e';assert sha(base/'hive-build-manifest.json')==BM and not q.exists()
files={'xash/shift/hive_shift_vii_art.bsp':r/'materials/hive_shift_vii_art.bsp','xash/runtime/hive.js':r/'work/source/mmo/xash/view/runtime/hive.js'}
for p in sorted((r/'materials').glob('*.tga')):files['xash/shift/materials/'+p.name]=p
for p in sorted((r/'kit/native').iterdir()):files['xash/shift/authority-kit/'+p.name]=p
shutil.copytree(base,q,copy_function=os.link)
for rel,p in files.items():
 t=q/rel;t.parent.mkdir(exist_ok=True,parents=True)
 if t.exists():t.unlink()
 os.link(p,t)
m=json.loads((q/'shift-lab-manifest.json').read_text());(q/'shift-lab-manifest.json').unlink();(q/'hive-build-manifest.json').unlink();m.update(kind='private-r18-authority-axis-candidate',baseSourceCommit=BASE,baseManifestSha256=BM,changedFiles=sorted(files),removedFiles=[]);m['files']=[dict(path=f.relative_to(q).as_posix(),bytes=f.stat().st_size,sha256=sha(f)) for f in sorted(q.rglob('*')) if f.is_file()];(q/'shift-lab-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');sys.path.insert(0,str(root/'arrakis-r12/source'));from production_manifest import write_manifest,verify_manifest
write_manifest(q,BASE);d=verify_manifest(q);ob={f.relative_to(base).as_posix():sha(f) for f in base.rglob('*') if f.is_file()};nb={f.relative_to(q).as_posix():sha(f) for f in q.rglob('*') if f.is_file()};assert not set(ob)-set(nb);assert {p for p in nb if nb[p]!=ob.get(p)}==set(files)|{'shift-lab-manifest.json','hive-build-manifest.json'};bsp=json.load(open(r/'materials/authority-bsp.proof.json'));assert nb['xash/shift/hive_shift_vii_art.bsp']==bsp['candidateSHA'];proof=dict(status='exact-candidate-staged',base=BASE,baseManifest=BM,manifest=nb['hive-build-manifest.json'],files=len(nb),nested=d['declaredAssetHashesVerified'],changed={k:nb[k] for k in files},allOtherPriorBytesExact=True,bspPhysicalExact=True);(r/'stage-r18.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof)
