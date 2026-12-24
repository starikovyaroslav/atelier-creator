"""Summarize RGB lightmap samples on authored native print faces.

This confirms the baked source of warm/cool contrast, not displayed luminance,
photometric accuracy or performance. The browser remains the visual check.
"""
from pathlib import Path
from statistics import mean
from struct import iter_unpack, unpack_from
from math import ceil, floor
import json
import sys

PRINTS={'VII_SVC_SIGN','VII_SVC_DIAL','VII_SVC_TAG','VII_INLAY','VII_LINE','VII_STACK','VII_SLIPS'}


def inspect(path):
    data=Path(path).read_bytes()
    assert unpack_from('<i',data)[0]==30
    def lump(index):
        at,n=unpack_from('<ii',data,4+index*8)
        assert at>=124 and at+n<=len(data)
        return data[at:at+n]
    vertices=list(iter_unpack('<3f',lump(3)))
    texinfo=list(iter_unpack('<8fii',lump(6)))
    faces=list(iter_unpack('<Hhihh4Bi',lump(7)))
    edges=list(iter_unpack('<HH',lump(12)))
    surfedges=[r[0] for r in iter_unpack('<i',lump(13))]
    lighting=lump(8); textures=lump(2); n,=unpack_from('<i',textures)
    names=[unpack_from('<16s',textures,o)[0].rstrip(b'\0').decode() if o>=0 else ''
           for o in unpack_from(f'<{n}i',textures,4)]
    result={}
    for face in faces:
        _,_,first,count,tid,*styles,offset=face
        t=texinfo[tid]; name=names[t[-2]]
        if name not in PRINTS: continue
        vv=[vertices[edges[abs(ed)][int(ed<0)]] for ed in surfedges[first:first+count]]
        nstyles=sum(x!=255 for x in styles)
        if offset<0 or nstyles==0:continue
        extent=[]
        for k in (0,4):
            uv=[sum(v[j]*t[k+j] for j in range(3))+t[k+3] for v in vv]
            extent.append(ceil(max(uv)/16)-floor(min(uv)/16)+1)
        size=extent[0]*extent[1]*3*nstyles
        colors=lighting[offset:offset+size]
        if len(colors)!=size:raise ValueError('Truncated lightmap for '+name)
        row=result.setdefault(name,{'faces':0,'r':[],'g':[],'b':[]});row['faces']+=1
        for i,k in enumerate(('r','g','b')):row[k]+=colors[i::3]
    return {name:{'faces':r['faces'],'luxelSamples':len(r['r']),
                  'meanRGB':[round(mean(r[k]),1) for k in ('r','g','b')],
                  'minRGB':[min(r[k]) for k in ('r','g','b')],
                  'maxRGB':[max(r[k]) for k in ('r','g','b')]} for name,r in result.items()}


if __name__=='__main__':
    before,after,output=map(Path,sys.argv[1:])
    r={'method':'BSP face texture names and baked RGB lightmap sample summaries; not display luminance or native visual proof','intake':inspect(before),'service':inspect(after)}
    output.write_text(json.dumps(r,indent=2)+'\n')
