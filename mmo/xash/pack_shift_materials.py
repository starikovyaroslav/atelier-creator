"""Lossless runtime-only material transport. Deterministic ZIP from verified
source TGA; individual files remain in the inventory for decoded SHA checks.
No height maps or source art are included in runtime transport."""
from pathlib import Path
import argparse, json, hashlib, zipfile
def pack(root):
    manifest=json.loads((root/'manifest.json').read_text())
    entries={row['material']:row for row in manifest}
    if len(entries)!=16:raise ValueError('Expected sixteen original materials')
    files={}
    for row in entries.values():
        for e in row['files']:
            name=e['name']
            if not name.endswith('.tga'):continue
            if Path(name).name!=name or name in files:raise ValueError('Bad texture name')
            b=(root/name).read_bytes()
            if len(b)!=e['bytes'] or len(b)>4*1024*1024 or hashlib.sha256(b).hexdigest()!=e['sha256']:raise ValueError('Unverified texture '+name)
            files[name]=b
    if len(files)!=34 or sum(map(len,files.values()))>32*1024*1024:raise ValueError('Texture set outside budget')
    out=root/'textures.zip'
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,b in sorted(files.items()):
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,b,compresslevel=6)
    if out.stat().st_size>16*1024*1024:raise ValueError('Texture pack outside transport budget')
    return {'files':len(files),'rawBytes':sum(map(len,files.values())),'packedBytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);a=p.parse_args();print(json.dumps(pack(a.root),indent=2))
