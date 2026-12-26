"""R19 exact V6 on explicitly accepted shard CAS, offline only; reuse accepted writer."""
import os,sys,json,hashlib,shutil,subprocess,zipfile
from pathlib import Path
r=Path(__file__).resolve().parents[1];root=r.parent;sh=root/'hive-transport-shards';sys.path.insert(0,str(sh))
from production_manifest import verify_manifest,write_manifest,TRANSPORT_PROFILE,MAX_SHARD
from prepare_shift_shards import write_shift_shards
parent=sh/'hive-v59-packed-shards-checked-dist';old=r/'qa-r19-v6-v59';Q=r/'qa-r19-v6-shards';S=r/'work-r19-v6-shards'/'source';B=r/'transport-integration'/'accepted-v2'/'source';A=r/'transport-integration'/'accepted-shards'/'source'
commit='fd4895c87ad378e53a2cac8f57ad6d852be3ffd5';manifest='c66554f8a09ac5c8906bd77a3776362a655d6e38a60a64259c276ceb70f0cc4d';runtime='594426226dea25a332e995152c9337d8bb0b48d16934086ff94745701433968b';profile='e0fc77d259fb1064541f27b4ae0282e7431a5ae41f089b5ba1910ea11edec842';F=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();H=lambda b:hashlib.sha256(b).hexdigest()
assert not any(x.exists() for x in (A,S,Q)); v=verify_manifest(parent);assert v['sourceCommit']==commit and v['declaredAssetHashesVerified']==248 and v['materialTransport']['logicalMaterialsVerified']==153
for f,h in [('hive-build-manifest.json',manifest),('xash/runtime/hive.js',runtime),(TRANSPORT_PROFILE,profile),('xash/shift/hive_shift_vii_art.bsp','93d65efab7282e2e7aa9ce1276efe03331b8b7366986349e55623da2a3a96ea3')]:assert F(parent/f)==h
assert F(old/'hive-build-manifest.json')=='cf1ff287d67afd559a6e73dc94ae4e421ccd14cb23fa9cbd7bdc769f9f357da4';assert F(old/'xash/shift/hive_shift_vii_art.bsp')=='1083bbbe12f80fd43a246a45ff81745a250ed0cae36a7ed53b1ba2e7b46d07d4'
# Rebuild exact CAS source from V2 source verified against remote, applying 10 exact CAS blobs.
proof=json.load(open(sh/'git-source-cas.proof.json'));assert proof['sha']==commit and proof['remoteBlobBytesExact'] and len(proof['blobs'])==10
A.parent.mkdir();shutil.copytree(B,A,copy_function=os.link,symlinks=True)
for b in proof['blobs']:
 s=sh/'source-commit'/b['path'];d=A/b['path'];assert F(s)==b['sha256'];d.parent.mkdir(parents=True,exist_ok=True)
 if d.exists():d.unlink()
 shutil.copyfile(s,d)
def bundle(src):
 p=src/'mmo/xash/view/runtime/hive.js';p.unlink(missing_ok=True);subprocess.run(['node','--input-type=module','-e',"import {build} from 'esbuild';await build({entryPoints:[process.argv[1]],bundle:true,format:'esm',platform:'browser',outfile:process.argv[2],logLevel:'error'});",'mmo/xash/view/loader.mjs','mmo/xash/view/runtime/hive.js'],cwd=src,check=True);return p
p=bundle(A);x=p.read_text().splitlines(keepends=True);y=(parent/'xash/runtime/hive.js').read_text().splitlines(keepends=True);assert len(x)==len(y);diff=[]
for i,(a,b) in enumerate(zip(x,y)):
 if a==b:continue
 assert a.startswith('// ') and b.startswith('// ') and (a[3:].split('/mmo/')[-1]==b[3:].split('/mmo/')[-1] or a.split('/src/')[-1]==b.split('/src/')[-1] or a.split('hive-resume/')[-1]==b.split('hive-resume/')[-1] or b.endswith('/'+a[3:])),(i,a,b)
 diff.append(i+1);x[i]=b
assert ''.join(x).encode()==(parent/'xash/runtime/hive.js').read_bytes();p.write_text(''.join(x));assert F(p)==runtime
(A.parent/'rebuild.proof.json').write_text(json.dumps(dict(runtime=runtime,sourceCommit=commit,commentPathsOnly=diff),indent=2)+'\n')
S.parent.mkdir();shutil.copytree(A,S,copy_function=os.link,symlinks=True);V=S/'mmo/xash/view';(V/'loader.mjs').unlink();subprocess.run(['python',str(r/'source/generate_runtime.py'),'--base',str(A/'mmo/xash/view/loader.mjs'),'--out',str(V/'loader.mjs')],check=True);shutil.copyfile(r/'runtime/shift-r19-records-kit.mjs',V/'shift-r19-records-kit.mjs');rp=bundle(S);assert F(V/'material-transport.mjs')==F(A/'mmo/xash/view/material-transport.mjs')
subprocess.run(['node',str(r/'source/test_loader.mjs')],check=True)
# Preserving four other packs byte-exact, use accepted writer directly on original native bytes.
op=json.load(open(parent/TRANSPORT_PROFILE));assert op['version']==2;osh=[g for g in op['groups'] if g['id'].startswith('shift-')];oth=[g for g in op['groups'] if not g['id'].startswith('shift-')];assert len(osh)==2 and len(oth)==4
prior={m['name']:m for g in osh for m in g['members']};assert len(prior)==72;rows=[]
for g in osh:
 with zipfile.ZipFile(parent/g['archive']) as z:
  for m in g['members']:
   raw=z.read(m['name']);assert H(raw)==m['sha256'] and len(raw)==m['bytes'] and raw==(old/g['prefix']/m['name']).read_bytes();rows.append((m['name'],raw))
new={f.name:f for f in (old/'xash/shift/materials').glob('R19_*.tga')};assert len(new)==20 and not set(new)&set(prior);rows.extend((n,f.read_bytes()) for n,f in new.items());assert len(rows)==92
shutil.copytree(parent,Q,copy_function=os.link)
for g in osh:(Q/g['archive']).unlink()
for k in [TRANSPORT_PROFILE,'xash/runtime/hive.js','xash/shift/hive_shift_vii_art.bsp','hive-build-manifest.json','shift-lab-manifest.json']:(Q/k).unlink()
os.link(rp,Q/'xash/runtime/hive.js');os.link(old/'xash/shift/hive_shift_vii_art.bsp',Q/'xash/shift/hive_shift_vii_art.bsp');shutil.copytree(old/'xash/shift/records-kit',Q/'xash/shift/records-kit',copy_function=os.link)
ns=write_shift_shards(rows,Q);assert all(g['bytes']<=MAX_SHARD for g in ns);nmap={m['name']:m for g in ns for m in g['members']};assert len(nmap)==92 and all(nmap[n]==m for n,m in prior.items()) and all(nmap[n]['sha256']==F(f) for n,f in new.items());ng=[*ns,*oth];np=dict(version=2,format='exact-tga-deflate-v2',decodedBytes=sum(g['decodedBytes'] for g in ng),groups=ng);(Q/TRANSPORT_PROFILE).write_text(json.dumps(np,ensure_ascii=False,indent=2)+'\n')
oldpaths={f.relative_to(parent).as_posix():F(f) for f in parent.rglob('*') if f.is_file()};newpaths={f.relative_to(Q).as_posix():F(f) for f in Q.rglob('*') if f.is_file()};assert all(F(Q/g['archive'])==F(parent/g['archive'])==g['sha256'] for g in oth)
adds=set(newpaths)-set(oldpaths);rem=set(oldpaths)-set(newpaths);diff={k for k in newpaths.keys()&oldpaths.keys() if newpaths[k]!=oldpaths[k]};shpaths={x['archive'] for x in osh+ns};kitpaths={'xash/shift/records-kit/'+f.name for f in (old/'xash/shift/records-kit').iterdir()};allowed={'xash/runtime/hive.js','xash/shift/hive_shift_vii_art.bsp',TRANSPORT_PROFILE};assert adds-kitpaths<=shpaths and kitpaths<=adds and rem=={'hive-build-manifest.json','shift-lab-manifest.json'}|({g['archive'] for g in osh}-{g['archive'] for g in ns}) and diff-allowed<=shpaths
m=json.load(open(parent/'shift-lab-manifest.json'));m.update(kind='private-r19-v6-on-accepted-v59-shards-candidate',baseSourceCommit=commit,baseManifestSha256=manifest,changedFiles=sorted(adds|diff),removedFiles=sorted(rem-{'hive-build-manifest.json','shift-lab-manifest.json'}),logicalMaterialCount=173,materialTransportProfile=TRANSPORT_PROFILE);m['files']=[dict(path=f.relative_to(Q).as_posix(),bytes=f.stat().st_size,sha256=F(f)) for f in sorted(Q.rglob('*')) if f.is_file()];(Q/'shift-lab-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');write_manifest(Q,commit);verify=verify_manifest(Q);assert verify['declaredAssetHashesVerified']==251 and verify['materialTransport']['logicalMaterialsVerified']==173;assert all(F(parent/k)==h for k,h in oldpaths.items())
nb={f.relative_to(Q).as_posix():F(f) for f in Q.rglob('*') if f.is_file()};total=sum((Q/k).stat().st_size for k in nb);maxf=max(((Q/k).stat().st_size,k) for k in nb);assert total<256*1024*1024 and maxf[0]<=MAX_SHARD
physical={k:nb[k] for k in kitpaths|allowed|{g['archive'] for g in ns}};p=dict(status='R19_V6_ACCEPTED_SHARDS_COMPOSITE_OFFLINE_ACTUAL_PENDING',packed=True,base=commit,baseManifest=manifest,manifest=nb['hive-build-manifest.json'],shiftManifest=nb['shift-lab-manifest.json'],bsp=nb['xash/shift/hive_shift_vii_art.bsp'],runtime=nb['xash/runtime/hive.js'],profile=nb[TRANSPORT_PROFILE],shiftPacks=ns,physicalExpected=physical,logicalR19={n:nmap[n] for n in sorted(new)},logicalShiftPaths=['/xash/shift/materials/'+n for n in sorted(nmap)],logicalShiftCount=92,logicalShiftBytes=sum(g['decodedBytes'] for g in ns),physicalFiles=len(nb),nested=251,logicalTotal=173,physicalBytes=total,capacityMargin256MiB=256*1024*1024-total,maxFileBytes=maxf[0],maxFilePath=maxf[1],allOld153LogicalBytesExact=True,otherFourPacksExact=True,R18FaceOverlap=0,allOtherPhysicalUnchanged=True,noRenderer=True,noCommit=True,noDeploy=True);(r/'stage-r19-v6-shards.proof.json').write_text(json.dumps(p,indent=2)+'\n')
# Reuse accepted strict validator tests, only replace expected total; dynamically use actual shard cardinality.
test=(sh/'test_shift_shards.mjs').read_text().replace('153','173').replace('requests.length,7','requests.length,profile.groups.length+1').replace('groupsLoadedOnDemand:6','groupsLoadedOnDemand:profile.groups.length');tf=S.parent/'test_r19_shards.mjs';tf.write_text(test);env=dict(os.environ,HIVE_SOURCE=str(S),HIVE_BASE=str(old),HIVE_STAGE=str(Q),HIVE_PROOF=str(S.parent/'transport-js-proof.json'));subprocess.run(['node',str(tf)],env=env,check=True)
print({k:v for k,v in p.items() if k not in ['shiftPacks','logicalR19','logicalShiftPaths']})
