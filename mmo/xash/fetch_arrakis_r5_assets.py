#!/usr/bin/env python3
'''Download only the exact official CC0 input bytes published in provenance.
Reject missing, changed, or mismatching input; cached files are verified too.'''
import argparse,hashlib,json,shutil,tempfile,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PROVENANCE=ROOT/'art-pipeline/arrakis-r5/source-provenance.json'
def acquire(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True);data=json.loads(PROVENANCE.read_text());assert len(data['assets'])==5
 for a in data['assets']:
  assert a['license']=='CC0 1.0'
  for f in a['files']:
   assert f['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/') and '/' not in f['file']
   dest=out/f['file'];tmp=dest.with_suffix(dest.suffix+'.tmp')
   if not dest.exists():
    with urllib.request.urlopen(f['url'],timeout=90) as r,tmp.open('wb') as w:shutil.copyfileobj(r,w)
    b=tmp.read_bytes();assert len(b)==f['bytes'] and hashlib.sha256(b).hexdigest()==f['sha256'] and hashlib.md5(b).hexdigest()==f['md5'];tmp.replace(dest)
   b=dest.read_bytes();assert len(b)==f['bytes'] and hashlib.sha256(b).hexdigest()==f['sha256'] and hashlib.md5(b).hexdigest()==f['md5']
 shutil.copyfile(PROVENANCE,out/'source-provenance.json');return out
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();acquire(a.output)
