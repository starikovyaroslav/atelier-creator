"""Vox-only production packaging: validate exact approved regenerated file set."""
from pathlib import Path
import hashlib,json
EXPECTED="a2e40615f7a11c55bd8397c7c898e47673c43fb5659b38971bc3f31e0521602c"
FILES={"vox_r33_stack_l.mdl","vox_r33_stack_r.mdl","vox_r33_arch.mdl","vox_r33_wall.mdl","vox_r33_wall_upper.mdl","vox_r33_relay.mdl","vox_r33_rear.mdl"}
def verified_vox_r33_files(root):
    root=Path(root)
    manifest=root/'manifest.json'
    if not manifest.is_file() or manifest.is_symlink():raise SystemExit('Build Vox R33 kit first: node mmo/xash/build_vox_r33.mjs')
    raw=manifest.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED:raise SystemExit('Vox R33 manifest does not match the reviewed native kit')
    data=json.loads(raw)
    names=[e['file'] for e in data['models']]
    if len(names)!=7 or set(names)!=FILES:raise SystemExit('Invalid Vox R33 model list')
    result=[(manifest,'manifest.json')]
    for e in data['models']:
        p=root/e['file']
        if not p.is_file() or p.is_symlink():raise SystemExit('Missing Vox R33 model '+e['file'])
        b=p.read_bytes()
        if len(b)!=e['bytes'] or hashlib.sha256(b).hexdigest()!=e['sha256']:raise SystemExit('Invalid Vox R33 model '+e['file'])
        result.append((p,e['file']))
    return result
