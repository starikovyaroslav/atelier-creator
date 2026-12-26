"""Exact candidate metadata-only seal after full native gate and source CAS."""
from pathlib import Path
import json,hashlib,os,shutil
from production_manifest import write_manifest,verify_manifest
R=Path(__file__).resolve().parent;C=R/'qa-r28-v67';O=R/'hive-shift-v68-r28-weigh-hall-checked-dist';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
s=json.loads((R/'proof/stage-r28.json').read_text());g=json.loads((R/'git-source-cas.proof.json').read_text());a=json.loads((R/'actual-r28-full/audit.json').read_text());b=json.loads((R/'actual-v67-baseline/audit.json').read_text());c=json.loads((R/'actual-r28-art/audit.json').read_text())
assert g['base']==s['sourceCommit']=='da32ce0fd3ff958f43c05498275cbcac9999e417' and g['baseTree']=='6924175c470a9523f99356239502847c76b57d80' and g['remoteMainExact'] and g['ahead']==1 and g['behind']==0
assert H(C/'hive-build-manifest.json')==s['manifest'] and H(C/'shift-lab-manifest.json')==s['shift'] and not O.exists()
assert a['save']==a['restored'] and [x['action'] for x in a['save']['history']][-2:]==['ration','exit'] and len(a['save']['history'])==8
assert [x['state'] for x in a['lightProof']]==['original','hall','original','hall','original'];assert len(a['mountReceipts'])==2
assert all(x['mounted']==92 and x['verified']==92 and x['packs']==2 for q in [a,b,c] for x in q['mountReceipts'])
assert all(not q['errors'] and not q['external'] and q['sockets']==0 for q in [a,b,c])
assert len(c['stations'])==3 and all(x['delta']['yawDeg']==x['delta']['pitchDeg']==0 and x['delta']['positionU']<12.5 for x in c['stations'])
assert len([x for x in a['nativeMotion'] if x['kind']=='existing-stock-contact'])==2 and any(x['kind']=='hall-native-jump-crouch' for x in a['nativeMotion'])
shutil.copytree(C,O,copy_function=os.link)
m=json.loads((O/'shift-lab-manifest.json').read_text());(O/'shift-lab-manifest.json').unlink();(O/'hive-build-manifest.json').unlink();m.update(kind='private-shift-v68-r28-weigh-hall-checked',sourceCommit=g['sha'],sourceTree=g['tree'],weighHallActualStatus='three native matched normal art views; exact genuine prior #6 visible import, both stock contacts, jump/crouch, gate return/reentry light restore, ration and exit #7/#8, exact save reload',r28ActualCandidateManifest=s['manifest'],r28ActualFullAudit=H(R/'actual-r28-full/audit.json'),r28ActualArtAudit=H(R/'actual-r28-art/audit.json'),r28ActualBaselineAudit=H(R/'actual-v67-baseline/audit.json'))
m['files']=[dict(path=f.relative_to(O).as_posix(),bytes=f.stat().st_size,sha256=H(f)) for f in sorted(O.rglob('*')) if f.is_file()]
(O/'shift-lab-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');write_manifest(O,g['sha']);v=verify_manifest(O)
old={f.relative_to(C).as_posix():H(f) for f in C.rglob('*') if f.is_file()};new={f.relative_to(O).as_posix():H(f) for f in O.rglob('*') if f.is_file()};assert set(old)==set(new) and {k for k in new if new[k]!=old[k]}=={'hive-build-manifest.json','shift-lab-manifest.json'} and len(new)==424
assert v['declaredAssetHashesVerified']==257 and v['materialTransport']['logicalMaterialsVerified']==173
sz=[(f.stat().st_size,f.relative_to(O).as_posix()) for f in O.rglob('*') if f.is_file()];total=sum(x[0] for x in sz);mx=max(sz);assert total<256*1024**2 and mx[0]<=20*1024**2
proof={**s,'status':'checked-v68-r28-weigh-hall','sourceCommit':g['sha'],'sourceTree':g['tree'],'sourcePaths':g['verifiedSourcePaths'],'actualCandidateManifest':s['manifest'],'manifest':new['hive-build-manifest.json'],'shift':new['shift-lab-manifest.json'],'actualFullAudit':H(R/'actual-r28-full/audit.json'),'actualArtAudit':H(R/'actual-r28-art/audit.json'),'actualBaselineAudit':H(R/'actual-v67-baseline/audit.json'),'actualRequests':sum(len(q['nativeRequests']) for q in [a,b,c]),'actualBootMounts':4,'actualSaveRestored':True,'actualNativeContacts':2,'actualNativeJumpCrouch':True,'actualLightStatePath':[x['state'] for x in a['lightProof']],'allOtherCandidateBytesExact':True,'expandedBytes':total,'maxFileBytes':mx[0],'maxFilePath':mx[1],'capacityMargin':256*1024**2-total,'noDeploy':True}
(R/'final-v68.proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
