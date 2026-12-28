"""Late character variants: strict, declared-only native packaging. Original role files remain untouched."""
from pathlib import Path
import hashlib,json
EXPECTED='3fbd1a563db8da85fb3d779d8fd459e62f26cb66afa2d0df849422163b5559cb'
BSP='e12ec03569d11525c42d7ecb7703dae2d9822810cb68b37170c67a0c82e74294'
FILES={
 'shift-resident-late37b':('a_30f45d1702c14a561976.mdl','30f45d1702c14a561976e85a1d7dd50500cc82eb2be4604879b2f65f19512838',1228792,'e36292c696c460d70da0eb519f65fce83493e9b8b894081f54a6ad78661b8bdf'),
 'tithe-worker-late37b':('a_9cd1cb548d4f016be588.mdl','9cd1cb548d4f016be588771ad479468cdbc6c3d39246d453110bd47ae90f833b',1451876,'296213445ffb004b9f9a3319bee24f5a39b4ff03c33ac448b366e6373db6a130'),
 'tithe-watchman-late37b':('a_dca6e704e84bcab29a12.mdl','dca6e704e84bcab29a1238e1555c9a14582eac5c40824cc8871287066c73e430',1292928,'5cb51c5ec820f25c8ae69ba5501c713e6ed6b5d249c304f2df162084b99d35ec'),
}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verified_epilogue_r37b_files(root,bsp=None):
 root=Path(root);manifest=root/'manifest.json'
 if not root.is_dir() or root.is_symlink() or not manifest.is_file() or manifest.is_symlink():raise SystemExit('Build R37B late animations first: python3 mmo/xash/build_epilogue_r37b.py --base-dist <verified original distribution>')
 if digest(manifest)!=EXPECTED:raise SystemExit('R37B manifest does not match exact reviewed export')
 data=json.loads(manifest.read_text());entries=data.get('models',[])
 if data.get('version')!=1 or data.get('id')!='r37b' or len(entries)!=3 or {e.get('style') for e in entries}!=set(FILES):raise SystemExit('Invalid R37B variant declarations')
 if bsp is not None and (not Path(bsp).is_file() or digest(Path(bsp))!=BSP):raise SystemExit('R37B role support does not match reviewed epilogue BSP')
 result=[(manifest,'manifest.json')]
 for e in entries:
  name,h,size,source=FILES[e['style']];path=root/name
  if e.get('file')!=name or e.get('sha')!=h or e.get('bytes')!=size or e.get('sourceSHA')!=source or e.get('hash')!=h[:20] or not path.is_file() or path.is_symlink() or path.stat().st_size!=size or digest(path)!=h:raise SystemExit('Unverified R37B variant '+name)
  result.append((path,name))
 return result
