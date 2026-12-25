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
        if path.suffix.lower() in ARCHIVES and name != EXTRAS:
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
    validated = validate_nested(root, by_path)
    return {'version':1,'sourceCommit':source_commit,'toolchain':PINS,
            'files':records,'fileCount':len(records),
            'totalBytes':sum(r['bytes'] for r in records),
            'declaredAssetHashesVerified':validated,
            'bootstrap':('original-story-data; legacy-demo-not-packaged' if 'xash/bootstrap/hive_hud.spr' in by_path else 'external-demo-not-packaged'),
            'hashDefinition':'sha256 of exact distribution bytes; manifest excludes itself'}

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
