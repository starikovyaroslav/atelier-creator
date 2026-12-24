"""Stage the intake only on an independent internal gallery lab copy."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
from struct import unpack_from
from check_shift_story_bsp import check, entities
from check_shift_atmosphere_hulls import compare as compare_hulls

ROOT = Path(__file__).resolve().parent
MAP = 'xash/shift/hive_shift_vii_art.bsp'
CSS = 'xash/campaign.css'
MANIFEST = 'shift-lab-manifest.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage(source, bsp, output):
    source, output = source.resolve(), output.resolve()
    if output.exists() or source in output.parents:
        raise ValueError('Provide a fresh sibling directory')
    report = json.loads((source/MANIFEST).read_text())
    if report['kind'] != 'internal-native-QA-not-production' or (source/'hive-build-manifest.json').exists():
        raise ValueError('Expected internal lab only')
    rows = {r['path']:r for r in report['files']}
    paths = {f.relative_to(source).as_posix() for f in source.rglob('*') if f.is_file()}
    if paths != set(rows) | {MANIFEST} or len(rows) != len(report['files']):
        raise ValueError('Unexpected inventory')
    for name, row in rows.items():
        path = source/name
        if path.stat().st_size != row['bytes'] or sha(path) != row['sha256']:
            raise ValueError('Unverified input '+name)
    if 'xash/shift/gallery/manifest.json' not in paths:
        raise ValueError('Missing gallery')
    check(source/'xash/shift/hive_shift_vii_r1.bsp', bsp)
    def fixed(path):
        return [r for r in entities(path)
                if r['classname'] in ('info_player_start','func_door')]
    if fixed(source/MAP) != fixed(bsp):
        raise ValueError('Spawn or door changed')
    # Art-only maps must not alter sampled native body/clip hulls.
    # This guard is in addition to the actual in-engine gameplay tests.
    proof = compare_hulls(source/MAP, bsp)
    if not proof['pass']:
        raise ValueError('Atmosphere BSP introduces sampled collision differences')
    data = bsp.read_bytes()
    start, length = unpack_from('<ii',data,4+8*2)
    textures = data[start:start+length]
    count, = unpack_from('<i',textures)
    embedded = set()
    for entry in unpack_from(f'<{count}i',textures,4):
        if entry < 0:
            continue
        name, width, height, first = unpack_from('<16sIII',textures,entry)
        if first == 40 and entry+first+width*height <= length:
            embedded.add(name.rstrip(b'\0'))
    if not {b'VII_LINE',b'VII_STACK',b'VII_INLAY',b'VII_SLIPS'} <= embedded:
        raise ValueError('Missing native intake print')
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        target = Path(tmp)/'lab'
        shutil.copytree(source, target)
        for name, path in [(MAP,bsp), (CSS,ROOT/'view/campaign.css')]:
            shutil.copyfile(path,target/name)
            rows[name].update(bytes=path.stat().st_size, sha256=sha(path))
            report['changedFiles'][name] = sha(path)
        (target/MANIFEST).write_text(json.dumps(report,indent=2)+'\n')
        target.rename(output)
    print(json.dumps({key:rows[key] for key in (MAP,CSS)},indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('bsp',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    stage(args.source,args.bsp,args.output)
