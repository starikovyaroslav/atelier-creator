"""Sample native GoldSrc player collision hulls, without running a browser.

This is a deterministic static regression sweep, not a continuous proof or
an in-engine gameplay route. New visible non-solid decoration may change
rendering/point hull 0 but must not occupy existing hulls 1, 2 and 3.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from struct import iter_unpack, unpack_from
import sys


class Bsp:
    def __init__(self, path):
        data = Path(path).read_bytes()
        assert unpack_from('<i', data)[0] == 30
        self.sha256 = sha256(data).hexdigest()

        def lump(index):
            at, size = unpack_from('<ii', data, 4 + index * 8)
            assert at >= 124 and at + size <= len(data)
            return data[at:at+size]

        self.planes = list(iter_unpack('<4fi', lump(1)))
        self.clipnodes = list(iter_unpack('<Ihh', lump(9)))
        self.models = list(iter_unpack('<9f7i', lump(14)))

    def contents(self, p, hull, model=0):
        node = self.models[model][9+hull]
        for _ in range(len(self.clipnodes)+1):
            if node < 0:
                return node
            plane, front, back = self.clipnodes[node]
            x, y, z, d, _ = self.planes[plane]
            node = front if p[0]*x + p[1]*y + p[2]*z >= d else back
        raise ValueError('Cyclic BSP clipnode tree')


def compare(before, after):
    old, new = Bsp(before), Bsp(after)
    assert tuple(old.models[0][:9]) == tuple(new.models[0][:9])
    assert len(old.models) == len(new.models)
    # Values in native GoldSrc units (36 units per metre). Include floor
    # crouch/head heights, normal player centre, stair landing and upper deck.
    zs = (18, 35, 36, 37, 48, 72, 108, 144, 180, 216)
    xs = range(-648, 649, 12)
    ys = range(-1008, 1009, 12)
    rows = []
    for hull in (1, 2, 3):
        for z in zs:
            diff = Counter()
            examples = []
            for x in xs:
                for y in ys:
                    p = (x, y, z)
                    a,b = old.contents(p,hull),new.contents(p,hull)
                    if a!=b:
                        diff[f'{a}->{b}'] += 1
                        if len(examples)<8: examples.append([list(p),a,b])
            rows.append({'hull':hull,'height':z,'samples':len(xs)*len(ys),
                         'differences':dict(diff),'examples':examples})
    # Check the ground-level central line at 1 native unit increments, and
    # both branch openings across their full width near the two new signs.
    corridors=[]
    for hull in (1,3):
        z=36 if hull==1 else 18
        for name,points in (
            ('entry-to-clerk',[(0,y,z) for y in range(-864,-70)]),
            ('archive-opening',[(-x,-324,z) for x in range(72,550)]),
            ('panel-opening',[(x,-324,z) for x in range(72,550)]),
        ):
            diffs=[list(p) for p in points if old.contents(p,hull)!=new.contents(p,hull)]
            corridors.append({'name':name,'hull':hull,'samples':len(points),
                              'differences':len(diffs),'examples':diffs[:8]})
    # Explicit door model separate from world, check bounds and both solid
    # and empty regions around the closed gate itself.
    door=[]
    for m in range(1,len(old.models)):
        assert old.models[m][:9]==new.models[m][:9],m
        for hull in (1,2,3):
            points=[(x,y,z) for x in range(-108,109,12) for y in range(240,337,12)
                    for z in range(0,145,12)]
            diff=sum(old.contents(p,hull,m)!=new.contents(p,hull,m) for p in points)
            door.append({'model':m,'hull':hull,'samples':len(points),'differences':diff})
    return {'method':'BSP v30 static clipnode sampling, not continuous/native-movement proof',
            'before':old.sha256,'after':new.sha256,'grid':rows,'corridors':corridors,'models':door,
            'pointSamples':sum(row['samples'] for row in rows+corridors+door),
            'pass':not any(r['differences'] for r in rows+corridors+door)}


if __name__=='__main__':
    before,after,report=map(Path,sys.argv[1:])
    result=compare(before,after)
    report.write_text(json.dumps(result,indent=2)+'\n')
    print('HIVE_INTAKE_HULLS_'+('PASS' if result['pass'] else 'FAIL'),result['pointSamples'])
    if not result['pass']: sys.exit(1)
