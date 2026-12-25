"""Stage exact Hall BSP in an isolated final V26 runtime package.
Verify all production and lab manifest hashes; do not mutate original.
"""
import argparse,json,hashlib,shutil
from pathlib import Path
MAP='xash/shift/hive_shift_vii_art.bsp'
OLD='1be0b183e6375f1867188886ca24e8f7f7e7f7931d58570d3eed78e1fa9de040'
NEW='5be9382abb226fa371c1b93e5c90207543e2f2390f3d5b2e87bb38cf524f579b'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def build(base,bsp,out,proof,source_commit):
    base,bsp,out,proof=map(Path,(base,bsp,out,proof))
    raw=json.loads((base/'hive-build-manifest.json').read_text());lab=json.loads((base/'shift-lab-manifest.json').read_text())
    assert raw['sourceCommit']==source_commit,(raw['sourceCommit'],source_commit)
    assert sha(base/MAP)==OLD and sha(bsp)==NEW
    assert len(raw['files'])==raw['fileCount']
    allfiles={str(f.relative_to(base)) for f in base.rglob('*') if f.is_file()}
    assert allfiles=={v['path'] for v in raw['files']}|{'hive-build-manifest.json'}
    for v in raw['files']:assert (base/v['path']).stat().st_size==v['bytes'] and sha(base/v['path'])==v['sha256']
    rows={v['path']:v for v in lab['files']};assert len(rows)==len(lab['files'])
    assert set(rows)|{'shift-lab-manifest.json','hive-build-manifest.json'}==allfiles
    for v in rows.values():assert (base/v['path']).stat().st_size==v['bytes'] and sha(base/v['path'])==v['sha256']
    shutil.copytree(base,out)
    (out/'hive-build-manifest.json').unlink();shutil.copyfile(bsp,out/MAP)
    replacement={'path':MAP,'bytes':bsp.stat().st_size,'sha256':sha(bsp)}
    rr=[replacement if v['path']==MAP else v for v in lab['files']]
    new={**lab,'kind':'v26-hall-art-candidate-not-release','files':rr}
    (out/'shift-lab-manifest.json').write_text(json.dumps(new,indent=2)+'\n')
    assert {str(f.relative_to(out)) for f in out.rglob('*') if f.is_file()}==set(rows)|{'shift-lab-manifest.json'}
    for v in rr:assert (out/v['path']).stat().st_size==v['bytes'] and sha(out/v['path'])==v['sha256']
    changed=[v['path'] for v in rr if v!=rows[v['path']]];assert changed==[MAP]
    tithe=[k for k in rows if 'tithe' in k.lower()]
    assert len(tithe)>0 and all(sha(out/k)==sha(base/k) for k in tithe)
    d={'status':'exact-staged','baseSourceCommit':source_commit,'baseProductionManifestSp256':sha(base/'hive-build-manifest.json'),'baseLabManifestSha256':sha(base/'shift-lab-manifest.json'),'candidateManifestSha256':sha(out/'shift-lab-manifest.json'),'verifiedProductionFiles':len(raw['files']),'verifiedQAFiles':len(rr),'changedAssetPaths':changed,'titheNamedPathsExact':tithe,'baseMapSha256':OLD,'candidateMapSha256':NEW,'runtimeSha256':sha(out/'xash/runtime/hive.js'),'castManifestSha256':sha(out/'xash/shift/cast/manifest.json'),'allNonMapFilesExact':True}
    proof.write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for x in ('base','bsp','out','proof','source_commit'):p.add_argument(x)
    a=p.parse_args();build(a.base,a.bsp,a.out,a.proof,a.source_commit)
