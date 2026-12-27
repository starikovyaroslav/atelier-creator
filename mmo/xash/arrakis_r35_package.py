"""Watershed-only reviewed asset packaging. No unrelated map/script changes."""
from pathlib import Path
import hashlib,json
EXPECTED='6752fcbda393a89220f492d7caa38990fb092187f92e5d0314493485915876e6'
BSP='d9b7b769581ec0e0946cbd37a5c141f5fe61074606277d03d6b36d4625eda33a'
FILES={f'ar35_{n}.mdl' for n in ('west','east','divide','erg_w','erg_e','weir','breather','tithe')}
def verified_arrakis_r35_files(root):
    root=Path(root);manifest=root/'manifest.json'
    if not manifest.is_file() or manifest.is_symlink():raise SystemExit('Build R35 watershed first: python3 mmo/xash/build_arrakis_r35.py')
    raw=manifest.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED:raise SystemExit('R35 watershed manifest differs from reviewed source export')
    data=json.loads(raw);names=[e['file'] for e in data['models']]
    if data['bspSha256']!=BSP or len(names)!=8 or set(names)!=FILES:raise SystemExit('Invalid R35 watershed mapping')
    result=[(manifest,'manifest.json')]
    for e in data['models']:
        name=e['file'];p=root/name
        if name not in FILES or not p.is_file() or p.is_symlink():raise SystemExit('Missing R35 watershed model '+name)
        b=p.read_bytes()
        if len(b)!=e['bytes'] or hashlib.sha256(b).hexdigest()!=e['sha256']:raise SystemExit('Invalid R35 watershed model '+name)
        result.append((p,name))
    return result
