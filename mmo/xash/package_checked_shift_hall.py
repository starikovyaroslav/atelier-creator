"""Stamp exact V26/Hall map-only release on both fresh native receipts; no publication."""
import argparse,json,shutil
from pathlib import Path
from production_manifest import digest,inventory
from stage_hall_v26 import MAP,OLD,NEW
BASE='9c27ceb87cd7a87ba7f0ce7e43cc7c629585f06e263f4b4a0f173069a12bb218'
BASE_LAB='933c01b50b50a874b1c929fa5e19320be0cec7f771b96ff5a3d3ac2890d441d5'
QA='c6e579a7f118cbf9aede98fd4ca941d1cd01b34b7be0d721098a34b2f6fb04a4'
SOURCE='d3873c614669d33233855e742329d101b3769cd2'
ACTIONS={'legal':['accept','service-access','record-signal','print-counter-copy','legal','ration','exit'],'witness':['accept','listen','worker-copy','confirm-witness','witness','ration','exit']}
def read(p):return json.loads(p.read_text())
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def rows(root,exclude):return [{'path':p.relative_to(root).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(root.rglob('*'),key=lambda p:p.relative_to(root).as_posix()) if p.is_file() and p.relative_to(root).as_posix() not in exclude]
def valid(p,outcome):
 r=read(p);assert r['status']=='pass' and r['outcome']==outcome and r['bspSha']==NEW
 assert [e['action'] for e in r['save']['history']]==ACTIONS[outcome]
 assert r['restored']['rationMode']==outcome+'_paid' and r['restored']['gate']=='true'
 assert r['projection']['ivo']==('admitted' if outcome=='witness' else 'waiting')
 assert r['errors']==r['external']==[] and r['sockets']==0
 assert len(r['nativeRequests'])==2 and all(q['status']==200 and int(q['size'])==4999784 for q in r['nativeRequests'])
 assert [s['kind'] for s in r['scenes']]==[outcome,'ration'] and all(s['mode']=='complete' and s['initial']=='playing' and sum((a-b)**2 for a,b in zip(s['before'][:3],s['after'][:3]))<4 for s in r['scenes'])
 assert len(r['castWitness'])==2 and len(r['castWitness'][0]['loaded'])==7 and r['castWitness'][0]['loaded']==r['castWitness'][1]['loaded']
 return digest(p)
def pack(base,candidate,out,source_commit,witness,legal,art):
 assert not out.exists() and base.resolve()!=candidate.resolve() and out.resolve() not in (base.resolve(),candidate.resolve())
 raw=read(base/'hive-build-manifest.json'); lab=read(base/'shift-lab-manifest.json'); qa=read(candidate/'shift-lab-manifest.json')
 assert digest(base/'hive-build-manifest.json')==BASE and digest(base/'shift-lab-manifest.json')==BASE_LAB and digest(candidate/'shift-lab-manifest.json')==QA
 assert raw['sourceCommit']==lab['sourceCommit']==SOURCE and raw['titheRelease']==lab['titheRelease']
 baseline=inventory(base,SOURCE);assert raw['declaredAssetHashesVerified']==164 and baseline['declaredAssetHashesVerified']==175 # V26 metadata omitted 11 new Tithe MDL declarations; exact bytes verified
 assert {k:v for k,v in raw.items() if k not in ('titheRelease','declaredAssetHashesVerified')}=={k:v for k,v in baseline.items() if k!='declaredAssetHashesVerified'}
 exclude={'hive-build-manifest.json','shift-lab-manifest.json'}; a=rows(base,exclude);b=rows(candidate,exclude)
 assert len(a)==len(b)==441 and a==lab['files'] and b==qa['files'] and [r['path'] for r in a]==[r['path'] for r in b]
 assert [x['path'] for x,y in zip(a,b) if x!=y]==[MAP] and digest(base/MAP)==OLD and digest(candidate/MAP)==NEW
 w,l=valid(witness,'witness'),valid(legal,'legal'); ar=read(art);assert ar['status']=='narrow-hall-art-gate-pass-restored-diagnostic-only' and ar['bspSha']==NEW and len(ar['frames'])==13 and ar['reviewedAllFrames']
 shutil.copytree(base,out);shutil.copyfile(candidate/MAP,out/MAP)
 meta={'baseV26SourceCommit':SOURCE,'baseManifestSha256':BASE,'mapOnlyCandidateManifestSha256':QA,'mapSha256':NEW,'sourceCommit':source_commit,'nativeFreshRoutes':'legal-and-witness-pass','artScope':'13 restored diagnostic real frames; local Hall art only','witnessReceiptSha256':w,'legalReceiptSha256':l,'artReceiptSha256':digest(art)}
 lab['kind']='private-release-v26-hall-map-only-both-native-routes-tested';lab['sourceCommit']=source_commit;lab['changedFiles'][MAP]=NEW;lab['hallRelease']=meta;lab['files']=rows(out,exclude);write(out/'shift-lab-manifest.json',lab)
 prod=inventory(out,source_commit);assert prod['fileCount']==442;prod['titheRelease']=raw['titheRelease'];write(out/'hive-build-manifest.json',prod)
 assert read(out/'hive-build-manifest.json')==prod and {k:v for k,v in prod.items() if k!='titheRelease'}==inventory(out,source_commit)
 aa=rows(base,set());bb=rows(out,set());assert len(aa)==len(bb)==443 and [r['path'] for r in aa]==[r['path'] for r in bb];changed=[x['path'] for x,y in zip(aa,bb) if x!=y];assert set(changed)==exclude|{MAP}
 tithe=[x['path'] for x in a if 'tithe' in x['path'].lower()];assert len(tithe)==17 and all(digest(base/p)==digest(out/p) for p in tithe)
 return {'status':'exact-standalone-map-only-both-fresh-native-routes-pass','sourceCommit':source_commit,'fileCount':443,'productionInventory':442,'nestedInventory':441,'manifestSha256':digest(out/'hive-build-manifest.json'),'labManifestSha256':digest(out/'shift-lab-manifest.json'),'baseManifestSha256':BASE,'candidateManifestSha256':QA,'mapSha256':NEW,'changedPaths':changed,'unchangedTithePaths':tithe,'titheReleaseMetadataExact':True,'nestedDeclaredHashes':prod['declaredAssetHashesVerified'],'baseDeclaredHashesStamped':raw['declaredAssetHashesVerified'],'baseDeclaredHashesRecomputed':baseline['declaredAssetHashesVerified'],'receipts':meta}
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(n,type=Path) for n in ('base','candidate','out','witness','legal','art')];p.add_argument('--source-commit',required=True);a=p.parse_args();print(json.dumps(pack(a.base,a.candidate,a.out,a.source_commit,a.witness,a.legal,a.art),indent=2))
