"""Package an exact quest expansion only after three real normal native routes.
V23 stays intact. The mixed public route must physically climb/descend the
archive, accept existing side encounters and restore both incomplete and
complete saves. Both previously checked core routes must pass again.
"""
import argparse,json,shutil,tempfile
from pathlib import Path
from production_manifest import digest,verify_manifest,write_manifest
from check_hive_release_package import check
from package_checked_shift import files,verified_art_receipts,checked_cast_overlay
from package_checked_shift_ux import valid_launch
BASE_MANIFEST='b44f1124fe1e5c74a95a9c42257d06e179b3abf085191644b6bd4fc78f56a3bf'
BASE_SOURCE='f883b67b94a8250f2d8b25853abca955feb5cd8a'
QUEST_PATHS=('xash/runtime/hive.js','xash/campaign.css')
CHECK_PATHS=QUEST_PATHS+('xash/index.html','index.html','xash/shift/hive_shift_vii_art.bsp','xash/shift/cast/manifest.json')
MIXED_ACTIONS=['accept','read-rule','registry-deduction','inspect-seal','archive-copy','listen','ivo-home','witness','ration','exit']
def pack(base,candidate,out,source_commit,witness,legal,mixed):
    base,candidate,out=map(lambda p:Path(p).resolve(),(base,candidate,out))
    assert not out.exists() and base not in out.parents and candidate not in out.parents
    assert digest(base/'hive-build-manifest.json')==BASE_MANIFEST
    baseline=verify_manifest(base);assert baseline['sourceCommit']==BASE_SOURCE
    report=json.loads((candidate/'shift-lab-manifest.json').read_text())
    assert report['kind']=='production-quest-expansion-candidate-not-release'
    a=files(base,{'shift-lab-manifest.json','hive-build-manifest.json'});b=files(candidate,{'shift-lab-manifest.json','hive-build-manifest.json'})
    assert b==report['files'] and [r['path'] for r in a]==[r['path'] for r in b]
    changed={x['path'] for x,y in zip(a,b) if x!=y};assert changed==set(QUEST_PATHS),changed
    actual={p:digest(candidate/p) for p in CHECK_PATHS}
    checked_cast_overlay(candidate,actual['xash/shift/cast/manifest.json'],actual['xash/runtime/hive.js'])
    assert verified_art_receipts(candidate,[witness,legal])
    for p,expected in [(witness,'witness'),(legal,'legal')]:
        r=json.loads(p.read_text());assert r['outcome']==expected and r['questFixtureHashes']==actual
        valid_launch(r['normalLaunch'],'Начать смену VII');valid_launch(r['normalResume'],'Продолжить смену VII')
    r=json.loads(mixed.read_text())
    assert r['status']=='pass' and r['outcome']=='witness' and r['questFixtureHashes']==actual
    assert r['route']=='public-mixed-with-optional-stories-and-mid-resume'
    assert [a['action'] for a in r['save']['history']]==MIXED_ACTIONS
    valid_launch(r['normalLaunch'],'Начать смену VII')
    valid_launch(r['midResume'],'Продолжить смену VII')
    valid_launch(r['normalResume'],'Продолжить смену VII')
    assert [p['action'] for p in r['optionalProofs']]==['registry-deduction','ivo-home']
    for p in r['optionalProofs']:assert p['afterEvents']==p['beforeEvents']+1 and p['unchangedFacts'] and p['unchangedProgress'] and p['unchangedDecision']
    assert [j['id'] for j in r['journalChecks']]==['public-gallery','archive-deck','resume-confirmed-archive']
    for i,j in enumerate(r['journalChecks']):
        assert j['historyUnchanged'] and 'Сверьте номер' in j['hint']
        assert 'Публичная галерея' in j['labels'] and 'Вход' in j['labels']
        assert ('Архив +3 м' in j['labels'])==(i>0)
        assert not set(j['labels']) & {'Служебная галерея','Окно пайка'}
        assert j['fit']['viewBox'][2]<30 and j['fit']['viewBox'][3]<42
        assert all(t['pixelHeight']>=9 for t in j['fit']['text'])
    poses=r['archivePoses'];assert poses['upper'][2]>135 and poses['lower'][2]<55
    for name in ('ascent','descent'):
        assert any(65<p[2]<125 for p in poses[name])
        assert any(abs(p[0]+540)<35 and -288<p[1]<-72 for p in poses[name])
    assert r['npcJourneySamples']>=8 and r['nativeNpcJourneySha256']
    assert len(r['castWitness'])==3 and len(r['castWitness'][0]['loaded'])==7
    assert all(c['loaded']==r['castWitness'][0]['loaded'] for c in r['castWitness'])
    assert not r['errors'] and not r['external'] and r['sockets']==0
    assert r['restored']=={'rationMode':'witness_paid','sceneState':None,'gate':'true'}
    assert all(sum((u-v)**2 for u,v in zip(s['before'][:3],s['after'][:3]))<4 for s in r['scenes'])
    with tempfile.TemporaryDirectory(dir=out.parent,prefix='shift-quest-release-') as tmp:
        dest=Path(tmp)/'dist';shutil.copytree(candidate,dest)
        report['kind']='private-release-candidate-full-native-route-tested';report['sourceCommit']=source_commit
        report['files']=files(dest,{'shift-lab-manifest.json','hive-build-manifest.json'})
        (dest/'shift-lab-manifest.json').write_text(json.dumps(report,indent=2)+'\n');write_manifest(dest,source_commit)
        result=check(dest)
        result.update({'fullRouteReceiptsApply':True,'mixedPublicRouteApplies':True,'questFixtureHashes':actual,'baseManifestSha256':BASE_MANIFEST,'changedAssetFiles':sorted(changed),'receipts':[{'file':p.name,'sha256':digest(p)} for p in (witness,legal,mixed)],'scope':'Exact standalone package, no publication.'})
        dest.rename(out)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('base','candidate','out','witness','legal','mixed'):p.add_argument(name,type=Path)
    p.add_argument('--source-commit',required=True);a=p.parse_args()
    print(json.dumps(pack(a.base,a.candidate,a.out,a.source_commit,a.witness,a.legal,a.mixed),indent=2))
