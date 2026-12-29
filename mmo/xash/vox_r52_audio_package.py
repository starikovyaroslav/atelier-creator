"""Only the six exact original source-authored Vox effects and manifest; no other assets."""
import hashlib,json,subprocess,sys,wave
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCE=Path(__file__).resolve().parent
EXPECTED_BSP='d5a5b3a53df83983b08ec2d986f6c7d958782dd1a2669bddd00e85bda90e7cc4'
EXPECTED_MANIFEST='4b0b759b70af861d49e1f9d42d10a2b587bc30a007e737a185b6234fe0610383'
EXPECTED_IDS={'air-bed','machine-fault','machine-healthy','footstep-1','footstep-2','footstep-3'}
def verified_vox_r52_audio(root,bsp):
 root=Path(root);bsp=Path(bsp);assert bsp.is_file()and not bsp.is_symlink()and H(bsp.read_bytes())==EXPECTED_BSP
 manifest=SOURCE/'view/vox-r52-audio-manifest.json';generator=SOURCE/'art-pipeline/vox-r52-audio/author_vox_sfx.py';raw=manifest.read_bytes();assert H(raw)==EXPECTED_MANIFEST;m=json.loads(raw);assert m['sourceSHA']==H(generator.read_bytes()) and m['provenance']=='original-procedural-source'
 assert not root.is_symlink();root.mkdir(parents=True,exist_ok=True)
 for name in ('work','preview','proof'):
  p=root/name;assert not p.is_symlink();p.mkdir(exist_ok=True)
 # Pinned source generator does not read other game assets, old retained output only from this named build folder.
 subprocess.run([sys.executable,str(generator),str(root)],check=True)
 assert {a['id']for a in m['assets']}==EXPECTED_IDS and len(m['assets'])==6
 files=[(manifest,'manifest.json')];total=0
 for a in m['assets']:
  name=a['id']+'.wav';p=root/'work'/name;assert a['file']==name and p.is_file() and not p.is_symlink()
  b=p.read_bytes();assert len(b)==a['bytes'] and H(b)==a['sha256']
  with wave.open(str(p),'rb')as w:assert (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())==(1,2,22050,a['frames'])
  files.append((p,name));total+=len(b)
 assert total<=1258291 and {p.name for p in (root/'work').iterdir()}=={a['file']for a in m['assets']}
 return files
