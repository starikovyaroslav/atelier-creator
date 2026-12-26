"""Deterministic inventory of a finished standalone Hive distribution.

This is an integrity contract, not a licensing certificate or proof of a
bit-identical VHLT light build. A package cannot silently drift after QA.
Never add the demo fixture or a third-party game archive to this directory.
"""
import argparse
import hashlib
import json
import re
import subprocess
import zipfile
from pathlib import Path, PurePosixPath

NAME = 'hive-build-manifest.json'
EXTRAS = 'xash/runtime/extras.pk3'
EXTRAS_SHA = '2460323748d68a51f0888f1fe37262063e86f5910ae9d75180b57c071b605089'
PINS = {
    'webxash': 'c8ad29e278d18572d24f56aebd51259423180962',
    'hlsdk': '371cdf3b28998f4f3278d1eacd1b1250096324cc',
    'emscripten': '4.0.23', 'vhlt': '13b83f91d093ef146a9a78834578994d85f99d96',
}
HEX = re.compile(r'^[0-9a-f]{64}$')
REQUIRED = ('index.html', 'xash/index.html', 'xash/runtime/xash.wasm',
            'xash/runtime/hive.js', 'xash/runtime/hive_client.wasm',
            'xash/runtime/model-export.js', EXTRAS)
ARCHIVES = ('.zip', '.pak', '.pk3', '.7z', '.rar', '.tar', '.gz', '.bz2', '.xz')
TRANSPORT_PROFILE = 'xash/transport/material-packs.json'
TRANSPORT_GROUPS = {
 'shift':('xash/shift/materials/','xash/transport/shift-materials.zip'),
 'arrakis':('xash/worlds/arrakis/basin/materials/','xash/transport/arrakis-materials.zip'),
 'sky':('xash/worlds/arrakis/basin/sky/','xash/transport/arrakis-sky.zip'),
 'atrium':('xash/atrium/materials/','xash/transport/atrium-materials.zip'),
 'lab':('xash/lab/materials/','xash/transport/lab-materials.zip'),
}
TRANSPORT_ARCHIVES={a for _,a in TRANSPORT_GROUPS.values()}
SHIFT_SHARDS={f'shift-{i:02d}':(TRANSPORT_GROUPS['shift'][0],f'xash/transport/shift-materials-{i:02d}.zip') for i in range(1,9)}
ALL_TRANSPORT_ARCHIVES=TRANSPORT_ARCHIVES|{a for _,a in SHIFT_SHARDS.values()}
MAX_SHARD=20*1024*1024
TGA=re.compile(r'^[A-Za-z0-9_]+\.tga$')
MAX_MEMBER=4*1024*1024; MAX_PACK=48*1024*1024; MAX_DECODED=96*1024*1024
def transport_records(root,physical):
    # Strict allowlisted logical texture inventory; archive entries are not
    # physical file records. Verify each exact decoded byte hash and size.
    present=ALL_TRANSPORT_ARCHIVES.intersection(physical)
    if TRANSPORT_PROFILE not in physical:
        if present: raise ValueError('Material archive without transport profile')
        return {},None
    pp=root/TRANSPORT_PROFILE
    if pp.stat().st_size>128*1024: raise ValueError('Oversized material transport profile')
    data=json.loads(pp.read_text())
    sharded=data.get('version')==2 and data.get('format')=='exact-tga-deflate-v2'
    if (not sharded and (data.get('version')!=1 or data.get('format')!='exact-tga-deflate-v1')) or not isinstance(data.get('groups'),list) or not (6<=len(data['groups'])<=12 if sharded else len(data['groups'])==5):
        raise ValueError('Invalid material transport profile')
    groups=set();logical={};total=0;shift_shards=set();shift_total=0;shift_members=0;expected_archives=set()
    def size(x,limit):return type(x)==int and 0<x<=limit
    for g in data['groups']:
        id=g.get('id');shard=sharded and id in SHIFT_SHARDS;pair=SHIFT_SHARDS[id] if shard else TRANSPORT_GROUPS.get(id)
        if not pair or (sharded and id=='shift') or id in groups or (g.get('prefix'),g.get('archive'))!=pair:raise ValueError('Invalid material transport group')
        groups.add(id);prefix,archive=pair;expected_archives.add(archive);physicalArchive=physical.get(archive)
        if not physicalArchive:raise ValueError('Missing material archive')
        if not size(g.get('bytes'),MAX_SHARD if sharded else MAX_PACK) or physicalArchive['bytes']!=g['bytes'] or physicalArchive['sha256']!=g.get('sha256') or not size(g.get('decodedBytes'),MAX_DECODED):
            raise ValueError('Material archive hash/size mismatch')
        members=g.get('members')
        if not isinstance(members,list) or not 1<=len(members)<=128:raise ValueError('Invalid material member list')
        expected={};subtotal=0
        for m in members:
            name=m.get('name');h=m.get('sha256')
            if not isinstance(name,str) or not TGA.fullmatch(name) or name in expected or not size(m.get('bytes'),MAX_MEMBER) or not isinstance(h,str) or not HEX.fullmatch(h):raise ValueError('Invalid material member')
            path=prefix+name
            if path in logical or path in physical:raise ValueError('Duplicate physical/logical texture path')
            record={'path':path,'bytes':m['bytes'],'sha256':h}
            expected[name]=record;logical[path]=record;subtotal+=m['bytes']
        if subtotal!=g['decodedBytes'] or subtotal>MAX_DECODED:raise ValueError('Material decoded group size mismatch')
        with zipfile.ZipFile(root/archive) as z:
            entries=z.infolist()
            if len(entries)!=len(expected):raise ValueError('Material ZIP member count mismatch')
            seen=set()
            for info in entries:
                name=info.filename;r=expected.get(name)
                if not r or name in seen or info.is_dir() or info.flag_bits&1 or info.compress_type not in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED) or info.file_size!=r['bytes'] or info.file_size>MAX_MEMBER:
                    raise ValueError('Unexpected material ZIP member')
                seen.add(name)
                with z.open(info) as inp:
                    b=inp.read(r['bytes']+1)
                if len(b)!=r['bytes'] or hashlib.sha256(b).hexdigest()!=r['sha256']:raise ValueError('Material decoded SHA mismatch')
            if seen!=set(expected):raise ValueError('Incomplete material ZIP')
        if shard:shift_shards.add(int(id[-2:]));shift_total+=subtotal;shift_members+=len(expected)
        total+=subtotal
    if present!=expected_archives:raise ValueError('Unexpected material transport archive set')
    if sharded and (len(shift_shards)<2 or shift_shards!=set(range(1,len(shift_shards)+1)) or shift_total>MAX_DECODED or shift_members>128 or not {'arrakis','sky','atrium','lab'}<=groups):raise ValueError('Invalid Shift shard set')
    if total!=data.get('decodedBytes') or total>256*1024*1024:raise ValueError('Material transport total mismatch')
    return logical,{'profile':TRANSPORT_PROFILE,'groups':len(groups),'logicalMaterialsVerified':len(logical),'logicalMaterialBytes':total,'physicalArchiveBytes':sum(physical[a]['bytes'] for a in present)}

def digest(path):
    sha = hashlib.sha256()
    with path.open('rb') as f:
        while chunk := f.read(1024 * 1024):
            sha.update(chunk)
    return sha.hexdigest()

def safe_entry(name):
    if not isinstance(name, str) or '\\' in name or not name:
        raise ValueError('Invalid asset path')
    path = PurePosixPath(name)
    if path.is_absolute() or '..' in path.parts or str(path) != name:
        raise ValueError(f'Invalid asset path: {name}')
    return path

def validate_nested(root, by_path):
    """Check every declared hash in model/material sub-manifests."""
    validated = 0
    def visit(value, parent):
        nonlocal validated
        if isinstance(value, list):
            for entry in value:
                visit(entry, parent)
        elif isinstance(value, dict):
            sha = value.get('sha256', value.get('sha'))
            if sha is not None:
                if not isinstance(sha, str) or not HEX.fullmatch(sha):
                    raise ValueError(f'Invalid declared hash in {parent}')
                file = safe_entry(value.get('file', value.get('name')))
                # Lore source provenance refers to the original packaged native
                # art directory, not the derived copy next to the manifest.
                # Still verify exact source bytes; never exempt a nested hash.
                if parent == PurePosixPath('xash/shift/lore') and value.get('kind') == 'original-native-art':
                    if not re.fullmatch(r'art_[0-9]{2}\.mdl', str(file)):
                        raise ValueError(f'Invalid native art provenance: {file}')
                    target = str(PurePosixPath('xash/art') / file)
                else:
                    target = str(parent / file)
                record = by_path.get(target)
                if not record or record['sha256'] != sha:
                    raise ValueError(f'Asset manifest mismatch: {target}')
                if 'bytes' in value and value['bytes'] != record['bytes']:
                    raise ValueError(f'Asset size mismatch: {target}')
                validated += 1
            for child in value.values():
                if isinstance(child, (list, dict)):
                    visit(child, parent)
    for name in sorted(by_path):
        if name.startswith('xash/') and name.endswith('/manifest.json'):
            visit(json.loads((root / name).read_text()), PurePosixPath(name).parent)
    return validated

def inventory(root, source_commit, *, required=REQUIRED):
    root = Path(root)
    if not root.is_dir() or root.is_symlink():
        raise ValueError('Expected normal distribution directory')
    if not re.fullmatch(r'[0-9a-f]{40}', source_commit):
        raise ValueError('Expected immutable source commit SHA')
    records = []
    for path in sorted(root.rglob('*')):
        name = path.relative_to(root).as_posix()
        safe_entry(name)
        if path.is_symlink():
            raise ValueError(f'Symlink forbidden in distribution: {name}')
        if path.is_dir() or name == NAME:
            continue
        if not path.is_file():
            raise ValueError(f'Not a regular distribution file: {name}')
        if any(part.startswith('.') for part in PurePosixPath(name).parts):
            raise ValueError(f'Hidden file forbidden: {name}')
        if path.suffix.lower() in ARCHIVES and name != EXTRAS and name not in ALL_TRANSPORT_ARCHIVES:
            raise ValueError(f'Unapproved archive: {name}')
        if 'uplink' in name.lower() or 'demo.zip' in name.lower():
            raise ValueError(f'External game data forbidden: {name}')
        record = {'path':name,'bytes':path.stat().st_size,'sha256':digest(path)}
        if name == EXTRAS and record['sha256'] != EXTRAS_SHA:
            raise ValueError('Engine extras differs from pinned upstream')
        records.append(record)
    records.sort(key=lambda item:item['path'])
    by_path = {item['path']:item for item in records}
    missing = set(required)-by_path.keys()
    if missing:
        raise ValueError(f'Missing release files: {sorted(missing)}')
    logical,transport=transport_records(root,by_path)
    validated = validate_nested(root,{**by_path,**logical})
    result = {'version':1,'sourceCommit':source_commit,'toolchain':PINS,
            'files':records,'fileCount':len(records),
            'totalBytes':sum(r['bytes'] for r in records),
            'declaredAssetHashesVerified':validated,
            'bootstrap':('original-story-data; legacy-demo-not-packaged' if 'xash/bootstrap/hive_hud.spr' in by_path else 'external-demo-not-packaged'),
            'hashDefinition':'sha256 of exact distribution bytes; manifest excludes itself'}
    if transport: result['materialTransport']=transport
    return result

def write_manifest(root, source_commit):
    data = inventory(root, source_commit)
    (Path(root) / NAME).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
    return data

def verify_manifest(root):
    target = Path(root) / NAME
    if target.is_symlink() or not target.is_file():
        raise ValueError('Missing or unsafe build manifest')
    saved = json.loads(target.read_text())
    recomputed = inventory(root, saved['sourceCommit'])
    if saved != recomputed:
        raise ValueError('Distribution files or provenance have changed since manifest creation')
    return saved

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('distribution', type=Path)
    ap.add_argument('--source-commit')
    ap.add_argument('--verify', action='store_true')
    args = ap.parse_args()
    if args.verify:
        result = verify_manifest(args.distribution)
    else:
        sha = args.source_commit or subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
        result = write_manifest(args.distribution, sha)
    print(json.dumps({k:result[k] for k in ('sourceCommit','fileCount','totalBytes','declaredAssetHashesVerified')}))
