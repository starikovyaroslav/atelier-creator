"""Stage ration-only atmosphere on the exact frozen archive-art lab."""
import argparse
import json
from pathlib import Path
from struct import unpack_from
from stage_shift_atmosphere import MAP,sha,stage
from check_shift_atmosphere import inspect
from check_shift_atmosphere_hulls import compare as compare_hulls
from stage_shift_service_atmosphere import service_prints
from stage_shift_archive_atmosphere import archive_prints

ARCHIVE_BSP='e8332cdc0bcb36a2770d0158477765fb11913ea25bef41fcf2afd9b677b621d9'
PRINTS={'VII_RAT_IN':(384,96),'VII_RAT_OUT':(384,96),'VII_RAT_EXIT':(320,96),'VII_RAT_DOCK':(160,192),'VII_RAT_DOOR':(256,384),'VII_RAT_BOXA':(256,192),'VII_RAT_BOXB':(256,192),'VII_RAT_HEAT':(256,128),'VII_RAT_LOWA':(256,128),'VII_RAT_LOWB':(256,128)}


def ration_prints(path):
    data=Path(path).read_bytes();at,n=unpack_from('<ii',data,4+2*8);t=data[at:at+n]
    count,=unpack_from('<i',t);seen={}
    for off in unpack_from(f'<{count}i',t,4):
        if off<0:continue
        name,w,h,*mips=unpack_from('<16s6I',t,off);name=name.rstrip(b'\0').decode()
        if name not in PRINTS:continue
        assert (w,h)==PRINTS[name] and mips[0]==40
        end=off+mips[-1]+w*h//64
        assert end+770<=len(t) and unpack_from('<H',t,end)[0]==256
        seen[name]=[w,h]
    return seen


def build(before,bsp,after,original,proof):
    before,bsp,after,original,proof=map(Path,(before,bsp,after,original,proof))
    assert sha(before/MAP)==ARCHIVE_BSP,'Wrong frozen archive base'
    assert not ration_prints(before/MAP)
    assert ration_prints(bsp)=={k:list(v) for k,v in PRINTS.items()}
    prior_hulls=compare_hulls(before/MAP,bsp);original_hulls=compare_hulls(original,bsp)
    assert prior_hulls['pass'] and original_hulls['pass']
    a,old=inspect(before)
    stage(before,bsp,after)
    b,new=inspect(after)
    assert a.keys()==b.keys() and len(a)==427
    changed=sorted(k for k in a if a[k]!=b[k]);assert changed==[MAP],changed
    assert old['spawnAndGate']==new['spawnAndGate'] and old['embeddedPrints']==new['embeddedPrints']
    assert service_prints(before/MAP)==service_prints(after/MAP)
    assert archive_prints(before/MAP)==archive_prints(after/MAP)
    ration_dir=after/'xash/shift/ration'
    old_ration=before/'xash/shift/ration'
    manifest=json.loads((ration_dir/'manifest.json').read_text())
    assert len(manifest['entries'])==5
    assert {v['mode'] for v in manifest['entries']}=={'wait','legal','witness','legal_paid','witness_paid'}
    state_models={v['mode']:sha(ration_dir/v['file']) for v in manifest['entries']}
    for v in manifest['entries']:assert state_models[v['mode']]==v['sha256']==sha(old_ration/v['file'])
    assert sha(bsp)==sha(after/MAP)
    proof.write_text(json.dumps({'status':'static-pass','changed':changed,'files':len(a),
        'before':old,'after':new,'rationPrints':ration_prints(after/MAP),
        'archivePrints':archive_prints(after/MAP),'servicePrints':service_prints(after/MAP),
        'castSha256':sha(after/'xash/shift/cast/manifest.json'),
        'rationStateModelHashes':state_models,
        'rationManifestSha256':sha(ration_dir/'manifest.json'),
        'archiveHulls':prior_hulls,'originalHulls':original_hulls},indent=2)+'\n')
    print('HIVE_RATION_STATIC_PASS',len(a),prior_hulls['pointSamples'],original_hulls['pointSamples'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('before','bsp','after','original','proof'):p.add_argument(k,type=Path)
    a=p.parse_args();build(a.before,a.bsp,a.after,a.original,a.proof)
