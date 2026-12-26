import argparse,hashlib,json,os,shutil,zipfile,sys
from pathlib import Path
from production_manifest import write_manifest,verify_manifest,TRANSPORT_GROUPS,TRANSPORT_PROFILE,MAX_MEMBER,MAX_PACK,MAX_DECODED
R=Path(__file__).resolve().parent;BASE='ebf161a08083187eb9d767a13034cf13af3409b7';BASE_MANIFEST='4377ccc843656858db07a5626126146f7cb2ca9876d0e4910caa818a0c8baffc'
p=argparse.ArgumentParser();p.add_argument('--base',type=Path,default=R.parent/'hive-r18/hive-shift-v59-r18-authority-axis-checked-dist');p.add_argument('--out',type=Path,default=R/'qa-transport');p.add_argument('--runtime',type=Path,default=R/'work/source/mmo/xash/view/runtime/hive.js');p.add_argument('--source-commit',default=BASE);p.add_argument('--base-manifest',default=BASE_MANIFEST);p.add_argument('--expected-nested',type=int,default=248);p.add_argument('--proof',type=Path,default=R/'stage-transport-rebuilt.proof.json');a=p.parse_args();BASE=a.source_commit;BASE_MANIFEST=a.base_manifest
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();assert H(a.base/'hive-build-manifest.json')==BASE_MANIFEST and not a.out.exists();original=verify_manifest(a.base);assert original['sourceCommit']==BASE
shutil.copytree(a.base,a.out,copy_function=os.link);out=a.out
runtime=out/'xash/runtime/hive.js';runtime.unlink();os.link(a.runtime,runtime)
groups=[];logical={};rows=[];packs=[]
for id,(prefix,path) in TRANSPORT_GROUPS.items():
 parent=a.base/prefix;files=sorted(parent.glob('*.tga'));assert 1<=len(files)<=128
 dest=out/path;dest.parent.mkdir(parents=True,exist_ok=True);members=[];total=0
 def create_zip(target):
  with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False) as z:
   for f in files:
    raw=f.read_bytes();assert 0<len(raw)<=MAX_MEMBER and f.name.isascii()
    info=zipfile.ZipInfo(f.name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.create_system=3;info.external_attr=0o100644<<16
    z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 create_zip(dest)
 # independent full deterministic repeat and exact byte roundtrip.
 rep=dest.with_suffix('.repeat.zip');create_zip(rep);assert H(rep)==H(dest);rep.unlink()
 with zipfile.ZipFile(dest,'r') as z:
  assert z.namelist()==[f.name for f in files]
  for f in files:
   raw=f.read_bytes();b=z.read(f.name);assert b==raw
   rel=f.relative_to(a.base).as_posix();rec=dict(name=f.name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());members.append(rec);logical[rel]=rec;total+=len(raw);old=out/rel;assert H(old)==rec['sha256'];old.unlink()
 assert total<=MAX_DECODED and dest.stat().st_size<=MAX_PACK
 pack=dict(id=id,prefix=prefix,archive=path,bytes=dest.stat().st_size,sha256=H(dest),decodedBytes=total,members=members);groups.append(pack);packs.append(dict(id=id,physical=pack['bytes'],decoded=total,savings=total-pack['bytes'],members=len(members),sha256=pack['sha256']));print(packs[-1],flush=True)
profile=dict(version=1,format='exact-tga-deflate-v1',decodedBytes=sum(g['decodedBytes'] for g in groups),groups=groups)
f=out/TRANSPORT_PROFILE;f.write_text(json.dumps(profile,ensure_ascii=False,indent=2)+'\n')
old=json.loads((out/'shift-lab-manifest.json').read_text());(out/'shift-lab-manifest.json').unlink();(out/'hive-build-manifest.json').unlink();old.update(kind='private-v59-lossless-material-transport-mounted-candidate',baseSourceCommit=BASE,baseManifestSha256=BASE_MANIFEST,materialTransportProfile=TRANSPORT_PROFILE,logicalMaterialCount=len(logical),logicalMaterialBytes=profile['decodedBytes']);old['files']=[dict(path=f.relative_to(out).as_posix(),bytes=f.stat().st_size,sha256=H(f)) for f in sorted(out.rglob('*')) if f.is_file()];(out/'shift-lab-manifest.json').write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n')
write_manifest(out,BASE);d=verify_manifest(out)
ob={f.relative_to(a.base).as_posix():H(f) for f in a.base.rglob('*') if f.is_file()};nb={f.relative_to(out).as_posix():H(f) for f in out.rglob('*') if f.is_file()};assert set(ob)-set(nb)==set(logical);added=set(nb)-set(ob);assert added=={TRANSPORT_PROFILE}|{g['archive'] for g in groups};assert {k for k in nb if k in ob and nb[k]!=ob[k]}=={'xash/runtime/hive.js','shift-lab-manifest.json','hive-build-manifest.json'}
assert all(logical[k]['sha256']==ob[k] for k in logical);assert d['declaredAssetHashesVerified']==original['declaredAssetHashesVerified']==a.expected_nested;assert d['materialTransport']['logicalMaterialsVerified']==len(logical)
total=sum(f.stat().st_size for f in out.rglob('*') if f.is_file());before=sum(f.stat().st_size for f in a.base.rglob('*') if f.is_file());assert total<250*1024*1024
proof=dict(status='exact-lossless-on-demand-world-material-transport-candidate',base=BASE,baseManifest=BASE_MANIFEST,manifest=nb['hive-build-manifest.json'],shiftManifest=nb['shift-lab-manifest.json'],physicalFiles=len(nb),nested=d['declaredAssetHashesVerified'],logicalCount=len(logical),logicalBytes=profile['decodedBytes'],originalExpandedBytes=before,optimizedExpandedBytes=total,savedBytes=before-total,capacityMargin256MiB=256*1024*1024-total,allLogicalDecodedBytesExact=True,allOtherOldAssetBytesExact=True,changedPhysical=['xash/runtime/hive.js','shift-lab-manifest.json','hive-build-manifest.json'],addedPhysical=sorted(added),removedLogical=logical,packs=packs,runtime=nb['xash/runtime/hive.js'],profile=nb[TRANSPORT_PROFILE]);a.proof.write_text(json.dumps(proof,indent=2)+'\n');print({k:v for k,v in proof.items() if k!='removedLogical'})
