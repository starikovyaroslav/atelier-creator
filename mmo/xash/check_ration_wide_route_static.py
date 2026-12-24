#!/usr/bin/env python3
"""Read exact BSP30 standing collision hull along R1 matched + R2 wide QA route.

This is only an offline geometry preflight; actual player movement, NPC
occupancy, native door state and view composition require the browser witness.
"""
import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

ROUTE = [(-4,-12.1),(-4,-9.6),(0,-11),(10.5,-10.35),(12,-10.2),
         (13.5,-10.1),(11.3,-10.1),(11.3,-15),(13.6,-18.5),
         (10,-17),(0,-18),(-11.6,-19),(-12.2,-19),(-14.2,-18.8),
         (-11,-22),(0,-23.2),(0,-19.3),(0,-23.2)]

class Bsp:
    def __init__(self,path):
        data=path.read_bytes()
        assert struct.unpack_from('<i',data)[0]==30, 'expected GoldSrc BSP30'
        self.sha=hashlib.sha256(data).hexdigest()
        lumps=[struct.unpack_from('<ii',data,4+i*8) for i in range(15)]
        def lump(i):
            off,n=lumps[i]
            assert off>=124 and n>=0 and off+n<=len(data)
            return data[off:off+n]
        self.planes=list(struct.iter_unpack('<4fi',lump(1)))
        self.clips=list(struct.iter_unpack('<ihh',lump(9)))
        self.root=struct.unpack_from('<9f7i',lump(14))[10]
    def contents(self,x,z):
        point=x*36,-z*36,36.03
        i=self.root
        for _ in range(1000):
            if i<0:return i
            plane,a,b=self.clips[i]
            nx,ny,nz,d,_=self.planes[plane]
            i=a if nx*point[0]+ny*point[1]+nz*point[2]>=d else b
        raise ValueError('invalid cyclic clip tree')

def check(before,after):
    rows=[]
    for a,c in zip(ROUTE,ROUTE[1:]):
        d=math.dist(a,c)
        nx=-(c[1]-a[1])/d/36
        nz=(c[0]-a[0])/d/36
        n=max(1,math.ceil(d*36))
        for off in (0,-3,3,-6,6):
            points=[(a[0]+(c[0]-a[0])*i/n+nx*off,a[1]+(c[1]-a[1])*i/n+nz*off) for i in range(n+1)]
            old=[before.contents(*p) for p in points]
            new=[after.contents(*p) for p in points]
            rows.append({'segment':[a,c],'offsetUnits':off,'samples':len(points),
                         'beforeNonempty':sum(v!=-1 for v in old),
                         'afterNonempty':sum(v!=-1 for v in new),
                         'differences':sum(x!=y for x,y in zip(old,new))})
    failures=[r for r in rows if r['beforeNonempty'] or r['afterNonempty'] or r['differences']]
    return {'status':'static-pass' if not failures else 'static-fail',
            'beforeSha256':before.sha,'afterSha256':after.sha,
            'method':'native BSP30 world standing hull #1 at native z=36.03, <=1 native unit path intervals, lateral ±3/±6 native units; not browser, NPC or door proof',
            'samples':sum(r['samples'] for r in rows),'failures':failures,'rows':rows}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('before',type=Path);p.add_argument('after',type=Path)
    a=p.parse_args();result=check(Bsp(a.before),Bsp(a.after))
    print(json.dumps(result,indent=2));raise SystemExit(result['status']!='static-pass')
