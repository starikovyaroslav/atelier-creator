"""R36 residential district only: exact reviewed declaration and byte integrity."""
from pathlib import Path
import hashlib,json
EXPECTED='dde629eee6a54c661ce5b15850d89782547351ccccf48e542d4aed5c26011ab6'
BSP='e12ec03569d11525c42d7ecb7703dae2d9822810cb68b37170c67a0c82e74294'
BASE={f'r36_hab{i}.mdl' for i in range(1,9)}|{f'r36_optics{i}.mdl' for i in range(1,7)}
VARIANTS={f'r36_{v}{i}.mdl' for v in ('order','compromise','residents') for i in range(2)}
FILES=BASE|VARIANTS
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def verified_epilogue_r36_files(root,bsp=None):
    root=Path(root);manifest=root/'manifest.json'
    if not manifest.is_file() or manifest.is_symlink():raise SystemExit('Build R36 district first: python3 mmo/xash/build_epilogue_r36.py')
    raw=manifest.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED:raise SystemExit('R36 district manifest differs from reviewed source export')
    data=json.loads(raw);entries=data['models'];names=[e['file'] for e in entries]
    if data['version']!=1 or data['bspSha256']!=BSP or len(names)!=20 or set(names)!=FILES:raise SystemExit('Invalid R36 district mapping')
    if bsp is not None and (not Path(bsp).is_file() or digest(Path(bsp))!=BSP):raise SystemExit('R36 district does not match native epilogue BSP')
    result=[(manifest,'manifest.json')]
    for e in entries:
        name=e['file'];p=root/name
        if name not in FILES or e['id']+'.mdl'!=name or not p.is_file() or p.is_symlink():raise SystemExit('Missing R36 district model '+name)
        if p.stat().st_size!=e['bytes'] or digest(p)!=e['sha256']:raise SystemExit('Invalid R36 district model '+name)
        result.append((p,name))
    return result
