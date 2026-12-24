"""Package the exact witnessed Shift VII distribution, never mutate its input.
No deployment. Optional art BSP/CSS overlay must be separately reviewed and
its exact SHA-256 supplied; prior route receipts do not validate changed art.
"""
import argparse, json, shutil, tempfile, hashlib, struct
from pathlib import Path
from production_manifest import digest, write_manifest, inventory
from check_hive_release_package import check

ROOT=Path(__file__).resolve().parent
MAP='xash/shift/hive_shift_vii_art.bsp'
CSS='xash/campaign.css'
CAST='xash/shift/cast/manifest.json'
BUNDLE='xash/runtime/hive.js'
EXPECTED={MAP:'20f01c7111afd6ff6d22dc9680b5d9e6364a325c250ffd9ca25fb67af0ab4f67',CAST:'0c2e697ad32892d67ad14ba39e7fa9bdf641089893e1da4834974bfeca74ef97',BUNDLE:'5db0116543be41afab85c3c3a493d883023572466b5b792fbd89bea33db969f3'}
QUERY='/xash/?shift-story=1&amp;npc=1&amp;art-pass=1&amp;cast=1&amp;readyProps=1&amp;reconstruction=1&amp;reconstructionFx=1&amp;industrialProps=1&amp;shrineArt=1&amp;galleryArt=1&amp;cinematic=1'

def files(root, omit):
 return [{'path':p.relative_to(root).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(root.rglob('*')) if p.is_file() and p.relative_to(root).as_posix() not in omit]

def verified_art_receipts(dest,receipts):
 if not receipts:return False
 if len(receipts)!=2:raise ValueError('Both fresh art routes required')
 actual={p:digest(dest/p) for p in (MAP,CSS,CAST,BUNDLE)}
 outcomes=set()
 for path in receipts:
  r=json.loads(path.read_text());outcome=r.get('outcome')
  assert r['status']=='pass' and outcome in ('witness','legal') and outcome not in outcomes
  assert r['nativeFixtureHashes']==actual, 'Receipt belongs to different native bytes'
  assert len(r['save']['history'])==7 and r['save']['history'][-1]['action']=='exit'
  assert not r['errors'] and not r['external'] and r['sockets']==0
  assert r['restored']=={'rationMode':outcome+'_paid','sceneState':None,'gate':'true'}
  assert len(r['castWitness'])==2 and len(r['castWitness'][0]['loaded'])==7
  assert r['castWitness'][0]['loaded']==r['castWitness'][1]['loaded']
  assert all(x['before']==x['after'] for x in r['scenes'])
  outcomes.add(outcome)
 return outcomes=={'witness','legal'}

def checked_cast_overlay(candidate,manifest_sha,bundle_sha):
 c=Path(candidate);cast=c/'xash/shift/cast';manifest=cast/'manifest.json';bundle=c/BUNDLE
 assert digest(manifest)==manifest_sha and digest(bundle)==bundle_sha
 original=json.loads((c/'shift-lab-manifest.json').read_text());assert files(c,{'shift-lab-manifest.json','hive-build-manifest.json'})==original['files']
 rows=json.loads(manifest.read_text());styles={'default','shift-clerk','shift-ivo','shift-witness','shift-rem','shift-guard','shift-resident','shift-ration'}
 assert len(rows)==len(styles) and {x['style'] for x in rows}==styles
 assert {p.name for p in cast.iterdir()}=={'manifest.json'}|{x['file'] for x in rows}
 for x in rows:
  path=cast/x['file'];assert path.name==x['file'] and digest(path)==x['sha'] and path.stat().st_size==x['bytes']
  if x['style']=='default':continue
  assert x.get('weightNormalization')=='studio-weight-sum255-v1'
  b=path.read_bytes();i=lambda o:struct.unpack_from('<i',b,o)[0];assert b[:4]==b'IDST' and i(4)==10 and i(72)==len(b) and i(136)&0xc0000000==0xc0000000 and i(164)==17
  for k in range(i(204)):
   bp=i(208)+k*76
   for j in range(i(bp+64)):
    m=i(bp+72)+j*112
    for n,off in [(i(m+80),i(m+104)),(i(m+92),i(m+108))]:
     assert 0<n<=16384 and off>0 and off+8*n<=len(b)
     for v in range(n):assert sum(b[off+8*v:off+8*v+4])==255
 return c,rows

def pack(src,out,commit,overlay=None,receipts=(),cast_overlay=None):
 src,out=src.resolve(),out.resolve()
 assert not out.exists() and not src in out.parents
 old=json.loads((src/'shift-lab-manifest.json').read_text())
 raw=inventory(src,commit)  # all nested model hashes, pinned extras, paths
 exact={r['path']:r for r in files(src,{'shift-lab-manifest.json','hive-build-manifest.json'})}
 assert exact=={r['path']:r for r in old['files']},'Original QA bytes mismatch'
 assert all(digest(src/p)==h for p,h in EXPECTED.items()),'Not the full-route checked fixture'
 with tempfile.TemporaryDirectory(dir=out.parent,prefix='shift-release-') as tmp:
  dest=Path(tmp)/'dist';shutil.copytree(src,dest)
  for f in ('THIRD_PARTY.md','ROCKETBOX-MIT.txt'):shutil.copy2(ROOT/'licenses'/f,dest/'licenses'/f)
  home=dest/'index.html';s=home.read_text()
  marker='<div class="worlds">';assert s.count(marker)==1
  cta='<section class="world" style="min-height:240px;margin:36px 0 0"><div><small>НОВАЯ СМЕНА · СЕКТОР VII</small><h2>Смена VII</h2><p>Заступите на смену. Познакомьтесь с жителями, разберитесь в документах и решите, кому доверять.</p></div><a href="'+QUERY+'">Начать смену VII</a></section>'
  home.write_text(s.replace(marker,cta+marker).replace('<h1>Две истории.</h1>','<h1>ATELIER.</h1>').replace('Два самостоятельных мира, отдельные сохранения.','Два самостоятельных мира и новая история Улья. Отдельные сохранения.'))
  changed=['index.html','licenses/THIRD_PARTY.md','licenses/ROCKETBOX-MIT.txt']
  if overlay:
   for path,file,sha in overlay:
    assert path in (MAP,CSS) and digest(file)==sha
    shutil.copy2(file,dest/path);changed.append(path)
  removed=[]
  if cast_overlay:
   c,rows=checked_cast_overlay(*cast_overlay)
   current=json.loads((dest/CAST).read_text());new_default=next(x for x in rows if x['style']=='default');old_default=next(x for x in current if x['style']=='default');assert new_default==old_default,'Unweighted default changed'
   old_dir=(dest/CAST).parent;old_names={p.name for p in old_dir.iterdir()};new_names={p.name for p in (c/CAST).parent.iterdir()}
   for name in sorted(old_names-new_names):removed.append('xash/shift/cast/'+name)
   shutil.rmtree(old_dir);shutil.copytree((c/CAST).parent,old_dir);shutil.copy2(c/BUNDLE,dest/BUNDLE)
   changed.extend(['xash/shift/cast/'+p for p in sorted(new_names) if p!='a_'+old_default['hash']+'.mdl']);changed.append(BUNDLE)
  route_verified=verified_art_receipts(dest,receipts) if overlay or cast_overlay else True
  if cast_overlay:assert route_verified,'Normalized cast cannot release before both exact native receipts'

  old['kind']='private-release-candidate-full-native-route-tested' if route_verified else 'private-release-candidate-art-overlay-not-route-regressed'
  old['sourceCommit']=commit
  old['changedFiles']={k:v for k,v in old['changedFiles'].items() if (dest/k).is_file()}
  old['changedFiles'].update({p:digest(dest/p) for p in changed})
  old['files']=files(dest,{'shift-lab-manifest.json','hive-build-manifest.json'})
  (dest/'shift-lab-manifest.json').write_text(json.dumps(old,indent=2)+'\n')
  write_manifest(dest,commit)
  result=check(dest)
  result.update({'originalCheckedHashes':EXPECTED,'currentCheckedHashes':{p:digest(dest/p) for p in EXPECTED},'changedAssetFiles':changed,'removedAssetFiles':removed,'fullRouteReceiptsApply':route_verified,'artReceipts':[{'file':p.name,'sha256':digest(p)} for p in receipts],'rawInventoryVerified':len(raw['files']),'launchQuery':QUERY.replace('&amp;','&'),'scope':'Standalone packaging integrity only; no new native run, no publication. Debug/NPC probe and software quality override omitted from player launch.'})
  dest.rename(out)
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);p.add_argument('--source-commit',required=True);p.add_argument('--art-bsp',type=Path);p.add_argument('--art-bsp-sha');p.add_argument('--art-css',type=Path);p.add_argument('--art-css-sha');p.add_argument('--art-receipt',type=Path,action='append',default=[]);p.add_argument('--cast-overlay',type=Path);p.add_argument('--cast-overlay-manifest-sha');p.add_argument('--cast-overlay-bundle-sha');a=p.parse_args()
 assert bool(a.art_bsp)==bool(a.art_bsp_sha) and bool(a.art_css)==bool(a.art_css_sha)
 overlay=[(path,f,h) for path,f,h in ((MAP,a.art_bsp,a.art_bsp_sha),(CSS,a.art_css,a.art_css_sha)) if f]
 assert bool(a.cast_overlay)==bool(a.cast_overlay_manifest_sha)==bool(a.cast_overlay_bundle_sha)
 cast=(a.cast_overlay,a.cast_overlay_manifest_sha,a.cast_overlay_bundle_sha) if a.cast_overlay else None
 print(json.dumps(pack(a.source,a.output,a.source_commit,overlay,a.art_receipt,cast),indent=2))
