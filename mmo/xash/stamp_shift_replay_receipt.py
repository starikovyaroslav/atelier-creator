"""Bind a complete actual replay/core QA result to the exact candidate bytes."""
import argparse,json
from pathlib import Path
from production_manifest import digest
from package_checked_shift_replay import CHECK_PATHS
from package_checked_shift import MAP,CSS,CAST,BUNDLE,files
def stamp(candidate,proof,harness,out,route):
    candidate,proof,harness,out=map(lambda p:Path(p).resolve(),(candidate,proof,harness,out))
    raw=proof/'report.json';r=json.loads(raw.read_text());assert r['status']=='pass'
    m=json.loads((candidate/'shift-lab-manifest.json').read_text())
    assert m['kind']=='production-replay-candidate-not-release'
    assert files(candidate,{'shift-lab-manifest.json','hive-build-manifest.json'})==m['files']
    actual={p:digest(candidate/p) for p in CHECK_PATHS}
    r['nativeFixtureHashes']={p:actual[p] for p in (MAP,CSS,CAST,BUNDLE)}
    r['replayFixtureHashes']=actual;r['rawNativeReportSha256']=digest(raw)
    r['nativeFixtureInventorySha256']=digest(candidate/'shift-lab-manifest.json')
    r['nativeRouteHarnessSha256']=digest(harness)
    r['nativeScreenshots']=[{'file':p.name,'sha256':digest(p)} for p in sorted(proof.glob('*.png'))]
    if route=='replay':
        old=Path(__file__).parent/'art-pipeline/quest-expansion/shift-quest-expansion-witness-route.proof.json'
        r['historicalFixtureSha256']=digest(old)
        assert r['replay']['restored']['save']==json.loads(old.read_text())['save']
        checkpoint=proof/'replay-before-native-restore.json';v=json.loads(checkpoint.read_text())
        assert v['status']=='ui-restore-completed-native-pending'
        assert v['replay']['archiveAfter']==r['replay']['archiveAfter']
        r['uiRestoreCheckpointSha256']=digest(checkpoint)
    else:assert r['outcome']==route and len(r['save']['history'])==7 and r['save']['origin']=='mechanic'
    assert not r['errors'] and not r['external'] and r['sockets']==0
    out.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
    return {'receipt':str(out),'sha256':digest(out),'raw':r['rawNativeReportSha256'],'screenshots':len(r['nativeScreenshots'])}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('candidate','proof','harness','out'):p.add_argument(n,type=Path)
    p.add_argument('--route',choices=('replay','witness','legal'),required=True)
    a=p.parse_args();print(json.dumps(stamp(a.candidate,a.proof,a.harness,a.out,a.route),indent=2))
