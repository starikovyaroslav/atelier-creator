"""Package only the exact independently verified Blender-first R41 role models."""
from pathlib import Path
import hashlib,json,struct
MANIFEST_SHA='9d468cb738d9516960703ab19bff169792f208ac891e0405fb55ba4585b4becf'
FILES={'sigma':('a_bcb00817ad5b60b3e5ee.mdl','bcb00817ad5b60b3e5eede120644ee372a34910ddbadebf95a37cb868e786091',1451876)}
BSP={'vox':'d5a5b3a53df83983b08ec2d986f6c7d958782dd1a2669bddd00e85bda90e7cc4','verdict':'f0ec0c147ec634c6695890017254921007eb71d129897dfd21b175321740ab12'}
H=lambda b:hashlib.sha256(b).hexdigest()
def verified_r41_files(root,vox_bsp,verdict_bsp):
 root=Path(root);manifest=root/'manifest.json'
 if not root.is_dir() or root.is_symlink() or not manifest.is_file() or manifest.is_symlink():raise SystemExit('Build R41 roles first: python3 mmo/xash/build_r41_roles.py --base-dist <exact verified V79>')
 for role,path in [('vox',vox_bsp),('verdict',verdict_bsp)]:
  p=Path(path)
  if not p.is_file() or H(p.read_bytes())!=BSP[role]:raise SystemExit('R41 role native anchor changed: '+role)
 if H(manifest.read_bytes())!=MANIFEST_SHA:raise SystemExit('R41 role manifest digest mismatch')
 m=json.loads(manifest.read_text());entries=m.get('models',[])
 if m.get('version')!=1 or m.get('id')!='r41' or len(entries)!=1 or {x.get('role') for x in entries}!=set(FILES):raise SystemExit('R41 role declarations invalid')
 result=[(manifest,'manifest.json')]
 for entry in entries:
  role=entry['role'];name,sha,size=FILES[role];path=root/name
  if entry.get('file')!=name or entry.get('sha')!=sha or entry.get('bytes')!=size or not path.is_file() or path.is_symlink():raise SystemExit('R41 role resource mismatch '+role)
  b=path.read_bytes();I=lambda n:struct.unpack_from('<i',b,n)[0]
  if len(b)!=size or H(b)!=sha or b[:4]!=b'IDST' or I(4)!=10 or I(72)!=size or I(140)!=80 or I(164)!=17 or I(172)!=1 or I(136)!=-1073741824:raise SystemExit('R41 native role validation failed: '+role)
  result.append((path,name))
 if {x.name for x in root.iterdir()}!={x[1] for x in result}:raise SystemExit('Unexpected R41 directory entries')
 return result
