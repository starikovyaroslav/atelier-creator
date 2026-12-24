"""Package only the exact, separately checked production Shift UX revision.
Never mutate V22. Both native story routes and normal/debug UI smoke are
mandatory and bound to the exact runtime, CSS, HTML, map, cast and home CTA.
"""
import argparse
import json
import shutil
import tempfile
from pathlib import Path
from production_manifest import digest,verify_manifest,write_manifest
from check_hive_release_package import check
from package_checked_shift import files,verified_art_receipts,checked_cast_overlay

BASE_MANIFEST='b5cb11df37e15d792fc2f9be24cdea668df103d05101f22ffda762b17e36e3f6'
BASE_SOURCE='4cc92554a237cd471ff994ec57a3d2fbc559b702'
UX_PATHS=('xash/runtime/hive.js','xash/campaign.css','xash/index.html')
CHECK_PATHS=UX_PATHS+('index.html','xash/shift/hive_shift_vii_art.bsp','xash/shift/cast/manifest.json')

def valid_launch(r,cta):
    assert r['title']=='УЛЕЙ · Смена VII' and r['header']=='СЕКТОР VII · РАСПРЕДЕЛЕНИЕ'
    assert r['cta']==cta and r['focus']=='demo' and r['logHidden'] is True
    assert 'V · камера' in r.get('legend',r.get('panelKeys',''))

def pack(base,candidate,out,source_commit,witness,legal,smoke):
    base,candidate,out=map(lambda p:Path(p).resolve(),(base,candidate,out))
    assert not out.exists() and base not in out.parents and candidate not in out.parents
    assert digest(base/'hive-build-manifest.json')==BASE_MANIFEST
    baseline=verify_manifest(base);assert baseline['sourceCommit']==BASE_SOURCE
    report=json.loads((candidate/'shift-lab-manifest.json').read_text())
    assert report['kind']=='production-ux-candidate-not-release'
    a=files(base,{'shift-lab-manifest.json','hive-build-manifest.json'});b=files(candidate,{'shift-lab-manifest.json','hive-build-manifest.json'})
    assert b==report['files'] and [r['path'] for r in a]==[r['path'] for r in b]
    changed={x['path'] for x,y in zip(a,b) if x!=y};assert changed==set(UX_PATHS),changed
    actual={p:digest(candidate/p) for p in CHECK_PATHS}
    checked_cast_overlay(candidate,actual['xash/shift/cast/manifest.json'],actual['xash/runtime/hive.js'])
    assert verified_art_receipts(candidate,[witness,legal])
    for p,expected in [(witness,'witness'),(legal,'legal')]:
        r=json.loads(p.read_text());assert r['outcome']==expected and r['uxFixtureHashes']==actual
        valid_launch(r['normalLaunch'],'Начать смену VII');valid_launch(r['normalResume'],'Продолжить смену VII')
    u=json.loads(smoke.read_text());assert u['status']=='pass' and u['uxFixtureHashes']==actual
    assert u['errors']==[] and u['external']==[] and u['sockets']==0
    s=u['results'];valid_launch(s['normalLaunch'],'Начать смену VII');assert s['normalLaunch']['panelKeys']==s['normalLaunch']['keys']
    assert s['normalNative']['mode']=='first' and s['normalNative']['camera']
    assert s['normalDiagnosticQuery']['logHidden'] and not s['normalDiagnosticQuery']['perf']
    assert s['failedLaunch']['focus']=='demo' and s['failedLaunch']['cta']=='Начать смену VII'
    assert s['debugNative']['logVisible'] and s['debugNative']['perf'] and 'ART PASS' in s['debugLaunch']['title']
    with tempfile.TemporaryDirectory(dir=out.parent,prefix='shift-ux-release-') as tmp:
        dest=Path(tmp)/'dist';shutil.copytree(candidate,dest)
        report['kind']='private-release-candidate-full-native-route-tested';report['sourceCommit']=source_commit
        report['files']=files(dest,{'shift-lab-manifest.json','hive-build-manifest.json'})
        (dest/'shift-lab-manifest.json').write_text(json.dumps(report,indent=2)+'\n');write_manifest(dest,source_commit)
        result=check(dest);result.update({'fullRouteReceiptsApply':True,'uxSmokeApplies':True,'uxFixtureHashes':actual,'baseManifestSha256':BASE_MANIFEST,'changedAssetFiles':sorted(changed),'receipts':[{'file':p.name,'sha256':digest(p)} for p in (witness,legal,smoke)],'scope':'Exact standalone package, no publication.'});dest.rename(out)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('base','candidate','out','witness','legal','smoke'):p.add_argument(name,type=Path)
    p.add_argument('--source-commit',required=True);a=p.parse_args()
    print(json.dumps(pack(a.base,a.candidate,a.out,a.source_commit,a.witness,a.legal,a.smoke),indent=2))
