"""Validate generated P2 material output; does not claim final art quality."""
import argparse,hashlib,json,math
from pathlib import Path
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('materials',type=Path);m=p.parse_args().materials
manifest=json.loads((m/'manifest.json').read_text());assert len(manifest)==10
for mat in manifest:
    assert mat['id'].startswith('AT_') and mat['resolution'] in (512,1024)
    for f in mat['files']:
        path=m/f['name'];assert f['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
        assert f['bytes']==path.stat().st_size<=4*1024*1024
        im=Image.open(path).convert('RGB');assert im.size==(mat['resolution'],)*2
        if '_normal' in path.name:
            for x in range(1,im.width,37):
                for y in range(1,im.height,41):
                    v=[c/127.5-1 for c in im.getpixel((x,y))]
                    assert .98<math.sqrt(sum(c*c for c in v))<1.02
    if mat['id'] in ('AT_STONE','AT_STEEL','AT_FLOOR','AT_PAINT','AT_RAIL'):
        im=Image.open(m/(mat['id']+'.tga')).convert('RGB');size=im.width
        for v in range(size):
            assert max(abs(a-b) for a,b in zip(im.getpixel((0,v)),im.getpixel((size-1,v))))<=2
            assert max(abs(a-b) for a,b in zip(im.getpixel((v,0)),im.getpixel((v,size-1))))<=2
print('PASS 10 atrium materials, dimensions, hashes, normal vectors and periodic base edges')
