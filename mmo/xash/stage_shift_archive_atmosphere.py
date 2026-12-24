"""Stage archive-only atmosphere on the exact frozen service-art lab."""
import argparse
import json
from pathlib import Path
from struct import unpack_from
from stage_shift_atmosphere import MAP,CSS,sha,stage
from check_shift_atmosphere import inspect
from check_shift_atmosphere_hulls import compare as compare_hulls
from stage_shift_service_atmosphere import service_prints

SERVICE_BSP='a269810c47be0e77412e39621e95bcbd3e71b89f0bd972469daca5507f3558e5'
CAST='xash/shift/cast/manifest.json'
CABINET='xash/shift/ready-props/ph_cabinet.mdl'
PRINTS={'VII_ARC_HEAD':(512,128),'VII_ARC_DOCK':(160,192),**{f'VII_ARC_{i}':(128,64) for i in range(1,6)}}


def archive_prints(path):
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
    assert sha(before/MAP)==SERVICE_BSP,'Wrong frozen service base'
    assert not archive_prints(before/MAP)
    assert set(archive_prints(bsp))==set(PRINTS)
    prior_hulls=compare_hulls(before/MAP,bsp);original_hulls=compare_hulls(original,bsp)
    assert prior_hulls['pass'] and original_hulls['pass']
    a,old=inspect(before)
    stage(before,bsp,after)
    b,new=inspect(after)
    assert a.keys()==b.keys() and len(a)==427
    changed=sorted(k for k in a if a[k]!=b[k]);assert changed==[MAP],changed
    assert sha(before/CAST)==sha(after/CAST) and sha(before/CABINET)==sha(after/CABINET)
    assert old['spawnAndGate']==new['spawnAndGate'] and old['embeddedPrints']==new['embeddedPrints']
    assert service_prints(before/MAP)==service_prints(after/MAP)
    assert sha(bsp)==sha(after/MAP)
    proof.write_text(json.dumps({'status':'static-pass','changed':changed,'files':len(a),
        'before':old,'after':new,'archivePrints':archive_prints(after/MAP),'servicePrints':service_prints(after/MAP),
        'castSha256':sha(after/CAST),'existingCabinetSha256':sha(after/CABINET),
        'serviceHulls':prior_hulls,'originalHulls':original_hulls},indent=2)+'\n')
    print('HIVE_ARCHIVE_STATIC_PASS',len(a),prior_hulls['pointSamples'],original_hulls['pointSamples'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('before','bsp','after','original','proof'):p.add_argument(k,type=Path)
    a=p.parse_args();build(a.before,a.bsp,a.after,a.original,a.proof)
