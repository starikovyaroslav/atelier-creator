"""Bind a complete native Shift QA result to the exact candidate bytes and raw artifacts."""
import argparse,json
from pathlib import Path
from production_manifest import digest
from package_checked_shift_quest import CHECK_PATHS
from package_checked_shift import MAP,CSS,CAST,BUNDLE,files

def stamp(candidate,proof,harness,out,route):
    candidate,proof,harness,out=map(lambda p:Path(p).resolve(),(candidate,proof,harness,out))
    raw=proof/'report.json';r=json.loads(raw.read_text())
    assert r['status']=='pass' and r['outcome'] in ('witness','legal')
    m=json.loads((candidate/'shift-lab-manifest.json').read_text())
    assert m['kind']=='production-quest-expansion-candidate-not-release'
    assert files(candidate,{'shift-lab-manifest.json','hive-build-manifest.json'})==m['files']
    actual={p:digest(candidate/p) for p in CHECK_PATHS}
    r['nativeFixtureHashes']={p:actual[p] for p in (MAP,CSS,CAST,BUNDLE)}
    r['questFixtureHashes']=actual
    r['rawNativeReportSha256']=digest(raw)
    r['nativeFixtureInventorySha256']=digest(candidate/'shift-lab-manifest.json')
    r['nativeRouteHarnessSha256']=digest(harness)
    r['nativeScreenshots']=[{'file':p.name,'sha256':digest(p)} for p in sorted(proof.glob('*.png'))]
    if route=='mixed':
        assert r['route']=='public-mixed-with-optional-stories-and-mid-resume'
        before=proof/'mixed-before-resume.json';checkpoint=json.loads(before.read_text())
        assert len(checkpoint['save']['history'])==5
        assert checkpoint['save']['history']==r['save']['history'][:5]
        assert checkpoint['archivePoses']==r['archivePoses']
        assert checkpoint['journalChecks']==r['journalChecks'][:2]
        r['midSaveCheckpointSha256']=digest(before)
        journey=proof/'mixed-native-npc-journey.json';j=json.loads(journey.read_text())
        assert j['status']=='observed' and len(j['frames'])==r['npcJourneySamples']
        assert any(p['id']=='worker' and p['z']<-10 for f in j['frames'] for p in f['actors'])
        r['nativeNpcJourneySha256']=digest(journey);r['nativeNpcMaxObservedStepM']=j['maxObservedStepM']
    else:
        assert r['outcome']==route and len(r['save']['history'])==7
    assert not r['errors'] and not r['external'] and r['sockets']==0
    out.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
    return {'receipt':str(out),'sha256':digest(out),'raw':r['rawNativeReportSha256'],'screenshots':len(r['nativeScreenshots'])}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('candidate','proof','harness','out'):p.add_argument(n,type=Path)
    p.add_argument('--route',choices=('mixed','witness','legal'),required=True)
    a=p.parse_args();print(json.dumps(stamp(a.candidate,a.proof,a.harness,a.out,a.route),indent=2))
