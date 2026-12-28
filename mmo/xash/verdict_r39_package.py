"""Private R39 tribunal: exact scoped reviewed native kit, no undeclared paths."""
from pathlib import Path
import hashlib,json,struct
EXPECTED='5f1d63f97dc4d8c389f51dbc60ba9d27cd6e4e6d0c3431838ffcb43d0b459b6b'
BSP='f0ec0c147ec634c6695890017254921007eb71d129897dfd21b175321740ab12'
IDS=('r39_nave','r39_west','r39_east','r39_rear','r39_seal_pending','r39_seal_order','r39_seal_compromise','r39_seal_residents','r39_inlay')
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verified_verdict_r39_files(root,bsp=None):
    root=Path(root);manifest=root/'manifest.json'
    if not manifest.is_file() or manifest.is_symlink():raise SystemExit('Build R39 tribunal first: python3 mmo/xash/build_verdict_r39.py')
    if digest(manifest)!=EXPECTED:raise SystemExit('R39 manifest differs from reviewed source export')
    m=json.loads(manifest.read_bytes())
    if m['version']!=1 or m['zone']!='verdict' or m['bspSha256']!=BSP or tuple(e['id'] for e in m['models'])!=IDS or tuple(e['file'] for e in m['models'])!=tuple(n+'.mdl' for n in IDS):raise SystemExit('Invalid R39 tribunal mapping')
    if bsp is not None and (not Path(bsp).is_file() or digest(bsp)!=BSP):raise SystemExit('R39 tribunal does not match native Verdict BSP')
    result=[(manifest,'manifest.json')]
    for e in m['models']:
        p=root/e['file']
        if not p.is_file() or p.is_symlink() or p.stat().st_size!=e['bytes'] or digest(p)!=e['sha256']:raise SystemExit('Invalid R39 tribunal model '+e['file'])
        r=p.read_bytes()
        if r[:4]!=b'IDST' or struct.unpack_from('<i',r,4)[0]!=10 or struct.unpack_from('<i',r,72)[0]!=e['bytes'] or struct.unpack_from('<i',r,180)[0]!=e['textures'] or struct.unpack_from('<i',r,204)[0]!=e['parts']:raise SystemExit('Invalid Studio model '+e['file'])
        result.append((p,e['file']))
    return result
