#!/usr/bin/env python3
'''Regenerate all six authored native skins from the pinned CC0-derived R5 source and R7 BSP.'''
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
XASH=HERE.parents[2]
p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--arrakis-output',type=Path,required=True);p.add_argument('--r5-assets',type=Path,required=True);a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
entries=[]
for region in range(6):
 subprocess.run([sys.executable,str(HERE/'build_rock_skin.py'),'--out',str(a.out),'--r7-source',str(XASH),'--writer',str(XASH/'art-pipeline/arrakis-r2'),'--bsp-helper',str(XASH),'--bsp',str(a.arrakis_output/'arrakis_basin.bsp'),'--texture',str(a.arrakis_output/'materials/AR_ROCK.tga'),'--source-photo',str(a.r5_assets/'worn_rock_natural_01_diffuse.jpg'),'--region',str(region)],check=True)
 e=json.loads((a.out/f'rock_{region:02d}_entry.json').read_text());e['slot']=32+region;e['region']=region;entries.append(e)
manifest={'version':1,'prototype':False,'entries':entries};raw=json.dumps(manifest,indent=2).encode();(a.out/'manifest.json').write_bytes(raw)
assert raw==(HERE/'manifest.json').read_bytes(), 'generated manifest differs from checked native release'
for e in entries:assert hashlib.sha256((a.out/e['file']).read_bytes()).hexdigest()==e['sha256']
print('Six checked native models rebuilt exactly')
