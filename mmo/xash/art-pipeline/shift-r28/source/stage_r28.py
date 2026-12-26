"""Exact immutable parent and hardlink-only unchanged files. No renderer or repo mutation."""
from production_manifest import verify_manifest,write_manifest
from pathlib import Path
import hashlib,json,os,sys
base=Path(sys.argv[1]).resolve(); out=Path(sys.argv[2]); commit=sys.argv[3]; expected=sys.argv[4]
h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert h(base/'hive-build-manifest.json')==expected
assert h(base/'xash/runtime/hive.js')=='256fc3f92e894aac7c0d4cae5d6217209a84d9b341c401ab486b53f1add52239'
assert h(base/'xash/shift/hive_shift_vii_art.bsp')=='b89c3124350efe279c63143b54b7786784a23f8ac661e0f2abe8e6534000d121'
a=verify_manifest(base);assert a['sourceCommit']==commit and not out.exists()
# Independent known R26 exact models must be present for any approved parent.
for name,sha in [('a_e336f14d88c8d2fd7e5b.mdl','e336f14d88c8d2fd7e5bd5e092be8a68e757726fe1de6bf8467ae5d382702295'),('a_e36292c696c460d70da0.mdl','e36292c696c460d70da0eb519f65fce83493e9b8b894081f54a6ad78661b8bdf')]:assert h(base/'xash/shift/cast'/name)==sha
exclude={'xash/runtime/hive.js','hive-build-manifest.json','shift-lab-manifest.json'}
for f in base.rglob('*'):
 if f.is_file() and f.relative_to(base).as_posix() not in exclude:
  d=out/f.relative_to(base);d.parent.mkdir(parents=True,exist_ok=True);os.link(f,d)
over={'xash/runtime/hive.js':Path('output/hive.js')}
for f in Path('output/weigh-kit').iterdir():over['xash/shift/weigh-kit/'+f.name]=f
for rel,f in over.items():
 d=out/rel;d.parent.mkdir(parents=True,exist_ok=True);os.link(f,d)
m=json.loads((base/'shift-lab-manifest.json').read_text());m.update(kind='private-R28-weigh-hall-offline-review',weighHallBase=commit,weighHallActualStatus='pending',changedFiles=sorted(over),removedFiles=[])
m['files']=[dict(path=f.relative_to(out).as_posix(),bytes=f.stat().st_size,sha256=h(f)) for f in sorted(out.rglob('*')) if f.is_file()]
(out/'shift-lab-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');write_manifest(out,commit);r=verify_manifest(out)
x={f.relative_to(base).as_posix():h(f) for f in base.rglob('*') if f.is_file()};y={f.relative_to(out).as_posix():h(f) for f in out.rglob('*') if f.is_file()}
assert not set(x)-set(y) and {k for k in y if x.get(k)!=y[k]}==set(over)|{'shift-lab-manifest.json','hive-build-manifest.json'}
assert all(f.suffix.lower() not in {'.ogg','.mp3','.wav','.aac','.flac','.mid','.midi'} for f in out.rglob('*') if f.is_file())
assert r['totalBytes']<256*1024**2 and max(f.stat().st_size for f in out.rglob('*') if f.is_file())<25*1024**2
s=dict(status='offline R28 candidate pending art/native QA',sourceCommit=commit,parentManifest=expected,manifest=y['hive-build-manifest.json'],shift=y['shift-lab-manifest.json'],runtime=y['xash/runtime/hive.js'],bsp=y['xash/shift/hive_shift_vii_art.bsp'],cast=y['xash/shift/cast/manifest.json'],client=y['xash/runtime/hive_client.wasm'],profile=y['xash/transport/material-packs.json'],physicalBytes=r['totalBytes'],maxFile=max(f.stat().st_size for f in out.rglob('*') if f.is_file()),files=len(y),new=len(y)-len(x),nested=r['declaredAssetHashesVerified'],materialTransport=r['materialTransport'],changed={k:y[k] for k in over},allOtherPhysicalBytesExact=True)
Path('proof/stage-r28.json').write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(s,indent=2))
