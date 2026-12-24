"""Prepare a new exact isolated weighted cast fixture from a checked source.
No live edits or deployment. Normalize position/normal weights, rename
content-addressed model files, refresh nested manifest and full inventory.
Native visual/campaign QA is still required on the resulting fixture.
"""
import argparse,pathlib,json,hashlib,shutil,tempfile
from normalize_studio_weights import normalize
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def pack(src,out):
 src,out=src.resolve(),out.resolve();assert not out.exists() and src not in out.parents
 inv=src/'shift-lab-manifest.json';old=json.loads(inv.read_text());expected={r['path']:r for r in old['files']};actual={p.relative_to(src).as_posix():dict(path=p.relative_to(src).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in src.rglob('*') if p.is_file() and p!=inv};assert expected==actual
 with tempfile.TemporaryDirectory(dir=out.parent,prefix='cast-normalization-') as tmp:
  dest=pathlib.Path(tmp)/'fixture';shutil.copytree(src,dest);cast=dest/'xash/shift/cast';mp=cast/'manifest.json';rows=json.loads(mp.read_text());proof=[]
  for x in rows:
   p=cast/x['file'];assert sha(p)==x['sha'] and p.stat().st_size==x['bytes']
   if x['style']=='default':continue
   assert x['motion'] in ('ual-retarget-v1','cmu-07-04-retarget-v1','cmu-07-04-planted-v1')
   r=normalize(p);new=r['afterSHA256'];filename='a_'+new[:20]+'.mdl';target=cast/filename
   if p!=target:assert not target.exists();p.rename(target)
   x.update({'file':filename,'hash':new[:20],'sha':new,'bytes':target.stat().st_size,'weightNormalization':'studio-weight-sum255-v1'})
   proof.append({'style':x['style'],'file':filename,**r})
  mp.write_text(json.dumps(rows,indent=2)+'\n')
  old['changedFiles']={k:v for k,v in old['changedFiles'].items() if (dest/k).is_file()}
  for p in cast.iterdir():
   if p.is_file():old['changedFiles'][p.relative_to(dest).as_posix()]=sha(p)
  old['files']=[dict(path=p.relative_to(dest).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(dest.rglob('*')) if p.is_file() and p.name!='shift-lab-manifest.json']
  old['kind']='normalized-cast-QA-not-production';(dest/'shift-lab-manifest.json').write_text(json.dumps(old,indent=2)+'\n');dest.rename(out)
 assert len(proof)==7
 return {'status':'offline-normalized-cast-candidate','sourceManifestSha256':sha(src/'xash/shift/cast/manifest.json'),'castManifestSha256':sha(out/'xash/shift/cast/manifest.json'),'bspSha256':sha(out/'xash/shift/hive_shift_vii_art.bsp'),'runtimeSha256':sha(out/'xash/runtime/hive.js'),'roles':proof,'scope':'New QA only, all 7 weighted roles exact sum255; unweighted default untouched. Full native movement, visual and both ending routes required.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();print(json.dumps(pack(a.source,a.output),indent=2))
