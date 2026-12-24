"""Stage service-only atmosphere on the exact accepted intake-art lab.

The previous lab remains untouched. Reuse its exact asset inventory, cast,
runtime and CSS. Compile and native browser proof are separate from staging.
"""
import argparse
import json
from pathlib import Path
from struct import unpack_from
from stage_shift_atmosphere import MAP, CSS, MANIFEST, sha, stage
from check_shift_atmosphere import inspect
from check_shift_atmosphere_hulls import compare as compare_hulls

INTAKE_BSP='174873c2fc655328bc040bcf2aaf92f59bfa0ddadac172f44cbb3c12d43d3230'
CAST='xash/shift/cast/manifest.json'
PRINTS={'VII_SVC_SIGN':(384,128),'VII_SVC_DIAL':(192,192),'VII_SVC_TAG':(160,192)}


def service_prints(path):
    data=Path(path).read_bytes()
    start,n=unpack_from('<ii',data,4+2*8)
    t=data[start:start+n]
    count,=unpack_from('<i',t)
    seen={}
    for off in unpack_from(f'<{count}i',t,4):
        if off<0:continue
        name,w,h,*mips=unpack_from('<16s6I',t,off)
        name=name.rstrip(b'\0').decode()
        if name not in PRINTS:continue
        assert (w,h)==PRINTS[name] and mips[0]==40
        end=off+mips[-1]+w*h//64
        assert end+770<=len(t) and unpack_from('<H',t,end)[0]==256
        seen[name]=[w,h]
    return seen


def build(before,bsp,after,original,proof):
    before,bsp,after,original,proof=map(Path,(before,bsp,after,original,proof))
    assert sha(before/MAP)==INTAKE_BSP,'Wrong v18 base'
    assert not service_prints(before/MAP)
    assert set(service_prints(bsp))==set(PRINTS)
    a,old=inspect(before)
    # The common strict staging helper rejects sampled collision regression.
    # Cast/runtime/source CSS are checked by manifest and output auditing.
    stage(before,bsp,after)
    b,new=inspect(after)
    assert a.keys()==b.keys() and len(a)==427
    changed=sorted(k for k in a if a[k]!=b[k])
    assert changed==[MAP],changed
    assert sha(before/CAST)==sha(after/CAST)
    assert old['spawnAndGate']==new['spawnAndGate']
    assert old['embeddedPrints']==new['embeddedPrints']
    base_hulls=compare_hulls(before/MAP,after/MAP)
    original_hulls=compare_hulls(original,after/MAP)
    assert base_hulls['pass'] and original_hulls['pass']
    proof.write_text(json.dumps({'status':'static-pass','changed':changed,'files':len(a),
        'before':old,'after':new,'servicePrints':service_prints(after/MAP),'castSha256':sha(after/CAST),
        'baseHulls':base_hulls,'originalHulls':original_hulls},indent=2)+'\n')
    print('HIVE_SERVICE_STATIC_PASS',len(a),base_hulls['pointSamples'],original_hulls['pointSamples'])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('before','bsp','after','original','proof'):ap.add_argument(k,type=Path)
    a=ap.parse_args();build(a.before,a.bsp,a.after,a.original,a.proof)
