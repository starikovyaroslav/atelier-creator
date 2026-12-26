import os,sys,json,hashlib,shutil
from pathlib import Path
r=Path(__file__).resolve().parent;root=r.parent;base=root/'hive-r15/hive-shift-v56-r15-registrar-checked-dist';q=r/'qa-r16';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();BASE='e9653eab44bed64087f8bae130007e2a50a748da';BASE_MANIFEST='2a56462c4ed2711b54aa92a1827b7953ea940dded3d838bff30bb09e288a516f'
assert sha(base/'hive-build-manifest.json')==BASE_MANIFEST;assert not q.exists();assets=r/'assets/cast';assets.mkdir(parents=True,exist_ok=True);v=r/'work/source/mmo/xash/view';cast=json.loads((base/'xash/shift/cast/manifest.json').read_text());files={};rem=[];data={}
for style,p in [('shift-clerk',r/'clerk-native/worker-weighted.mdl'),('shift-ivo',r/'ivo/clerk-native/worker-weighted.mdl')]:
 a=next(x for x in cast if x['style']==style);old=a['file'];rem.append('xash/shift/cast/'+old);s=sha(p);name='a_'+s[:20]+'.mdl';(assets/name).write_bytes(p.read_bytes());a.update(dict(hash=s[:20],file=name,sha=s,bytes=p.stat().st_size));files['xash/shift/cast/'+name]=assets/name
 if style=='shift-clerk':a['provenance']='Microsoft Rocketbox Business_Male_01 MIT; original Blender fitted VII tunic; clean captured native gait and hand-clearance correction';
 else:
  proof=json.loads((r/'ivo/clerk-native/contact-proof.json').read_text());a.update(stride=proof['Walk_Loop']['strideM'],turnDuration=proof['CMU_Turn_90']['nativeDurationS'],turnHeading=proof['CMU_Turn_90']['runtimeRecordedHeadingDeg'],provenance='Microsoft Rocketbox Construction_Male_04 MIT; original Blender inner work-trouser seam and actual CMU/UAL body-specific rigid clearance, V56 role palette retained')
 data[style]={'old':old,'new':name,'sha':s,'bytes':p.stat().st_size}
(assets/'manifest.json').write_text(json.dumps(cast,ensure_ascii=False,indent=2)+'\n');files['xash/shift/cast/manifest.json']=assets/'manifest.json';files['xash/runtime/hive.js']=v/'runtime/hive.js';shutil.copytree(base,q,copy_function=os.link)
for rel in rem:(q/rel).unlink()
for rel,f in files.items():
 t=q/rel
 if t.exists():t.unlink()
 os.link(f,t)
m=json.loads((q/'shift-lab-manifest.json').read_text());(q/'shift-lab-manifest.json').unlink();(q/'hive-build-manifest.json').unlink();m.update(kind='private-r16-registration-traffic-candidate',baseSourceCommit=BASE,baseManifestSha256=BASE_MANIFEST,changedFiles=sorted(files),removedFiles=sorted(rem));m['files']=[{'path':p.relative_to(q).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(q.rglob('*')) if p.is_file()];(q/'shift-lab-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
sys.path.insert(0,str(root/'arrakis-r12/source'));from production_manifest import write_manifest,verify_manifest
write_manifest(q,BASE);d=verify_manifest(q);ob={p.relative_to(base).as_posix():sha(p) for p in base.rglob('*') if p.is_file()};nb={p.relative_to(q).as_posix():sha(p) for p in q.rglob('*') if p.is_file()};assert set(ob)-set(nb)==set(rem);assert {p for p in nb if nb[p]!=ob.get(p)}==set(files)|{'shift-lab-manifest.json','hive-build-manifest.json'};assert ob['xash/shift/hive_shift_vii_art.bsp']==nb['xash/shift/hive_shift_vii_art.bsp'];proof=dict(status='exact-candidate-staged',base=BASE,baseManifest=BASE_MANIFEST,manifest=nb['hive-build-manifest.json'],files=len(nb),nested=d['declaredAssetHashesVerified'],models=data,changed={k:nb[k] for k in files},removed={k:ob[k] for k in rem},allOtherPriorBytesExact=True);(r/'stage-r16.proof.json').write_text(json.dumps(proof,indent=2));print(proof)
