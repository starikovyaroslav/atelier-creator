"""Split only Shift's exact material ZIP into bounded deterministic shards.
The reusable `write_shift_shards` accepts original logical bytes directly.
"""
import argparse,hashlib,json,os,shutil,zipfile,zlib
from pathlib import Path
from production_manifest import write_manifest,verify_manifest,TRANSPORT_PROFILE,MAX_SHARD,MAX_MEMBER,MAX_DECODED
H=lambda b:hashlib.sha256(b).hexdigest();F=lambda f:H(f.read_bytes())
PREFIX='xash/shift/materials/';OLD='xash/transport/shift-materials.zip'
def compressed_zip_member_size(name,raw):
    c=zlib.compressobj(6,zlib.DEFLATED,-15);compressed=c.compress(raw)+c.flush();return len(compressed)+76+2*len(name.encode('ascii'))
def write_shift_shards(rows,out):
    # sorted archive order is deterministic; exact local+central overhead, no ZIP64/comments/extras.
    rows=sorted(rows,key=lambda x:x[0]);assert 2<=len(rows)<=128 and len({name for name,_ in rows})==len(rows) and sum(len(b) for _,b in rows)<=MAX_DECODED
    shards=[];batch=[];size=22
    for name,raw in rows:
        assert name.isascii() and 0<len(raw)<=MAX_MEMBER
        n=compressed_zip_member_size(name,raw);assert 22+n<=MAX_SHARD
        if batch and size+n>MAX_SHARD:shards.append(batch);batch=[];size=22
        batch.append((name,raw));size+=n
    if batch:shards.append(batch)
    if len(shards)==1:
        a=shards.pop();shards=[a[:len(a)//2],a[len(a)//2:]]
    assert 2<=len(shards)<=8
    result=[]
    for i,entries in enumerate(shards,1):
        id=f'shift-{i:02d}';path=f'xash/transport/shift-materials-{i:02d}.zip';dest=out/path;dest.parent.mkdir(parents=True,exist_ok=True)
        def build(target):
            with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False) as z:
                for name,raw in entries:
                    info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.create_system=3;info.external_attr=0o100644<<16
                    z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
        build(dest);re=dest.with_suffix('.repeat.zip');build(re);assert F(dest)==F(re);re.unlink();assert dest.stat().st_size<=MAX_SHARD
        with zipfile.ZipFile(dest) as z:
            assert z.namelist()==[name for name,_ in entries]
            assert all(z.read(name)==raw for name,raw in entries)
        result.append(dict(id=id,prefix=PREFIX,archive=path,bytes=dest.stat().st_size,sha256=F(dest),decodedBytes=sum(len(raw) for _,raw in entries),members=[dict(name=name,bytes=len(raw),sha256=H(raw)) for name,raw in entries]))
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--base-manifest',required=True);p.add_argument('--source-commit',required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--runtime',type=Path,required=True);p.add_argument('--proof',type=Path,required=True);a=p.parse_args();assert F(a.base/'hive-build-manifest.json')==a.base_manifest and not a.out.exists();v=verify_manifest(a.base);assert v['sourceCommit']==a.source_commit
    old=json.loads((a.base/TRANSPORT_PROFILE).read_text());assert old['version']==1 and old['format']=='exact-tga-deflate-v1';g=next(g for g in old['groups'] if g['id']=='shift');assert g['archive']==OLD
    with zipfile.ZipFile(a.base/OLD) as z:rows=[(m['name'],z.read(m['name'])) for m in g['members']]
    assert all(H(raw)==m['sha256'] and len(raw)==m['bytes'] for (name,raw),m in zip(rows,g['members']))
    shutil.copytree(a.base,a.out,copy_function=os.link);out=a.out;(out/OLD).unlink();(out/TRANSPORT_PROFILE).unlink();(out/'xash/runtime/hive.js').unlink();os.link(a.runtime,out/'xash/runtime/hive.js');new=write_shift_shards(rows,out)
    assert sorted([m for p in new for m in p['members']],key=lambda m:m['name'])==sorted(g['members'],key=lambda m:m['name'])
    profile=dict(version=2,format='exact-tga-deflate-v2',decodedBytes=old['decodedBytes'],groups=[*new,*[x for x in old['groups'] if x['id']!='shift']]);(out/TRANSPORT_PROFILE).write_text(json.dumps(profile,ensure_ascii=False,indent=2)+'\n')
    m=json.loads((out/'shift-lab-manifest.json').read_text());(out/'shift-lab-manifest.json').unlink();(out/'hive-build-manifest.json').unlink();m.update(kind='checked-v59-shift-material-shard-candidate',baseSourceCommit=a.source_commit,baseManifestSha256=a.base_manifest);m['files']=[dict(path=f.relative_to(out).as_posix(),bytes=f.stat().st_size,sha256=F(f)) for f in sorted(out.rglob('*')) if f.is_file()];(out/'shift-lab-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');write_manifest(out,a.source_commit);verify=verify_manifest(out)
    before={f.relative_to(a.base).as_posix():F(f) for f in a.base.rglob('*') if f.is_file()};after={f.relative_to(out).as_posix():F(f) for f in out.rglob('*') if f.is_file()};assert set(before)-set(after)=={OLD};assert set(after)-set(before)=={x['archive'] for x in new};assert {k for k in before.keys()&after.keys() if before[k]!=after[k]}=={'hive-build-manifest.json','shift-lab-manifest.json','xash/runtime/hive.js',TRANSPORT_PROFILE};assert verify['materialTransport']['logicalMaterialsVerified']==v['materialTransport']['logicalMaterialsVerified'] and verify['declaredAssetHashesVerified']==v['declaredAssetHashesVerified'];maxfile=max((f.stat().st_size,f.relative_to(out).as_posix()) for f in out.rglob('*') if f.is_file());expanded=sum(f.stat().st_size for f in out.rglob('*') if f.is_file());assert maxfile[0]<=25*1024*1024 and expanded<256*1024*1024
    proof=dict(status='exact-lossless-shift-archive-shards-candidate',base=a.source_commit,baseManifest=a.base_manifest,manifest=after['hive-build-manifest.json'],shiftManifest=after['shift-lab-manifest.json'],runtime=after['xash/runtime/hive.js'],profile=after[TRANSPORT_PROFILE],physicalFiles=len(after),nested=verify['declaredAssetHashesVerified'],logical=verify['materialTransport']['logicalMaterialsVerified'],logicalBytes=verify['materialTransport']['logicalMaterialBytes'],allShiftLogicalBytesExact=True,otherFourArchivesByteExact=True,expandedBytes=expanded,maxFileBytes=maxfile[0],maxFilePath=maxfile[1],shards=[{k:v for k,v in g.items() if k!='members'}|{'count':len(g['members'])} for g in new]);a.proof.write_text(json.dumps(proof,indent=2)+'\n');print(proof)
if __name__=='__main__':main()
