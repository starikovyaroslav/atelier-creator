"""Release exact ordinary replay candidate only after real normal UI and both core paths.
Do not mutate V24; no publication. Existing save fixture and replay are validated
in addition to two independent complete native endings.
"""
import argparse,json,shutil,tempfile
from pathlib import Path
from production_manifest import digest,verify_manifest,write_manifest
from check_hive_release_package import check
from package_checked_shift import files,verified_art_receipts,checked_cast_overlay
from package_checked_shift_ux import valid_launch
BASE_MANIFEST='9f2045e0ad35c702bed4388a53253f688bf48366d2fe0b6630ba725543aaa4f1'
BASE_SOURCE='54444e0f98db95078e55279181753e6c2b3e9d43'
REPLAY_PATHS=('xash/runtime/hive.js','xash/campaign.css')
CHECK_PATHS=REPLAY_PATHS+('xash/index.html','index.html','xash/shift/hive_shift_vii_art.bsp','xash/shift/cast/manifest.json')
def valid_replay(r,actual,old_source):
    assert r['status']=='pass' and r['replayFixtureHashes']==actual
    assert r['historicalFixtureSha256']==digest(old_source)
    old=json.loads(old_source.read_text())['save'];p=r['replay']
    for name in ['existingLaunch','incompleteLaunch','restoredLaunch']:valid_launch(p[name],'Продолжить смену VII')
    assert len(p['archiveBefore'])==1 and json.loads(p['archiveBefore'][0]['raw'])==old
    fresh=p['replayStart']['save'];assert fresh['origin']=='courier' and [e['action'] for e in fresh['history']]==['accept'] and p['replayStart']['archiveUnchanged']
    skill=p['skillLesson'];assert skill['origin']=='courier' and skill['xp']==25
    assert [a['action'] for a in skill['prior']['history']]==['accept','listen','skill-trust-copy','confirm-witness','read-rule']
    assert skill['trained']['history'][:-1]==skill['prior']['history']
    assert skill['trained']['history'][-1]=={'type':'train','skill':'technique'}
    bank=[json.loads(a['raw']) for a in p['archiveAfter']];assert len(bank)==2 and old in bank and skill['trained'] in bank
    assert p['restored']['save']==old and p['restored']['mode']=='witness_paid' and p['restored']['gate']=='true' and p['restored']['camera']
    assert sum((a-b)**2 for a,b in zip(p['restored']['priorPose'][:2],p['restored']['moved'][:2]))>81
    assert not r['errors'] and not r['external'] and r['sockets']==0
    assert len(r['castWitness'])==2 and len(r['castWitness'][0]['loaded'])==7 and r['castWitness'][0]['loaded']==r['castWitness'][1]['loaded']
def pack(base,candidate,out,source_commit,witness,legal,replay):
    base,candidate,out=map(lambda p:Path(p).resolve(),(base,candidate,out))
    assert not out.exists() and base not in out.parents and candidate not in out.parents
    assert digest(base/'hive-build-manifest.json')==BASE_MANIFEST
    assert verify_manifest(base)['sourceCommit']==BASE_SOURCE
    report=json.loads((candidate/'shift-lab-manifest.json').read_text())
    assert report['kind']=='production-replay-candidate-not-release'
    a=files(base,{'shift-lab-manifest.json','hive-build-manifest.json'});b=files(candidate,{'shift-lab-manifest.json','hive-build-manifest.json'})
    assert b==report['files'] and [r['path'] for r in a]==[r['path'] for r in b]
    changed={x['path'] for x,y in zip(a,b) if x!=y};assert changed==set(REPLAY_PATHS),changed
    actual={p:digest(candidate/p) for p in CHECK_PATHS}
    checked_cast_overlay(candidate,actual['xash/shift/cast/manifest.json'],actual['xash/runtime/hive.js'])
    assert verified_art_receipts(candidate,[witness,legal])
    for p,expected in [(witness,'witness'),(legal,'legal')]:
        r=json.loads(p.read_text());assert r['outcome']==expected and r['replayFixtureHashes']==actual
        valid_launch(r['normalLaunch'],'Начать смену VII');valid_launch(r['normalResume'],'Продолжить смену VII')
        assert r['save']['origin']=='mechanic'
    old_source=Path(__file__).parent/'art-pipeline/quest-expansion/shift-quest-expansion-witness-route.proof.json'
    valid_replay(json.loads(replay.read_text()),actual,old_source)
    with tempfile.TemporaryDirectory(dir=out.parent,prefix='shift-replay-release-') as tmp:
        dest=Path(tmp)/'dist';shutil.copytree(candidate,dest)
        report['kind']='private-release-candidate-full-native-route-tested';report['sourceCommit']=source_commit
        report['files']=files(dest,{'shift-lab-manifest.json','hive-build-manifest.json'})
        (dest/'shift-lab-manifest.json').write_text(json.dumps(report,indent=2)+'\n');write_manifest(dest,source_commit)
        result=check(dest);result.update({'fullRouteReceiptsApply':True,'normalReplayApplies':True,'replayFixtureHashes':actual,'baseManifestSha256':BASE_MANIFEST,'changedAssetFiles':sorted(changed),'receipts':[{'file':p.name,'sha256':digest(p)} for p in (witness,legal,replay)],'scope':'Exact standalone package, no publication.'})
        dest.rename(out)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('base','candidate','out','witness','legal','replay'):p.add_argument(n,type=Path)
    p.add_argument('--source-commit',required=True);a=p.parse_args()
    print(json.dumps(pack(a.base,a.candidate,a.out,a.source_commit,a.witness,a.legal,a.replay),indent=2))
