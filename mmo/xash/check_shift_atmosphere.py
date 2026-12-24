"""Audit the two lab inventories and read the actual compiled GoldSrc lumps."""
from collections import Counter
import json
from pathlib import Path
from struct import unpack_from
import sys
from stage_shift_atmosphere import MAP, CSS, MANIFEST, ROOT, sha, entities
from check_shift_story_bsp import check

PRINTS = {'VII_STACK':(384,96),'VII_LINE':(384,96),'VII_SLIPS':(128,192),'VII_INLAY':(64,256)}


def inspect(root):
    inventory = json.loads((root/MANIFEST).read_text())
    rows = {r['path']:r['sha256'] for r in inventory['files']}
    assert inventory['kind']=='internal-native-QA-not-production'
    assert len(rows)==len(inventory['files'])
    for row in inventory['files']:
        path = root/row['path']
        assert path.stat().st_size==row['bytes'] and sha(path)==row['sha256'], path
    path = root/MAP
    check(root/'xash/shift/hive_shift_vii_r1.bsp', path)
    counts = Counter(e['classname'] for e in entities(path))
    data = path.read_bytes()

    def lump(index):
        pos,length = unpack_from('<ii',data,4+index*8)
        assert 124 <= pos < pos+length <= len(data)
        return data[pos:pos+length]

    textures = lump(2)
    n, = unpack_from('<I',textures)
    prints = {}
    for offset in unpack_from(f'<{n}i',textures,4):
        if offset < 0:
            continue
        name,w,h,*mips = unpack_from('<16s6I',textures,offset)
        name = name.rstrip(b'\0').decode('ascii')
        if name in PRINTS:
            assert (w,h)==PRINTS[name] and mips[0]==40
            end = offset+mips[-1]+w*h//64
            assert end+770<=len(textures) and unpack_from('<H',textures,end)[0]==256
            prints[name]=[w,h]
    return rows, {
        'map':rows[MAP], 'css':rows[CSS], 'runtime':rows['xash/runtime/hive.js'],
        'wasm':rows['xash/runtime/xash.wasm'], 'inventory':sha(root/MANIFEST),
        'files':len(rows), 'bspBytes':len(data), 'faces':len(lump(7))//20,
        'lightmapBytes':len(lump(8)), 'pointLights':counts['light'],
        'spotLights':counts['light_spot'], 'embeddedPrints':prints,
        'spawnAndGate':[e for e in entities(path) if e['classname'] in ('info_player_start','func_door')]
    }


def compare(before,after):
    a,old = inspect(before)
    b,new = inspect(after)
    assert a.keys()==b.keys()
    changed = sorted(name for name in a if a[name]!=b[name])
    assert changed==sorted([MAP,CSS])
    assert old['spawnAndGate']==new['spawnAndGate']
    assert not old['embeddedPrints'] and set(new['embeddedPrints'])==set(PRINTS)
    assert new['map']==sha(ROOT/'art-pipeline/intake/hive_shift_vii_art.bsp')
    assert new['css']==sha(ROOT/'view/campaign.css')
    return {'changed':changed, 'before':old,'after':new}


if __name__ == '__main__':
    before,after,report = map(Path,sys.argv[1:])
    report.write_text(json.dumps(compare(before,after),indent=2)+'\n')
