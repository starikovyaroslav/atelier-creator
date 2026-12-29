#!/usr/bin/env python3
"""R59 exact isolated candidate overlay; no release sealing, repo writes or publication."""
if not __debug__:raise RuntimeError('Assertions must remain enabled')
import argparse,hashlib,importlib.util,json,os,shutil,stat
from pathlib import Path
from tithe_r59_package import apply_tithe_r59_to_output,PREFIX,CORRECTED,normal_directory,disjoint,need,H,G,fmt,read_exact_directory,derive
HERE=Path(__file__).absolute().parent
BASE_COMMIT='72ffa925b2b00728f02e34639063c879ccc18334'
BASE_MANIFEST='2606bc22607999f9239f0e19ee28f62407fe01d78b3b83e02c9d81040e6706a1'
CANDIDATE_MANIFEST='2907a4a23efec4d44d3c936525df62b3374ba784bc00df5535b16e033183cce9'
CANDIDATE_SHIFT='cfcb842f562681ddd5b561b91d37a2e32c86dd0c0e0ab5efadfe9df2765ba5c1'
WRITER_BLOB='f43b0019889e5de3ccf21cd5709fb0247e6266ca'
BM='hive-build-manifest.json';SM='shift-lab-manifest.json'
CHANGED={str(PREFIX/f)for f in CORRECTED}|{BM,SM}
def inventory(root):
    root=normal_directory(root);records={}
    for p in root.rglob('*'):
        s=p.lstat()
        if stat.S_ISDIR(s.st_mode):continue
        need(stat.S_ISREG(s.st_mode),'unsafe stage path '+str(p))
        name=p.relative_to(root).as_posix()
        b=p.read_bytes();need(len(b)==s.st_size,'stage length changed')
        records[name]=(len(b),H(b))
    return records
def verify_shift(root,records):
    raw=(root/SM).read_bytes();j=json.loads(raw);need(fmt(j)==raw,'shift inventory canonical bytes')
    rows=j['files'];d={x['path']:(x['bytes'],x['sha256'])for x in rows}
    need(len(d)==len(rows)and d=={k:v for k,v in records.items()if k not in {BM,SM}},'shift inventory exact')
    return j
def load_writer(path):
    p=Path(path).absolute();normal_directory(p.parent);need(stat.S_ISREG(p.lstat().st_mode),'unsafe manifest writer')
    need(G(p.read_bytes())==WRITER_BLOB,'authoritative transport manifest writer Git blob mismatch')
    sp=importlib.util.spec_from_file_location('_hive_r59_transport_manifest',p)
    m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def stage(base,out,donors,writer_path):
    base=normal_directory(base);donors=normal_directory(donors);out=Path(out).absolute()
    need(not os.path.lexists(out),'output already exists');normal_directory(out.parent);disjoint(base,out);disjoint(donors,out);disjoint(base,donors)
    # No output inside the actual repo source tree or the pinned original donor paths.
    disjoint(HERE.parent.parent,out)
    writer=load_writer(writer_path)
    a=inventory(base);need((len(a),sum(x[0]for x in a.values()),a[BM][1])==(485,248761153,BASE_MANIFEST),'exact V86 baseline')
    v=writer.verify_manifest(base);need(v['sourceCommit']==BASE_COMMIT,'exact baseline source commit')
    need(fmt(v)==(base/BM).read_bytes(),'baseline writer byte identity')
    j=verify_shift(base,a);need(v['declaredAssetHashesVerified']==311 and v['materialTransport']['logicalMaterialsVerified']==173,'baseline nested/material integrity')
    original,_=read_exact_directory(donors);derive(original)
    shutil.copytree(base,out,copy_function=shutil.copy2,symlinks=False)
    need(inventory(out)==a,'isolated original copy exact')
    result=apply_tithe_r59_to_output(out,donors);need(result['status']=='corrected','exact all-old isolated staged payload required')
    # Eight physical payloads updated BEFORE either inventory refresh.
    mid=inventory(out);need(set(mid)==set(a)and {k for k in a if a[k]!=mid[k]}==CHANGED-{BM,SM},'only expected new payloads')
    for row in j['files']:
        k=row['path']
        if k in CHANGED-{BM,SM}:row.update(bytes=mid[k][0],sha256=mid[k][1])
    (out/SM).write_bytes(fmt(j));need(H((out/SM).read_bytes())==CANDIDATE_SHIFT,'exact tested shift inventory')
    final=writer.write_manifest(out,BASE_COMMIT);need(writer.verify_manifest(out)==final,'authoritative transport inventory verification')
    b=inventory(out);need((len(b),sum(x[0]for x in b.values()),b[BM][1])==(485,248761153,CANDIDATE_MANIFEST),'exact actual candidate manifest and bytes')
    need(set(a)==set(b)and {k for k in a if a[k]!=b[k]}==CHANGED and all(a[k][0]==b[k][0]for k in a),'ten exact path changes, lengths invariant')
    verify_shift(out,b);need(final['fileCount']==484 and final['totalBytes']==248675000 and final['declaredAssetHashesVerified']==311 and final['materialTransport']==v['materialTransport'],'nested/transport counts exact')
    need(inventory(base)==a and writer.verify_manifest(base)==v,'original baseline unchanged')
    return {'status':'exact-R59-tested-candidate-not-publication','baseCommit':BASE_COMMIT,'physicalFiles':len(b),'physicalBytes':sum(x[0]for x in b.values()),'buildManifest':b[BM][1],'shiftManifest':b[SM][1],'nativeManifest':result['manifestSHA'],'nestedHashes':final['declaredAssetHashesVerified'],'logicalMaterials':final['materialTransport']['logicalMaterialsVerified'],'onlyChanges':{k:{'A':a[k],'B':b[k]}for k in sorted(CHANGED)},'originalImmutable':True,'sourceWriterGitBlob':WRITER_BLOB}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--base',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    p.add_argument('--donors',type=Path,default=HERE/'art-pipeline/tithe-r7'/PREFIX)
    p.add_argument('--manifest-writer',type=Path,default=HERE/'art-pipeline/material-transport/production_manifest.py')
    a=p.parse_args();print(json.dumps(stage(a.base,a.out,a.donors,a.manifest_writer),indent=2))
